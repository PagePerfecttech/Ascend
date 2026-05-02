"""Authentication service for user registration, login, and token management."""

import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from enum import Enum

import jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    UserResponse,
    MFASetup,
    MFAVerify,
)


class AuthProvider(str, Enum):
    """Supported authentication providers."""
    JWT = "jwt"
    CLERK = "clerk"
    MAGIC = "magic"


# Password hashing configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


class AuthService:
    """Service for handling user authentication and authorization."""

    def __init__(self, db: Session):
        """Initialize authentication service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.provider = os.getenv("AUTH_PROVIDER", "jwt").lower()

    # ==================== Password Management ====================

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash.
        
        Args:
            plain_password: Plain text password
            hashed_password: Hashed password
            
        Returns:
            True if password matches, False otherwise
        """
        return pwd_context.verify(plain_password, hashed_password)

    # ==================== JWT Token Management ====================

    @staticmethod
    def create_access_token(
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """Create a JWT access token.
        
        Args:
            data: Data to encode in token
            expires_delta: Token expiration time
            
        Returns:
            JWT token string
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=ACCESS_TOKEN_EXPIRE_MINUTES
            )
        
        to_encode.update({"exp": expire, "type": "access"})
        
        encoded_jwt = jwt.encode(
            to_encode,
            SECRET_KEY,
            algorithm=ALGORITHM,
        )
        
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: Dict[str, Any]) -> str:
        """Create a JWT refresh token.
        
        Args:
            data: Data to encode in token
            
        Returns:
            JWT refresh token string
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        
        to_encode.update({"exp": expire, "type": "refresh"})
        
        encoded_jwt = jwt.encode(
            to_encode,
            SECRET_KEY,
            algorithm=ALGORITHM,
        )
        
        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode a JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token data or None if invalid
        """
        try:
            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM],
            )
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    # ==================== User Registration ====================

    def register_user(self, user_data: UserRegister) -> UserResponse:
        """Register a new user.
        
        Args:
            user_data: User registration data
            
        Returns:
            Created user response
            
        Raises:
            ValueError: If email already exists
        """
        # Check if user already exists
        existing_user = self.db.query(User).filter(
            User.email == user_data.email
        ).first()
        
        if existing_user:
            raise ValueError(f"User with email {user_data.email} already exists")
        
        # Create new user
        user = User(
            email=user_data.email,
            password_hash=self.hash_password(user_data.password),
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            company_name=user_data.company_name,
            role="analyst",  # Default role
            subscription_tier="starter",  # Default tier
            is_active=True,
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return UserResponse.from_orm(user)

    # ==================== User Login ====================

    def login_user(self, login_data: UserLogin) -> TokenResponse:
        """Authenticate user and return tokens.
        
        Args:
            login_data: User login credentials
            
        Returns:
            Token response with access and refresh tokens
            
        Raises:
            ValueError: If credentials are invalid
        """
        # Find user by email
        user = self.db.query(User).filter(
            User.email == login_data.email
        ).first()
        
        if not user:
            raise ValueError("Invalid email or password")
        
        # Verify password
        if not self.verify_password(login_data.password, user.password_hash):
            raise ValueError("Invalid email or password")
        
        # Check if user is active
        if not user.is_active:
            raise ValueError("User account is inactive")
        
        # Create tokens
        access_token = self.create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )
        refresh_token = self.create_refresh_token(
            data={"sub": str(user.id), "email": user.email}
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    # ==================== Token Refresh ====================

    def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        """Refresh an access token using a refresh token.
        
        Args:
            refresh_token: Refresh token string
            
        Returns:
            New token response
            
        Raises:
            ValueError: If refresh token is invalid
        """
        payload = self.verify_token(refresh_token)
        
        if not payload or payload.get("type") != "refresh":
            raise ValueError("Invalid refresh token")
        
        user_id = payload.get("sub")
        
        # Create new access token
        access_token = self.create_access_token(
            data={"sub": user_id, "email": payload.get("email")}
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    # ==================== User Profile ====================

    def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        """Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User response or None if not found
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return None
        
        return UserResponse.from_orm(user)

    def get_user_by_email(self, email: str) -> Optional[UserResponse]:
        """Get user by email.
        
        Args:
            email: User email
            
        Returns:
            User response or None if not found
        """
        user = self.db.query(User).filter(User.email == email).first()
        
        if not user:
            return None
        
        return UserResponse.from_orm(user)

    def update_user_profile(
        self,
        user_id: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        company_name: Optional[str] = None,
        preferences: Optional[Dict[str, Any]] = None,
    ) -> UserResponse:
        """Update user profile.
        
        Args:
            user_id: User ID
            first_name: User's first name
            last_name: User's last name
            company_name: User's company name
            preferences: User preferences
            
        Returns:
            Updated user response
            
        Raises:
            ValueError: If user not found
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        if first_name is not None:
            user.first_name = first_name
        if last_name is not None:
            user.last_name = last_name
        if company_name is not None:
            user.company_name = company_name
        if preferences is not None:
            user.preferences = preferences
        
        user.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(user)
        
        return UserResponse.from_orm(user)

    # ==================== Password Management ====================

    def change_password(
        self,
        user_id: str,
        old_password: str,
        new_password: str,
    ) -> bool:
        """Change user password.
        
        Args:
            user_id: User ID
            old_password: Current password
            new_password: New password
            
        Returns:
            True if password changed successfully
            
        Raises:
            ValueError: If old password is incorrect or user not found
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        if not self.verify_password(old_password, user.password_hash):
            raise ValueError("Old password is incorrect")
        
        user.password_hash = self.hash_password(new_password)
        user.updated_at = datetime.utcnow()
        
        self.db.commit()
        
        return True

    def reset_password(self, email: str, new_password: str) -> bool:
        """Reset user password (for password reset flow).
        
        Args:
            email: User email
            new_password: New password
            
        Returns:
            True if password reset successfully
            
        Raises:
            ValueError: If user not found
        """
        user = self.db.query(User).filter(User.email == email).first()
        
        if not user:
            raise ValueError(f"User with email {email} not found")
        
        user.password_hash = self.hash_password(new_password)
        user.updated_at = datetime.utcnow()
        
        self.db.commit()
        
        return True

    # ==================== Session Management ====================

    def logout_user(self, user_id: str) -> bool:
        """Logout user (invalidate sessions).
        
        Note: In a real implementation, you would invalidate tokens
        by storing them in a blacklist or using a token revocation list.
        
        Args:
            user_id: User ID
            
        Returns:
            True if logout successful
        """
        # In a production system, you would:
        # 1. Add token to blacklist
        # 2. Invalidate all sessions for the user
        # 3. Clear refresh tokens
        
        return True

    # ==================== MFA Support ====================

    def setup_mfa(self, user_id: str) -> MFASetup:
        """Setup MFA for user.
        
        Args:
            user_id: User ID
            
        Returns:
            MFA setup response with secret and QR code
            
        Raises:
            ValueError: If user not found
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        # In a real implementation, you would:
        # 1. Generate a TOTP secret using pyotp
        # 2. Generate a QR code
        # 3. Store the secret temporarily
        
        # For now, return a placeholder
        return MFASetup(
            secret="JBSWY3DPEBLW64TMMQ======",
            qr_code="https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=...",
            backup_codes=["12345678", "87654321", "11111111", "22222222"],
        )

    def verify_mfa(self, user_id: str, mfa_data: MFAVerify) -> bool:
        """Verify MFA code.
        
        Args:
            user_id: User ID
            mfa_data: MFA verification data
            
        Returns:
            True if MFA code is valid
            
        Raises:
            ValueError: If user not found or MFA code is invalid
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        # In a real implementation, you would:
        # 1. Verify the TOTP code using pyotp
        # 2. Check backup codes if provided
        # 3. Update user's MFA status
        
        # For now, accept any 6-digit code
        if len(mfa_data.code) == 6 and mfa_data.code.isdigit():
            return True
        
        raise ValueError("Invalid MFA code")

    # ==================== OAuth 2.0 Support ====================

    def create_oauth_token(
        self,
        provider: str,
        provider_user_id: str,
        email: str,
        name: str,
    ) -> TokenResponse:
        """Create or update user from OAuth provider.
        
        Args:
            provider: OAuth provider (google, github, etc.)
            provider_user_id: User ID from provider
            email: User email from provider
            name: User name from provider
            
        Returns:
            Token response
        """
        # Find or create user
        user = self.db.query(User).filter(User.email == email).first()
        
        if not user:
            # Create new user from OAuth
            user = User(
                email=email,
                password_hash=self.hash_password("oauth-" + provider_user_id),
                first_name=name.split()[0] if name else "",
                last_name=name.split()[1] if len(name.split()) > 1 else "",
                role="analyst",
                subscription_tier="starter",
                is_active=True,
                preferences={"oauth_provider": provider},
            )
            
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
        
        # Create tokens
        access_token = self.create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )
        refresh_token = self.create_refresh_token(
            data={"sub": str(user.id), "email": user.email}
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
