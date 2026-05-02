# Task 1.5: Create FastAPI Project Structure - Complete Guide

## Overview

This guide provides step-by-step instructions for creating a FastAPI project structure for the AI SEO Agent SaaS Platform backend. FastAPI is a modern, fast web framework for building APIs with Python 3.7+.

## Prerequisites

- Python 3.11+ installed
- pip or Poetry package manager
- Git configured
- Virtual environment tool (venv or Poetry)
- Text editor or IDE (VS Code, PyCharm, etc.)

## Step 1: Initialize FastAPI Project

### 1.1 Create Project Directory

```bash
# Create project directory
mkdir ai-seo-agent-backend
cd ai-seo-agent-backend

# Initialize Git repository
git init
```

### 1.2 Create Virtual Environment

**Using venv:**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

**Using Poetry (recommended):**
```bash
# Initialize Poetry project
poetry init

# Create virtual environment
poetry shell
```

### 1.3 Install FastAPI and Dependencies

**Using pip:**
```bash
pip install fastapi uvicorn python-dotenv pydantic sqlalchemy psycopg2-binary alembic
```

**Using Poetry:**
```bash
poetry add fastapi uvicorn python-dotenv pydantic sqlalchemy psycopg2-binary alembic
```

### 1.4 Create requirements.txt

```bash
# Generate requirements.txt
pip freeze > requirements.txt
```

**Or manually create requirements.txt:**
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-dotenv==1.0.0
pydantic==2.5.0
pydantic-settings==2.1.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
alembic==1.12.1
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
email-validator==2.1.0
```

## Step 2: Set Up Project Directory Structure

### 2.1 Create Directory Structure

```bash
mkdir -p app/{models,schemas,services,routers,core,utils}
mkdir -p tests/{unit,integration}
mkdir -p migrations/versions
mkdir -p logs
```

### 2.2 Project Structure Overview

```
ai-seo-agent-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Application entry point
│   ├── config.py               # Configuration management
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py           # Core configuration
│   │   ├── security.py         # Security utilities
│   │   └── logging.py          # Logging configuration
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py             # User model
│   │   ├── goal.py             # SEO Goal model
│   │   ├── agent.py            # AI Agent model
│   │   ├── ranking.py          # Ranking model
│   │   ├── backlink.py         # Backlink model
│   │   ├── content.py          # Content model
│   │   ├── competitor.py       # Competitor model
│   │   ├── brand_mention.py    # Brand Mention model
│   │   ├── analytics_metric.py # Analytics Metric model
│   │   └── execution_log.py    # Execution Log model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py             # User schemas
│   │   ├── goal.py             # Goal schemas
│   │   ├── agent.py            # Agent schemas
│   │   └── common.py           # Common schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── user_service.py     # User business logic
│   │   ├── goal_service.py     # Goal business logic
│   │   ├── agent_service.py    # Agent business logic
│   │   └── analytics_service.py # Analytics business logic
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py             # Authentication routes
│   │   ├── users.py            # User routes
│   │   ├── goals.py            # Goal routes
│   │   ├── agents.py           # Agent routes
│   │   └── health.py           # Health check routes
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── database.py         # Database utilities
│   │   ├── exceptions.py       # Custom exceptions
│   │   └── validators.py       # Input validators
│   └── middleware/
│       ├── __init__.py
│       ├── error_handler.py    # Error handling middleware
│       └── cors.py             # CORS middleware
├── migrations/
│   ├── env.py                  # Alembic environment
│   ├── script.py.mako          # Alembic script template
│   ├── alembic.ini             # Alembic configuration
│   └── versions/               # Migration files
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Pytest configuration
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_user_service.py
│   │   ├── test_goal_service.py
│   │   └── test_validators.py
│   └── integration/
│       ├── __init__.py
│       ├── test_auth_endpoints.py
│       ├── test_goal_endpoints.py
│       └── test_user_endpoints.py
├── .env.example                # Environment variables template
├── .env                        # Environment variables (not in Git)
├── .gitignore                  # Git ignore file
├── .dockerignore               # Docker ignore file
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── pyproject.toml              # Poetry configuration
├── requirements.txt            # Pip requirements
├── main.py                     # Application entry point
└── README.md                   # Project documentation
```

## Step 3: Configure Logging and Error Handling

### 3.1 Create Logging Configuration

Create `app/core/logging.py`:

```python
import logging
import logging.config
from pathlib import Path
from typing import Dict, Any

# Create logs directory if it doesn't exist
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

LOGGING_CONFIG: Dict[str, Any] = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "DEBUG",
            "formatter": "default",
            "stream": "ext://sys.stdout",
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "INFO",
            "formatter": "detailed",
            "filename": LOG_DIR / "app.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 10,
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "ERROR",
            "formatter": "detailed",
            "filename": LOG_DIR / "error.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 10,
        },
    },
    "loggers": {
        "": {
            "level": "INFO",
            "handlers": ["console", "file", "error_file"],
        },
        "uvicorn": {
            "level": "INFO",
            "handlers": ["console", "file"],
        },
        "sqlalchemy": {
            "level": "WARNING",
            "handlers": ["console", "file"],
        },
    },
}

def setup_logging():
    """Configure logging for the application."""
    logging.config.dictConfig(LOGGING_CONFIG)
    return logging.getLogger(__name__)
```

### 3.2 Create Error Handling Middleware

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
        content={"detail": exc.detail, "error_code": exc.error_code},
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

### 3.3 Create Custom Exceptions

Create `app/utils/exceptions.py`:

```python
from fastapi import status

