"""Storage service for handling file uploads and downloads."""

import io
import logging
from typing import Optional, BinaryIO
from datetime import datetime, timedelta

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)


class R2StorageService:
    """Cloudflare R2 storage service for file management."""

    def __init__(self):
        """Initialize R2 storage client."""
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.R2_ENDPOINT,
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
            region_name=settings.R2_REGION,
        )
        self.bucket_name = settings.R2_BUCKET_NAME
        self.custom_domain = settings.R2_CUSTOM_DOMAIN

    def upload_file(
        self,
        file_content: BinaryIO,
        file_path: str,
        content_type: str = "application/octet-stream",
        metadata: Optional[dict] = None,
    ) -> str:
        """
        Upload a file to R2 storage.

        Args:
            file_content: File content as binary stream
            file_path: Path in R2 bucket (e.g., "content/file.pdf")
            content_type: MIME type of the file
            metadata: Optional metadata dictionary

        Returns:
            Public URL of the uploaded file

        Raises:
            ClientError: If upload fails
        """
        try:
            extra_args = {
                "ContentType": content_type,
            }

            if metadata:
                extra_args["Metadata"] = metadata

            self.client.upload_fileobj(
                file_content,
                self.bucket_name,
                file_path,
                ExtraArgs=extra_args,
            )

            logger.info(f"File uploaded successfully: {file_path}")
            return self._get_public_url(file_path)

        except ClientError as e:
            logger.error(f"Failed to upload file {file_path}: {str(e)}")
            raise

    def download_file(self, file_path: str) -> bytes:
        """
        Download a file from R2 storage.

        Args:
            file_path: Path in R2 bucket

        Returns:
            File content as bytes

        Raises:
            ClientError: If download fails
        """
        try:
            response = self.client.get_object(
                Bucket=self.bucket_name,
                Key=file_path,
            )
            content = response["Body"].read()
            logger.info(f"File downloaded successfully: {file_path}")
            return content

        except ClientError as e:
            logger.error(f"Failed to download file {file_path}: {str(e)}")
            raise

    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from R2 storage.

        Args:
            file_path: Path in R2 bucket

        Returns:
            True if deletion was successful

        Raises:
            ClientError: If deletion fails
        """
        try:
            self.client.delete_object(
                Bucket=self.bucket_name,
                Key=file_path,
            )
            logger.info(f"File deleted successfully: {file_path}")
            return True

        except ClientError as e:
            logger.error(f"Failed to delete file {file_path}: {str(e)}")
            raise

    def list_files(self, prefix: str = "") -> list:
        """
        List files in R2 storage with optional prefix.

        Args:
            prefix: Optional prefix to filter files

        Returns:
            List of file paths

        Raises:
            ClientError: If listing fails
        """
        try:
            response = self.client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix,
            )

            files = []
            if "Contents" in response:
                files = [obj["Key"] for obj in response["Contents"]]

            logger.info(f"Listed {len(files)} files with prefix: {prefix}")
            return files

        except ClientError as e:
            logger.error(f"Failed to list files with prefix {prefix}: {str(e)}")
            raise

    def file_exists(self, file_path: str) -> bool:
        """
        Check if a file exists in R2 storage.

        Args:
            file_path: Path in R2 bucket

        Returns:
            True if file exists, False otherwise
        """
        try:
            self.client.head_object(
                Bucket=self.bucket_name,
                Key=file_path,
            )
            return True

        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            logger.error(f"Error checking file existence {file_path}: {str(e)}")
            raise

    def get_file_size(self, file_path: str) -> int:
        """
        Get the size of a file in R2 storage.

        Args:
            file_path: Path in R2 bucket

        Returns:
            File size in bytes

        Raises:
            ClientError: If operation fails
        """
        try:
            response = self.client.head_object(
                Bucket=self.bucket_name,
                Key=file_path,
            )
            return response["ContentLength"]

        except ClientError as e:
            logger.error(f"Failed to get file size {file_path}: {str(e)}")
            raise

    def generate_presigned_url(
        self,
        file_path: str,
        expiration: int = 3600,
    ) -> str:
        """
        Generate a presigned URL for temporary file access.

        Args:
            file_path: Path in R2 bucket
            expiration: URL expiration time in seconds (default: 1 hour)

        Returns:
            Presigned URL

        Raises:
            ClientError: If generation fails
        """
        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": file_path,
                },
                ExpiresIn=expiration,
            )
            logger.info(f"Presigned URL generated for: {file_path}")
            return url

        except ClientError as e:
            logger.error(f"Failed to generate presigned URL for {file_path}: {str(e)}")
            raise

    def _get_public_url(self, file_path: str) -> str:
        """
        Get the public URL for a file.

        Args:
            file_path: Path in R2 bucket

        Returns:
            Public URL
        """
        if self.custom_domain:
            return f"{self.custom_domain}/{file_path}"
        return f"{self.client._endpoint.host}/{self.bucket_name}/{file_path}"

    def upload_content_file(
        self,
        file_content: BinaryIO,
        filename: str,
        metadata: Optional[dict] = None,
    ) -> str:
        """
        Upload a content file to R2 storage.

        Args:
            file_content: File content as binary stream
            filename: Original filename
            metadata: Optional metadata

        Returns:
            Public URL of the uploaded file
        """
        file_path = f"{settings.R2_CONTENT_PATH}{filename}"
        return self.upload_file(
            file_content,
            file_path,
            content_type="application/octet-stream",
            metadata=metadata or {"original_name": filename},
        )

    def upload_analytics_file(
        self,
        file_content: BinaryIO,
        filename: str,
    ) -> str:
        """
        Upload an analytics file to R2 storage.

        Args:
            file_content: File content as binary stream
            filename: Original filename

        Returns:
            Public URL of the uploaded file
        """
        file_path = f"{settings.R2_ANALYTICS_PATH}{filename}"
        return self.upload_file(
            file_content,
            file_path,
            content_type="application/json",
            metadata={"type": "analytics"},
        )

    def upload_report_file(
        self,
        file_content: BinaryIO,
        filename: str,
        report_type: str = "pdf",
    ) -> str:
        """
        Upload a report file to R2 storage.

        Args:
            file_content: File content as binary stream
            filename: Original filename
            report_type: Type of report (pdf, csv, etc.)

        Returns:
            Public URL of the uploaded file
        """
        content_type_map = {
            "pdf": "application/pdf",
            "csv": "text/csv",
            "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }

        file_path = f"{settings.R2_REPORTS_PATH}{filename}"
        return self.upload_file(
            file_content,
            file_path,
            content_type=content_type_map.get(report_type, "application/octet-stream"),
            metadata={"report_type": report_type},
        )

    def upload_template_file(
        self,
        file_content: BinaryIO,
        filename: str,
    ) -> str:
        """
        Upload a template file to R2 storage.

        Args:
            file_content: File content as binary stream
            filename: Original filename

        Returns:
            Public URL of the uploaded file
        """
        file_path = f"{settings.R2_TEMPLATES_PATH}{filename}"
        return self.upload_file(
            file_content,
            file_path,
            content_type="text/plain",
            metadata={"type": "template"},
        )

    def upload_variation_file(
        self,
        file_content: BinaryIO,
        filename: str,
    ) -> str:
        """
        Upload a content variation file to R2 storage.

        Args:
            file_content: File content as binary stream
            filename: Original filename

        Returns:
            Public URL of the uploaded file
        """
        file_path = f"{settings.R2_VARIATIONS_PATH}{filename}"
        return self.upload_file(
            file_content,
            file_path,
            content_type="text/plain",
            metadata={"type": "variation"},
        )


# Initialize storage service
storage_service = R2StorageService()
