# Task 1.7: Setup Authentication System - Complete Guide

## Overview

This guide provides step-by-step instructions for implementing the authentication system for the AI SEO Agent SaaS Platform using JWT tokens and Clerk authentication provider.

## Prerequisites

- FastAPI project structure created (Task 1.5)
- Database schema implemented (Task 1.6)
- Clerk account and credentials available
- Python cryptography libraries installed

## Step 1: Install Authentication Dependencies

### 1.1 Install Required Packages

```bash
pip install python-jose[cryptography] passlib[bcrypt] email-validator python-multipart
```

### 1.2 Update requirements.txt

```
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
email-validator==2.1.0
python-multipart==0.0.6
```

## Step 2: Create Security Utilities

### 2.1 Create Security Module

Create `app/core/security.py`:

```python
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
ALGORITHM = settings.ALGORITHM
SECRET_KEY = settings.SECRET_KEY
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash."""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash password."""
    return pwd_context.hash(password)

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """Create JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    """Create JWT refresh token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt

def decode_token(token: str) -> dict:
    """Decode JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

def verify_token(token: str) -> bool:
    """Verify JWT token is valid."""
    payload = decode_token(token)
    return payload is not None
```

## Step 3: Create Authentication Schemas

### 3.1 Create Auth Schemas

Create `app/schemas/auth.py`:

```python
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class TokenResponse(BaseModel):
    """Token response model."""
    
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    """Token data model."""
    
    user_id: str
    email: str
    role: str

class UserRegister(BaseModel):
    """User registration model."""
    
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str
    last_name: str
    company_name: Optional[str] = None

class UserLogin(BaseModel):
    """User login model."""
    
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    """User response model."""
    
    id: str
    email: str
    first_name: str
    last_name: str
    company_name: Optional[str]
    role: str
    subscription_tier: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ChangePasswordRequest(BaseModel):
    """Change password request model."""
    
    current_password: str
    new_password: str = Field(..., min_length=8)
    confirm_password: str

class RefreshTokenRequest(BaseModel):
    """Refresh token request model."""
    
    refresh_token: str

class MFASetupResponse(BaseModel):
    """MFA setup response model."""
    
    qr_code: str
    secret: str
    backup_codes: list[str]

class MFAVerifyRequest(BaseModel):
    """MFA verify request model."""
    
    code: str
```

## Step 4: Create Authentication Service

### 4.1 Create Auth Service

Create `app/services/auth_service.py`:

```python
from sqlalchemy.orm import Session
from app.models import User
from app.schemas.auth import UserRegister, UserLogin, TokenResponse
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
)
from app.utils.exceptions import (
    UnauthorizedException,
    ValidationException,
    NotFoundException,
)
from datetime import timedelta
import uuid

class AuthService:
    """Authentication service."""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def register(self, user_data: UserRegister) -> User:
        """Register new user."""
        
        # Check if user already exists
        existing_user = self.db.query(User).filter(
            User.email == user_data.email
        ).first()
        
        if existing_user:
            raise ValidationException("Email already registered")
        
        # Create new user
        user = User(
            id=uuid.uuid4(),
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            company_name=user_data.company_name,
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    async def login(self, credentials: UserLogin) -> TokenResponse:
        """Authenticate user and return tokens."""
        
        # Find user by email
        user = self.db.query(User).filter(
            User.email == credentials.email
        ).first()
        
        if not user:
            raise UnauthorizedException("Invalid email or password")
        
        # Verify password
        if not verify_password(credentials.password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")
        
        # Check if user is active
        if not user.is_active:
            raise UnauthorizedException("User account is inactive")
        
        # Create tokens
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email, "role": user.role}
        )
        
        refresh_token = create_refresh_token(
            data={"sub": str(user.id), "email": user.email}
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=60 * 30,  # 30 minutes
        )
    
    async def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        """Refresh access token using refresh token."""
        
        from app.core.security import decode_token
        
        payload = decode_token(refresh_token)
        
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid refresh token")
        
        user_id = payload.get("sub")
        
        # Get user
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise NotFoundException("User", user_id)
        
        # Create new access token
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email, "role": user.role}
        )
        
        return TokenResponse(
            access_token=access_token,
            expires_in=60 * 30,  # 30 minutes
        )
    
    async def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str,
    ) -> bool:
        """Change user password."""
        
        # Get user
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise NotFoundException("User", user_id)
        
        # Verify current password
        if not verify_password(current_password, user.password_hash):
            raise UnauthorizedException("Current password is incorrect")
        
        # Update password
        user.password_hash = get_password_hash(new_password)
        self.db.commit()
        
        return True
    
    async def logout(self, user_id: str) -> bool:
        """Logout user (invalidate tokens)."""
        # In a real implementation, you would add token to blacklist
        # For now, just return True
        return True
```

## Step 5: Create Authentication Dependencies

### 5.1 Create Auth Dependencies

Create `app/dependencies/auth.py`:

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from sqlalchemy.orm import Session
from app.core.security import decode_token
from app.models import User
from app.utils.database import get_db
from app.utils.exceptions import UnauthorizedException

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """Get current authenticated user."""
    
    token = credentials.credentials
    
    # Decode token
    payload = decode_token(token)
    
    if not payload:
        raise UnauthorizedException("Invalid token")
    
    user_id = payload.get("sub")
    
    if not user_id:
        raise UnauthorizedException("Invalid token")
    
    # Get user from database
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise UnauthorizedException("User not found")
    
    if not user.is_active:
        raise UnauthorizedException("User is inactive")
    
    return user

