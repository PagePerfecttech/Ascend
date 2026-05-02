"""Authentication schemas for request/response validation."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    """User registration request schema."""
    
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password (min 8 chars)")
    first_name: Optional[str] = Field(None, description="User's first name")
    last_name: Optional[str] = Field(None, description="User's last name")
    company_name: Optional[str] = Field(None, description="User's company name")
    
    class Config:
        schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePassword123!",
                "first_name": "John",
                "last_name": "Doe",
                "company_name": "Acme Corp",
            }
        }


class UserLogin(BaseModel):
    """User login request schema."""
    
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")
    
    class Config:
        schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePassword123!",
            }
        }


class TokenResponse(BaseModel):
    """Token response schema."""
    
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    
    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 1800,
            }
        }


class UserResponse(BaseModel):
    """User response schema."""
    
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    first_name: Optional[str] = Field(None, description="User's first name")
    last_name: Optional[str] = Field(None, description="User's last name")
    company_name: Optional[str] = Field(None, description="User's company name")
    role: str = Field(..., description="User role")
    subscription_tier: str = Field(..., description="Subscription tier")
    is_active: bool = Field(..., description="Whether user is active")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "email": "user@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "company_name": "Acme Corp",
                "role": "analyst",
                "subscription_tier": "starter",
                "is_active": True,
                "preferences": {"theme": "dark"},
                "created_at": "2026-05-02T10:00:00Z",
                "updated_at": "2026-05-02T10:00:00Z",
            }
        }


class PasswordChange(BaseModel):
    """Password change request schema."""
    
    old_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password (min 8 chars)")
    
    class Config:
        schema_extra = {
            "example": {
                "old_password": "OldPassword123!",
                "new_password": "NewPassword456!",
            }
        }


class PasswordReset(BaseModel):
    """Password reset request schema."""
    
    email: EmailStr = Field(..., description="User email")
    new_password: str = Field(..., min_length=8, description="New password (min 8 chars)")
    reset_token: str = Field(..., description="Password reset token")
    
    class Config:
        schema_extra = {
            "example": {
                "email": "user@example.com",
                "new_password": "NewPassword456!",
                "reset_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            }
        }


class MFASetup(BaseModel):
    """MFA setup response schema."""
    
    secret: str = Field(..., description="TOTP secret")
    qr_code: str = Field(..., description="QR code URL")
    backup_codes: List[str] = Field(..., description="Backup codes")
    
    class Config:
        schema_extra = {
            "example": {
                "secret": "JBSWY3DPEBLW64TMMQ======",
                "qr_code": "https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=...",
                "backup_codes": ["12345678", "87654321", "11111111", "22222222"],
            }
        }


class MFAVerify(BaseModel):
    """MFA verification request schema."""
    
    code: str = Field(..., description="TOTP code or backup code")
    
    class Config:
        schema_extra = {
            "example": {
                "code": "123456",
            }
        }


class OAuthToken(BaseModel):
    """OAuth token request schema."""
    
    provider: str = Field(..., description="OAuth provider (google, github, etc.)")
    access_token: str = Field(..., description="OAuth provider access token")
    
    class Config:
        schema_extra = {
            "example": {
                "provider": "google",
                "access_token": "ya29.a0AfH6SMBx...",
            }
        }


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""
    
    refresh_token: str = Field(..., description="Refresh token")
    
    class Config:
        schema_extra = {
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            }
        }


class ErrorResponse(BaseModel):
    """Error response schema."""
    
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Error details")
    
    class Config:
        schema_extra = {
            "example": {
                "error": "Invalid credentials",
                "detail": "Email or password is incorrect",
            }
        }