class AppException(Exception):
    """Base application exception."""
    
    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_code: str = "APP_ERROR",
    ):
        self.detail = detail
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.detail)

class NotFoundException(AppException):
    """Resource not found exception."""
    
    def __init__(self, resource: str, resource_id: str):
        super().__init__(
            detail=f"{resource} with id {resource_id} not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND",
        )

class UnauthorizedException(AppException):
    """Unauthorized exception."""
    
    def __init__(self, detail: str = "Unauthorized"):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="UNAUTHORIZED",
        )

class ForbiddenException(AppException):
    """Forbidden exception."""
    
    def __init__(self, detail: str = "Forbidden"):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

class ValidationException(AppException):
    """Validation exception."""
    
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
        )
```

## Step 4: Set Up Environment Configuration

### 4.1 Create Environment Configuration

Create `app/core/config.py`:

```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    APP_NAME: str = "AI SEO Agent SaaS"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Redis
    REDIS_URL: Optional[str] = None
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    # External APIs
    CLERK_SECRET_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

### 4.2 Create .env.example

Create `.env.example`:

```env
# Application
APP_NAME=AI SEO Agent SaaS
APP_VERSION=1.0.0
DEBUG=False
ENVIRONMENT=development

# Server
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_seo_agent

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]

# Logging
LOG_LEVEL=INFO

# External APIs
CLERK_SECRET_KEY=your-clerk-secret-key
OPENAI_API_KEY=your-openai-api-key
```

## Step 5: Create Base API Response Models

### 5.1 Create Common Schemas

Create `app/schemas/common.py`:

```python
from pydantic import BaseModel
from typing import Generic, TypeVar, Optional, Any
from datetime import datetime

T = TypeVar("T")

class APIResponse(BaseModel, Generic[T]):
    """Generic API response model."""
    
    success: bool
    message: str
    data: Optional[T] = None
    error: Optional[str] = None
    timestamp: datetime = datetime.utcnow()

class PaginationParams(BaseModel):
    """Pagination parameters."""
    
    skip: int = 0
    limit: int = 10
    
    class Config:
        ge = 0

class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response model."""
    
    items: list[T]
    total: int
    skip: int
    limit: int
    pages: int

class HealthCheckResponse(BaseModel):
    """Health check response."""
    
    status: str
    version: str
    environment: str
    timestamp: datetime
```

## Step 6: Set Up CORS and Security Headers

### 6.1 Create CORS Configuration

Create `app/middleware/cors.py`:

```python
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

def setup_cors(app):
    """Configure CORS middleware."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )
```

### 6.2 Create Security Headers Middleware

Create `app/middleware/security.py`:

```python
from fastapi import Request
from fastapi.responses import Response

async def security_headers_middleware(request: Request, call_next):
    """Add security headers to response."""
    response = await call_next(request)
    
    # Add security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    
    return response
```

## Step 7: Create Health Check Endpoint

### 7.1 Create Health Check Router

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

## Step 8: Create Main Application File

### 8.1 Create main.py

Create `app/main.py`:

```python
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZIPMiddleware
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.logging import setup_logging
from app.middleware.cors import setup_cors
from app.middleware.security import security_headers_middleware
from app.middleware.error_handler import (
    app_exception_handler,
    validation_exception_handler,
    general_exception_handler,
)
from app.utils.exceptions import AppException
from fastapi.exceptions import RequestValidationError
from app.routers import health

# Setup logging
logger = setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    
    yield
    
    # Shutdown
    logger.info(f"Shutting down {settings.APP_NAME}")

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered SEO optimization platform",
    lifespan=lifespan,
)

# Setup CORS
setup_cors(app)

# Add middleware
app.add_middleware(GZIPMiddleware, minimum_size=1000)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])
app.middleware("http")(security_headers_middleware)

# Add exception handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include routers
app.include_router(health.router)

@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
```

## Step 9: Document Project Structure

### 9.1 Create README.md

Create `README.md`:

```markdown
# AI SEO Agent SaaS - Backend API

FastAPI-based backend for the AI SEO Agent SaaS Platform.

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+ (optional)

### Installation

1. Clone repository
2. Create virtual environment: `python -m venv venv`
3. Activate: `source venv/bin/activate` (macOS/Linux) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and configure
6. Run migrations: `alembic upgrade head`
7. Start server: `python main.py`

### API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

See `docs/FASTAPI_PROJECT_STRUCTURE.md` for detailed structure documentation.

## Development

### Running Tests
```bash
pytest
```

### Running Linter
```bash
flake8 app/
```

### Running Type Checker
```bash
mypy app/
```

## Deployment

See `docs/DEPLOYMENT_GUIDE.md` for deployment instructions.
```

## Verification Checklist

- [ ] Project directory created
- [ ] Virtual environment created and activated
- [ ] FastAPI and dependencies installed
- [ ] Project directory structure created
- [ ] Logging configuration created
- [ ] Error handling middleware created
- [ ] Custom exceptions created
- [ ] Environment configuration created
- [ ] .env.example created
- [ ] Base API response models created
- [ ] CORS configuration created
- [ ] Security headers middleware created
- [ ] Health check endpoint created
- [ ] Main application file created
- [ ] README.md created
- [ ] Project structure documented

## Next Steps

1. **Task 1.6**: Implement Database Schema and Migrations
2. **Task 1.7**: Setup Authentication System
3. **Task 1.8**: Create Base API Endpoints

## Support and Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

**Status**: ✅ Complete
**Last Updated**: 2024
**Maintained By**: Development Team
