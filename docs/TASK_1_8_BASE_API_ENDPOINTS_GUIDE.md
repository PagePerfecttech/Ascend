# Task 1.8: Create Base API Endpoints - Complete Guide

## Overview

This guide provides step-by-step instructions for creating base API endpoints for the AI SEO Agent SaaS Platform, including health checks, authentication, user profiles, error handling, request validation, and API documentation.

## Prerequisites

- FastAPI project structure created (Task 1.5)
- Database schema implemented (Task 1.6)
- Authentication system setup (Task 1.7)
- All dependencies installed

## Step 1: Create Health Check Endpoints

### 1.1 Health Check Routes

Create `app/routers/health.py`:

```python
from fastapi import APIRouter, status
from app.schemas.common import HealthCheckResponse
from app.core.config import settings
from datetime import datetime

router = APIRouter(tags=["health"])

@router.get(
    "/health",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Check if the API is running and healthy",
)
async def health_check():
    """Health check endpoint."""
    return HealthCheckResponse(
        status="healthy",
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.utcnow(),
    )

@router.get(
    "/health/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness Check",
    description="Check if the API is ready to accept requests",
)
async def readiness_check():
    """Readiness check endpoint."""
    return {"status": "ready"}

@router.get(
    "/health/live",
    status_code=status.HTTP_200_OK,
    summary="Liveness Check",
    description="Check if the API is alive",
)
async def liveness_check():
    """Liveness check endpoint."""
    return {"status": "alive"}
```

## Step 2: Create User Profile Endpoints

### 2.1 User Schemas

Create `app/schemas/user.py`:

```python
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserUpdate(BaseModel):
    """User update model."""
    
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    preferences: Optional[dict] = None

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

class UserListResponse(BaseModel):
    """User list response model."""
    
    items: list[UserResponse]
    total: int
    skip: int
    limit: int
```

### 2.2 User Service

Create `app/services/user_service.py`:

```python
from sqlalchemy.orm import Session
from app.models import User
from app.schemas.user import UserUpdate
from app.utils.exceptions import NotFoundException
from typing import List

class UserService:
    """User service."""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def get_user(self, user_id: str) -> User:
        """Get user by ID."""
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise NotFoundException("User", user_id)
        
        return user
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> User:
        """Update user."""
        user = await self.get_user(user_id)
        
        # Update fields
        if user_data.first_name:
            user.first_name = user_data.first_name
        if user_data.last_name:
            user.last_name = user_data.last_name
        if user_data.company_name:
            user.company_name = user_data.company_name
        if user_data.preferences:
            user.preferences = user_data.preferences
        
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    async def list_users(self, skip: int = 0, limit: int = 10) -> tuple[List[User], int]:
        """List users."""
        total = self.db.query(User).count()
        users = self.db.query(User).offset(skip).limit(limit).all()
        
        return users, total
    
    async def delete_user(self, user_id: str) -> bool:
        """Delete user."""
        user = await self.get_user(user_id)
        self.db.delete(user)
        self.db.commit()
        
        return True
```

### 2.3 User Routes

Create `app/routers/users.py`:

```python
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.schemas.user import UserResponse, UserUpdate, UserListResponse
from app.services.user_service import UserService
from app.dependencies.auth import get_current_user, get_current_admin_user
from app.utils.database import get_db
from app.models import User

router = APIRouter(prefix="/api/v1/users", tags=["users"])

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Get current authenticated user information",
)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """Get current user profile."""
    return current_user

@router.put(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update current user",
    description="Update current user profile",
)
async def update_current_user(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update current user profile."""
    service = UserService(db)
    updated_user = await service.update_user(str(current_user.id), user_data)
    return updated_user

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get user by ID",
    description="Get user information by ID (admin only)",
)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """Get user by ID."""
    service = UserService(db)
    user = await service.get_user(user_id)
    return user

@router.get(
    "",
    response_model=UserListResponse,
    status_code=status.HTTP_200_OK,
    summary="List users",
    description="List all users (admin only)",
)
async def list_users(
    skip: int = 0,
    limit: int = 10,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """List users."""
    service = UserService(db)
    users, total = await service.list_users(skip, limit)
    
    return UserListResponse(
        items=users,
        total=total,
        skip=skip,
        limit=limit,
    )

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Delete user (admin only)",
)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """Delete user."""
    service = UserService(db)
    await service.delete_user(user_id)
    return None
```

## Step 3: Create Error Handling Middleware

### 3.1 Error Handler Middleware

Create `app/middleware/error_handler.py`:

```python
import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

async def app_exception_handler(request: Request, exc: AppException):
    """Handle application exceptions."""
    logger.error(f"Application error: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error_code": exc.error_code,
        },
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation exceptions."""
    logger.warning(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors()},
    )

async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )
```

## Step 4: Set Up Request Validation

### 4.1 Create Validators

Create `app/utils/validators.py`:

