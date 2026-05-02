"""Authentication router for user registration, login, and token management."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.services.auth_service import AuthService
from backend.app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    UserResponse,
    PasswordChange,
    PasswordReset,
    MFASetup,
    MFAVerify,
    RefreshTokenRequest,
    ErrorResponse,
)


router = APIRouter(prefix="/api/auth", tags=["authentication"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Get authentication service."""
    return AuthService(db)


def get_current_user_id(token: str) -> str:
    """Extract user ID from token.
    
    Args:
        token: JWT token from Authorization header
        
    Returns:
        User ID
        
    Raises:
        HTTPException: If token is invalid
    """
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization token",
        )
    
    # Remove "Bearer " prefix if present
    if token.startswith("Bearer "):
        token = token[7:]
    
    payload = AuthService.verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    
    user_id = payload.get("sub")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )
    
    return user_id


# ==================== Registration & Login ====================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid input or user already exists"},
    },
)
async def register(
    user_data: UserRegister,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    """Register a new user.
    
    Args:
        user_data: User registration data
        auth_service: Authentication service
        
    Returns:
        Created user response
        
    Raises:
        HTTPException: If registration fails
    """
    try:
        user = auth_service.register_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
    },
)
async def login(
    login_data: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    """Authenticate user and return tokens.
    
    Args:
        login_data: User login credentials
        auth_service: Authentication service
        
    Returns:
        Token response with access and refresh tokens
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        tokens = auth_service.login_user(login_data)
        return tokens
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )


# ==================== Token Management ====================

@router.post(
    "/refresh",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid refresh token"},
    },
)
async def refresh_token(
    request: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    """Refresh an access token.
    
    Args:
        request: Refresh token request
        auth_service: Authentication service
        
    Returns:
        New token response
        
    Raises:
        HTTPException: If refresh token is invalid
    """
    try:
        tokens = auth_service.refresh_access_token(request.refresh_token)
        return tokens
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    token: str,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Logout user.
    
    Args:
        token: JWT token
        auth_service: Authentication service
        
    Returns:
        Success message
    """
    user_id = get_current_user_id(token)
    auth_service.logout_user(user_id)
    
    return {"message": "Logged out successfully"}


# ==================== User Profile ====================

@router.get(
    "/me",
    response_model=UserResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
async def get_current_user(
    token: str,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    """Get current user profile.
    
    Args:
        token: JWT token
        auth_service: Authentication service
        
    Returns:
        Current user response
        
    Raises:
        HTTPException: If user not found
    """
    user_id = get_current_user_id(token)
    
    user = auth_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return user


@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    responses={
        404: {"model": ErrorResponse, "description": "User not found"},
    },
)
async def get_user(
    user_id: str,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    """Get user by ID.
    
    Args:
        user_id: User ID
        auth_service: Authentication service
        
    Returns:
        User response
        
    Raises:
        HTTPException: If user not found
    """
    user = auth_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return user


@router.put(
    "/me",
    response_model=UserResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
async def update_profile(
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    company_name: Optional[str] = None,
    token: str = None,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    """Update current user profile.
    
    Args:
        first_name: User's first name
        last_name: User's last name
        company_name: User's company name
        token: JWT token
        auth_service: Authentication service
        
    Returns:
        Updated user response
        
    Raises:
        HTTPException: If update fails
    """
    user_id = get_current_user_id(token)
    
    try:
        user = auth_service.update_user_profile(
            user_id=user_id,
            first_name=first_name,
            last_name=last_name,
            company_name=company_name,
        )
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# ==================== Password Management ====================

@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized or invalid password"},
    },
)
async def change_password(
    password_data: PasswordChange,
    token: str = None,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Change user password.
    
    Args:
        password_data: Password change data
        token: JWT token
        auth_service: Authentication service
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If password change fails
    """
    user_id = get_current_user_id(token)
    
    try:
        auth_service.change_password(
            user_id=user_id,
            old_password=password_data.old_password,
            new_password=password_data.new_password,
        )
        return {"message": "Password changed successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )


@router.post(
    "/reset-password",
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid reset token or user not found"},
    },
)
async def reset_password(
    password_data: PasswordReset,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Reset user password.
    
    Args:
        password_data: Password reset data
        auth_service: Authentication service
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If password reset fails
    """
    try:
        auth_service.reset_password(
            email=password_data.email,
            new_password=password_data.new_password,
        )
        return {"message": "Password reset successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# ==================== MFA Support ====================

@router.post(
    "/mfa/setup",
    response_model=MFASetup,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
async def setup_mfa(
    token: str = None,
    auth_service: AuthService = Depends(get_auth_service),
) -> MFASetup:
    """Setup MFA for user.
    
    Args:
        token: JWT token
        auth_service: Authentication service
        
    Returns:
        MFA setup response
        
    Raises:
        HTTPException: If setup fails
    """
    user_id = get_current_user_id(token)
    
    try:
        mfa_setup = auth_service.setup_mfa(user_id)
        return mfa_setup
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/mfa/verify",
    status_code=status.HTTP_200_OK,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid MFA code"},
    },
)
async def verify_mfa(
    mfa_data: MFAVerify,
    token: str = None,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    """Verify MFA code.
    
    Args:
        mfa_data: MFA verification data
        token: JWT token
        auth_service: Authentication service
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If verification fails
    """
    user_id = get_current_user_id(token)
    
    try:
        auth_service.verify_mfa(user_id, mfa_data)
        return {"message": "MFA verified successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )


# ==================== Health Check ====================

@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> dict:
    """Health check endpoint.
    
    Returns:
        Health status
    """
    return {"status": "healthy", "service": "authentication"}
