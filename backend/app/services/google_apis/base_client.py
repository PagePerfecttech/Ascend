"""Base Google API client with error handling and retry logic."""
import logging
import json
from typing import Any, Dict, Optional
from datetime import datetime, timedelta
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class GoogleAPIError(Exception):
    """Base exception for Google API errors."""

    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class GoogleAPIRateLimitError(GoogleAPIError):
    """Exception for rate limiting errors."""

    pass


class GoogleAPIAuthError(GoogleAPIError):
    """Exception for authentication errors."""

    pass


class BaseGoogleClient:
    """Base client for Google APIs with error handling and retry logic."""

    SCOPES = []
    SERVICE_NAME = None
    SERVICE_VERSION = "v1"

    def __init__(self):
        """Initialize the Google API client."""
        self.credentials = None
        self.service = None
        self._initialize_credentials()
        self._initialize_service()

    def _initialize_credentials(self) -> None:
        """Initialize Google API credentials."""
        try:
            if settings.GOOGLE_CREDENTIALS_JSON:
                # Load credentials from JSON string
                creds_dict = json.loads(settings.GOOGLE_CREDENTIALS_JSON)
                self.credentials = Credentials.from_service_account_info(
                    creds_dict, scopes=self.SCOPES
                )
            elif settings.GOOGLE_CREDENTIALS_PATH:
                # Load credentials from file
                self.credentials = Credentials.from_service_account_file(
                    settings.GOOGLE_CREDENTIALS_PATH, scopes=self.SCOPES
                )
            else:
                raise GoogleAPIAuthError(
                    "Google credentials not configured. "
                    "Set GOOGLE_CREDENTIALS_JSON or GOOGLE_CREDENTIALS_PATH"
                )

            logger.info(f"Google API credentials initialized for {self.SERVICE_NAME}")
        except Exception as e:
            logger.error(f"Failed to initialize Google API credentials: {str(e)}")
            raise GoogleAPIAuthError(f"Failed to initialize credentials: {str(e)}")

    def _initialize_service(self) -> None:
        """Initialize the Google API service."""
        try:
            if not self.SERVICE_NAME:
                raise ValueError("SERVICE_NAME must be defined in subclass")

            self.service = build(
                self.SERVICE_NAME,
                self.SERVICE_VERSION,
                credentials=self.credentials,
            )
            logger.info(f"Google {self.SERVICE_NAME} service initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Google service: {str(e)}")
            raise GoogleAPIError(f"Failed to initialize service: {str(e)}")

    def _refresh_credentials(self) -> None:
        """Refresh the credentials if needed."""
        try:
            if self.credentials and self.credentials.expired:
                request = Request()
                self.credentials.refresh(request)
                logger.debug("Google API credentials refreshed")
        except Exception as e:
            logger.error(f"Failed to refresh credentials: {str(e)}")
            raise GoogleAPIAuthError(f"Failed to refresh credentials: {str(e)}")

    @retry(
        stop=stop_after_attempt(settings.MAX_RETRIES),
        wait=wait_exponential(
            multiplier=settings.INITIAL_RETRY_DELAY,
            max=settings.MAX_RETRY_DELAY,
        ),
        retry=retry_if_exception_type((HttpError, GoogleAPIRateLimitError)),
        reraise=True,
    )
    def _execute_request(self, request: Any) -> Dict[str, Any]:
        """Execute a Google API request with retry logic.

        Args:
            request: The Google API request object

        Returns:
            The API response

        Raises:
            GoogleAPIRateLimitError: If rate limited (429)
            GoogleAPIError: For other API errors
        """
        try:
            self._refresh_credentials()
            response = request.execute()
            logger.debug(f"Google API request executed successfully")
            return response
        except HttpError as e:
            status_code = e.resp.status
            error_content = e.content.decode("utf-8") if e.content else ""

            logger.warning(
                f"Google API error: {status_code} - {error_content}",
                extra={"status_code": status_code},
            )

            if status_code == 429:
                # Rate limited
                raise GoogleAPIRateLimitError(
                    f"Rate limited by Google API", status_code=429
                )
            elif status_code == 401:
                # Unauthorized
                raise GoogleAPIAuthError(
                    f"Unauthorized: {error_content}", status_code=401
                )
            elif status_code == 403:
                # Forbidden
                raise GoogleAPIError(
                    f"Forbidden: {error_content}", status_code=403
                )
            elif status_code >= 500:
                # Server error - retry
                raise GoogleAPIError(
                    f"Server error: {error_content}", status_code=status_code
                )
            else:
                # Client error - don't retry
                raise GoogleAPIError(
                    f"API error: {error_content}", status_code=status_code
                )
        except Exception as e:
            logger.error(f"Unexpected error executing Google API request: {str(e)}")
            raise GoogleAPIError(f"Unexpected error: {str(e)}")

    def close(self) -> None:
        """Close the API client."""
        if self.service:
            self.service.close()
            logger.info(f"Google {self.SERVICE_NAME} service closed")