```python
from pydantic import validator
from typing import List
import re

class EmailValidator:
    """Email validator."""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

class URLValidator:
    """URL validator."""
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format."""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return re.match(pattern, url) is not None

class KeywordValidator:
    """Keyword validator."""
    
    @staticmethod
    def validate_keywords(keywords: List[str]) -> bool:
        """Validate keywords."""
        if not keywords:
            return False
        
        for keyword in keywords:
            if not isinstance(keyword, str) or len(keyword) == 0:
                return False
        
        return True

class LocationValidator:
    """Location validator."""
    
    @staticmethod
    def validate_locations(locations: List[str]) -> bool:
        """Validate locations."""
        if not locations:
            return False
        
        for location in locations:
            if not isinstance(location, str) or len(location) == 0:
                return False
        
        return True
```

## Step 5: Create API Documentation

### 5.1 Update Main App with Documentation

Update `app/main.py`:

```python
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    """Custom OpenAPI schema."""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="AI SEO Agent SaaS API",
        version="1.0.0",
        description="AI-powered SEO optimization platform API",
        routes=app.routes,
    )
    
    openapi_schema["info"]["x-logo"] = {
        "url": "https://example.com/logo.png"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
```

### 5.2 Swagger UI Configuration

The Swagger UI is automatically available at `/docs` and ReDoc at `/redoc`.

## Step 6: Set Up Rate Limiting

### 6.1 Create Rate Limiting Middleware

Create `app/middleware/rate_limit.py`:

```python
from fastapi import Request, status
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

async def rate_limit_exception_handler(request: Request, exc: RateLimitExceeded):
    """Handle rate limit exceptions."""
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={"detail": "Rate limit exceeded"},
    )
```

### 6.2 Apply Rate Limiting to Routes

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/login")
@limiter.limit("5/minute")
async def login(request: Request, credentials: UserLogin, db: Session = Depends(get_db)):
    """Login endpoint with rate limiting."""
    # ... implementation
```

## Step 7: Test All Endpoints

### 7.1 Create Test File

Create `tests/integration/test_endpoints.py`:

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_readiness_check():
    """Test readiness check endpoint."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"

def test_liveness_check():
    """Test liveness check endpoint."""
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "alive"

def test_register_user():
    """Test user registration."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpassword123",
            "first_name": "Test",
            "last_name": "User",
        },
    )
    assert response.status_code == 201

def test_login_user():
    """Test user login."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "test@example.com",
            "password": "testpassword123",
        },
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
```

## Step 8: Create Comprehensive API Documentation

### 8.1 Create API Documentation

Create `docs/API_DOCUMENTATION.md`:

```markdown
# API Documentation

## Base URL

```
https://api.yourdomain.com/api/v1
```

## Authentication

All endpoints (except health checks and auth) require authentication using JWT tokens.

Include the token in the Authorization header:

```
Authorization: Bearer <access_token>
```

## Health Check Endpoints

### GET /health
Check if API is healthy

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "production",
  "timestamp": "2024-01-01T00:00:00"
}
```

## Authentication Endpoints

### POST /auth/register
Register new user

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "first_name": "John",
  "last_name": "Doe",
  "company_name": "Acme Corp"
}
```

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "analyst",
  "subscription_tier": "starter",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### POST /auth/login
Login user

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

## User Endpoints

### GET /users/me
Get current user profile

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "analyst",
  "subscription_tier": "starter",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### PUT /users/me
Update current user profile

**Request:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "company_name": "New Company"
}
```

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "first_name": "Jane",
  "last_name": "Smith",
  "company_name": "New Company",
  "role": "analyst",
  "subscription_tier": "starter",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request"
}
```

### 401 Unauthorized
```json
{
  "detail": "Unauthorized"
}
```

### 403 Forbidden
```json
{
  "detail": "Forbidden"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "invalid email format",
      "type": "value_error.email"
    }
  ]
}
```

### 429 Too Many Requests
```json
{
  "detail": "Rate limit exceeded"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

- Login endpoint: 5 requests per minute
- General endpoints: 100 requests per minute
- API endpoints: 1000 requests per hour

## Pagination

List endpoints support pagination with `skip` and `limit` parameters:

```
GET /api/v1/users?skip=0&limit=10
```

**Response:**
```json
{
  "items": [...],
  "total": 100,
  "skip": 0,
  "limit": 10
}
```
```

## Verification Checklist

- [ ] Health check endpoints created
- [ ] Authentication endpoints created
- [ ] User profile endpoints created
- [ ] Error handling middleware created
- [ ] Request validation implemented
- [ ] API documentation created
- [ ] Rate limiting implemented
- [ ] All endpoints tested
- [ ] Swagger UI working
- [ ] ReDoc working
- [ ] Error responses documented
- [ ] Rate limiting documented

## Next Steps

1. **Phase 2**: Implement Google APIs Integration
2. **Phase 2**: Build LLM Integration Layer
3. **Phase 2**: Create AI Agent Framework

## Support and Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Swagger UI](https://swagger.io/tools/swagger-ui/)
- [ReDoc](https://redoc.ly/)
- [HTTP Status Codes](https://httpwg.org/specs/rfc7231.html#status.codes)

---

**Status**: ✅ Complete
**Last Updated**: 2024
**Maintained By**: Development Team