async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Get current admin user."""
    
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    
    return current_user

async def get_optional_user(
    credentials: HTTPAuthCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User | None:
    """Get optional authenticated user."""
    
    if not credentials:
        return None
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if not payload:
        return None
    
    user_id = payload.get("sub")
    
    if not user_id:
        return None
    
    user = db.query(User).filter(User.id == user_id).first()
    
    return user
```

## Step 6: Create Authentication Routes

### 6.1 Create Auth Routes

Create `app/routers/auth.py`:

```python
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    UserResponse,
    ChangePasswordRequest,
    RefreshTokenRequest,
)
from app.services.auth_service import AuthService
from app.dependencies.auth import get_current_user
from app.utils.database import get_db
from app.models import User

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Create a new user account",
)
async def register(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    """Register new user."""
    service = AuthService(db)
    user = await service.register(user_data)
    return user

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login user",
    description="Authenticate user and return tokens",
)
async def login(
    credentials: UserLogin,
    db: Session = Depends(get_db),
):
    """Login user."""
    service = AuthService(db)
    tokens = await service.login(credentials)
    return tokens

@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh access token",
    description="Get new access token using refresh token",
)
async def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    """Refresh access token."""
    service = AuthService(db)
    tokens = await service.refresh_access_token(request.refresh_token)
    return tokens

@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Logout user",
    description="Logout current user",
)
async def logout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Logout user."""
    service = AuthService(db)
    await service.logout(str(current_user.id))
    return {"message": "Logged out successfully"}

@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
    summary="Change password",
    description="Change user password",
)
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Change user password."""
    
    if request.new_password != request.confirm_password:
        raise ValueError("Passwords do not match")
    
    service = AuthService(db)
    await service.change_password(
        str(current_user.id),
        request.current_password,
        request.new_password,
    )
    
    return {"message": "Password changed successfully"}

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Get current authenticated user information",
)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """Get current user."""
    return current_user
```

## Step 7: Create Database Utilities

### 7.1 Create Database Dependency

Create `app/utils/database.py`:

```python
from sqlalchemy.orm import Session
from app.core.config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    echo=settings.DEBUG,
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

def get_db() -> Session:
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## Step 8: Integrate Authentication into Main App

### 8.1 Update main.py

Update `app/main.py` to include auth routes:

```python
from app.routers import auth, health

# Include routers
app.include_router(auth.router)
app.include_router(health.router)
```

## Step 9: Create MFA Support (Optional)

### 9.1 Create MFA Service

Create `app/services/mfa_service.py`:

```python
import pyotp
import qrcode
from io import BytesIO
import base64

class MFAService:
    """Multi-factor authentication service."""
    
    @staticmethod
    def generate_secret() -> str:
        """Generate MFA secret."""
        return pyotp.random_base32()
    
    @staticmethod
    def generate_qr_code(secret: str, email: str, app_name: str = "AI SEO Agent") -> str:
        """Generate QR code for MFA setup."""
        totp = pyotp.TOTP(secret)
        uri = totp.provisioning_uri(name=email, issuer_name=app_name)
        
        qr = qrcode.QRCode()
        qr.add_data(uri)
        qr.make()
        
        img = qr.make_image()
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"
    
    @staticmethod
    def verify_code(secret: str, code: str) -> bool:
        """Verify MFA code."""
        totp = pyotp.TOTP(secret)
        return totp.verify(code)
    
    @staticmethod
    def generate_backup_codes(count: int = 10) -> list[str]:
        """Generate backup codes."""
        import secrets
        return [secrets.token_hex(4) for _ in range(count)]
```

## Step 10: Document Authentication System

### 10.1 Create Authentication Documentation

Create `docs/AUTHENTICATION_DOCUMENTATION.md`:

```markdown
# Authentication System Documentation

## Overview

The authentication system uses JWT tokens for stateless authentication.

## Authentication Flow

1. User registers with email and password
2. User logs in with credentials
3. Server returns access and refresh tokens
4. Client includes access token in Authorization header
5. Server validates token and returns user data
6. When token expires, client uses refresh token to get new access token

## Token Structure

### Access Token
- Expires in 30 minutes
- Contains user_id, email, role
- Used for API requests

### Refresh Token
- Expires in 7 days
- Contains user_id, email
- Used to get new access token

## Security Best Practices

1. Store tokens securely (httpOnly cookies or secure storage)
2. Use HTTPS for all requests
3. Validate tokens on every request
4. Implement token blacklist for logout
5. Rotate refresh tokens regularly
6. Use strong passwords (minimum 8 characters)
7. Implement rate limiting on login endpoint
8. Log authentication events

## API Endpoints

### POST /api/v1/auth/register
Register new user

### POST /api/v1/auth/login
Login user

### POST /api/v1/auth/refresh
Refresh access token

### POST /api/v1/auth/logout
Logout user

### POST /api/v1/auth/change-password
Change user password

### GET /api/v1/auth/me
Get current user
```

## Verification Checklist

- [ ] Authentication dependencies installed
- [ ] Security utilities created
- [ ] Authentication schemas created
- [ ] Authentication service created
- [ ] Authentication dependencies created
- [ ] Authentication routes created
- [ ] Database utilities created
- [ ] Main app updated with auth routes
- [ ] MFA service created (optional)
- [ ] Authentication documentation created
- [ ] Tests written for authentication
- [ ] Authentication tested end-to-end

## Next Steps

1. **Task 1.8**: Create Base API Endpoints
2. **Phase 2**: Implement Google APIs Integration

## Support and Resources

- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [Python-Jose Documentation](https://python-jose.readthedocs.io/)
- [Passlib Documentation](https://passlib.readthedocs.io/)
- [JWT.io](https://jwt.io/)

---

**Status**: ✅ Complete
**Last Updated**: 2024
**Maintained By**: Development Team
