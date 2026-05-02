# FastAPI Project Structure Documentation

## Overview

This document describes the complete project structure for the AI SEO Agent SaaS Platform backend built with FastAPI.

## Directory Structure

```
ai-seo-agent-backend/
├── app/                           # Main application package
│   ├── __init__.py
│   ├── main.py                    # Application entry point
│   ├── config.py                  # Configuration management
│   │
│   ├── core/                      # Core application modules
│   │   ├── __init__.py
│   │   ├── config.py              # Core configuration (settings)
│   │   ├── security.py            # Security utilities (JWT, hashing)
│   │   └── logging.py             # Logging configuration
│   │
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── base.py                # Base model class
│   │   ├── user.py                # User model
│   │   ├── goal.py                # SEO Goal model
│   │   ├── agent.py               # AI Agent model
│   │   ├── ranking.py             # Ranking model
│   │   ├── backlink.py            # Backlink model
│   │   ├── content.py             # Content model
│   │   ├── competitor.py          # Competitor model
│   │   ├── brand_mention.py       # Brand Mention model
│   │   ├── analytics_metric.py    # Analytics Metric model
│   │   └── execution_log.py       # Execution Log model
│   │
│   ├── schemas/                   # Pydantic request/response models
│   │   ├── __init__.py
│   │   ├── common.py              # Common schemas (APIResponse, Pagination)
│   │   ├── user.py                # User schemas (UserCreate, UserUpdate, UserResponse)
│   │   ├── goal.py                # Goal schemas (GoalCreate, GoalUpdate, GoalResponse)
│   │   ├── agent.py               # Agent schemas (AgentCreate, AgentResponse)
│   │   ├── ranking.py             # Ranking schemas
│   │   ├── backlink.py            # Backlink schemas
│   │   ├── content.py             # Content schemas
│   │   ├── competitor.py          # Competitor schemas
│   │   ├── brand_mention.py       # Brand Mention schemas
│   │   ├── analytics_metric.py    # Analytics Metric schemas
│   │   └── execution_log.py       # Execution Log schemas
│   │
│   ├── services/                  # Business logic layer
│   │   ├── __init__.py
│   │   ├── base_service.py        # Base service class
│   │   ├── user_service.py        # User business logic
│   │   ├── goal_service.py        # Goal business logic
│   │   ├── agent_service.py       # Agent business logic
│   │   ├── ranking_service.py     # Ranking business logic
│   │   ├── backlink_service.py    # Backlink business logic
│   │   ├── content_service.py     # Content business logic
│   │   ├── competitor_service.py  # Competitor business logic
│   │   ├── brand_mention_service.py # Brand Mention business logic
│   │   ├── analytics_service.py   # Analytics business logic
│   │   └── execution_log_service.py # Execution Log business logic
│   │
│   ├── routers/                   # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py                # Authentication routes (login, register, logout)
│   │   ├── users.py               # User routes (CRUD operations)
│   │   ├── goals.py               # Goal routes (CRUD operations)
│   │   ├── agents.py              # Agent routes (status, tasks)
│   │   ├── rankings.py            # Ranking routes
│   │   ├── backlinks.py           # Backlink routes
│   │   ├── content.py             # Content routes
│   │   ├── competitors.py         # Competitor routes
│   │   ├── brand_mentions.py      # Brand Mention routes
│   │   ├── analytics.py           # Analytics routes
│   │   ├── execution_logs.py      # Execution Log routes
│   │   └── health.py              # Health check routes
│   │
│   ├── utils/                     # Utility functions
│   │   ├── __init__.py
│   │   ├── database.py            # Database utilities (session management)
│   │   ├── exceptions.py          # Custom exception classes
│   │   ├── validators.py          # Input validation functions
│   │   ├── decorators.py          # Custom decorators
│   │   └── helpers.py             # Helper functions
│   │
│   ├── middleware/                # Custom middleware
│   │   ├── __init__.py
│   │   ├── error_handler.py       # Error handling middleware
│   │   ├── cors.py                # CORS configuration
│   │   ├── security.py            # Security headers middleware
│   │   └── logging.py             # Request/response logging middleware
│   │
│   └── dependencies/              # FastAPI dependencies
│       ├── __init__.py
│       ├── auth.py                # Authentication dependencies
│       └── database.py            # Database dependencies
│
├── migrations/                    # Alembic database migrations
│   ├── env.py                     # Alembic environment configuration
│   ├── script.py.mako             # Alembic script template
│   ├── alembic.ini                # Alembic configuration file
│   └── versions/                  # Migration files
│       ├── 001_initial_schema.py
│       ├── 002_add_indexes.py
│       └── ...
│
├── tests/                         # Test suite
│   ├── __init__.py
│   ├── conftest.py                # Pytest configuration and fixtures
│   ├── unit/                      # Unit tests
│   │   ├── __init__.py
│   │   ├── test_user_service.py
│   │   ├── test_goal_service.py
│   │   ├── test_agent_service.py
│   │   ├── test_validators.py
│   │   └── test_exceptions.py
│   ├── integration/               # Integration tests
│   │   ├── __init__.py
│   │   ├── test_auth_endpoints.py
│   │   ├── test_user_endpoints.py
│   │   ├── test_goal_endpoints.py
│   │   ├── test_agent_endpoints.py
│   │   └── test_health_endpoints.py
│   └── fixtures/                  # Test fixtures and mocks
│       ├── __init__.py
│       ├── user_fixtures.py
│       ├── goal_fixtures.py
│       └── agent_fixtures.py
│
├── logs/                          # Application logs
│   ├── app.log                    # General application log
│   └── error.log                  # Error log
│
├── .env                           # Environment variables (not in Git)
├── .env.example                   # Environment variables template
├── .gitignore                     # Git ignore file
├── .dockerignore                  # Docker ignore file
├── Dockerfile                     # Docker image configuration
├── docker-compose.yml             # Docker Compose configuration
├── pyproject.toml                 # Poetry configuration
├── requirements.txt               # Pip requirements
├── main.py                        # Application entry point (wrapper)
├── pytest.ini                     # Pytest configuration
├── README.md                      # Project documentation
└── CONTRIBUTING.md                # Contribution guidelines
```

## Module Descriptions

### app/core/

**Purpose**: Core application configuration and utilities

- **config.py**: Pydantic Settings for environment variables and configuration
- **security.py**: JWT token generation/validation, password hashing
- **logging.py**: Logging configuration and setup

### app/models/

**Purpose**: SQLAlchemy ORM models representing database tables

**Key Models**:
- **User**: User accounts and authentication
- **Goal**: SEO goals with keywords, locations, ranking targets
- **Agent**: AI agent instances and configurations
- **Ranking**: Keyword rankings over time
- **Backlink**: Backlink profiles and tracking
- **Content**: Generated and published content
- **Competitor**: Competitor analysis data
- **BrandMention**: Brand mention tracking
- **AnalyticsMetric**: Performance metrics
- **ExecutionLog**: AI agent execution logs

### app/schemas/

**Purpose**: Pydantic models for request/response validation

**Naming Convention**:
- `{Resource}Create`: Request model for creating resource
- `{Resource}Update`: Request model for updating resource
- `{Resource}Response`: Response model for returning resource
- `{Resource}List`: Response model for listing resources

### app/services/

**Purpose**: Business logic layer

**Responsibilities**:
- Data validation
- Business rule enforcement
- Database operations
- External API calls
- Error handling

**Base Service Pattern**:
```python
class BaseService:
    def __init__(self, db: Session):
        self.db = db
    
    async def create(self, obj_in: CreateSchema) -> Model:
        pass
    
    async def read(self, id: UUID) -> Model:
        pass
    
    async def update(self, id: UUID, obj_in: UpdateSchema) -> Model:
        pass
    
    async def delete(self, id: UUID) -> bool:
        pass
    
    async def list(self, skip: int = 0, limit: int = 10) -> List[Model]:
        pass
```

### app/routers/

**Purpose**: API endpoint handlers

**Responsibilities**:
- Request validation
- Authentication/authorization
- Calling services
- Response formatting
- Error handling

**Route Organization**:
- `/api/v1/auth/` - Authentication endpoints
- `/api/v1/users/` - User management endpoints
- `/api/v1/goals/` - Goal management endpoints
- `/api/v1/agents/` - Agent management endpoints
- `/api/v1/rankings/` - Ranking endpoints
- `/api/v1/backlinks/` - Backlink endpoints
- `/api/v1/content/` - Content endpoints
- `/api/v1/competitors/` - Competitor endpoints
- `/api/v1/brand-mentions/` - Brand mention endpoints
- `/api/v1/analytics/` - Analytics endpoints
- `/api/v1/execution-logs/` - Execution log endpoints
- `/health/` - Health check endpoints

### app/utils/

**Purpose**: Utility functions and helpers

- **database.py**: Database session management, connection pooling
- **exceptions.py**: Custom exception classes
- **validators.py**: Input validation functions
- **decorators.py**: Custom decorators (auth, logging, caching)
- **helpers.py**: General helper functions

### app/middleware/

**Purpose**: Custom middleware for request/response processing

- **error_handler.py**: Global error handling
- **cors.py**: CORS configuration
- **security.py**: Security headers
- **logging.py**: Request/response logging

### app/dependencies/

**Purpose**: FastAPI dependency injection

- **auth.py**: Authentication dependencies (get_current_user)
- **database.py**: Database session dependency

### migrations/

**Purpose**: Database schema versioning with Alembic

**Structure**:
- `env.py`: Alembic environment configuration
- `alembic.ini`: Alembic settings
- `versions/`: Migration files (auto-generated)

### tests/

**Purpose**: Automated testing

**Structure**:
- `unit/`: Unit tests for services and utilities
- `integration/`: Integration tests for API endpoints
- `fixtures/`: Test data and mocks
- `conftest.py`: Pytest configuration and shared fixtures

## Data Flow

### Request Flow

```
HTTP Request
    ↓
Middleware (CORS, Security Headers, Logging)
    ↓
Router (Route Handler)
    ↓
Dependency Injection (Authentication, Database Session)
    ↓
Request Validation (Pydantic Schema)
    ↓
Service Layer (Business Logic)
    ↓
Database Layer (SQLAlchemy ORM)
    ↓
Response Formatting (Pydantic Schema)
    ↓
Middleware (Response Processing)
    ↓
HTTP Response
```

### Service Layer Pattern

```
Router
    ↓
Service (Business Logic)
    ├── Validation
    ├── Authorization
    ├── Database Operations
    ├── External API Calls
    └── Error Handling
    ↓
Database Models
    ↓
Database
```

## Configuration Management

### Environment Variables

Configuration is managed through environment variables:

```env
# Application
APP_NAME=AI SEO Agent SaaS
ENVIRONMENT=development
DEBUG=False

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_seo_agent

# Security
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# External APIs
CLERK_SECRET_KEY=your-clerk-key
OPENAI_API_KEY=your-openai-key
```

### Settings Class

```python
class Settings(BaseSettings):
    APP_NAME: str
    ENVIRONMENT: str
    DEBUG: bool
    DATABASE_URL: str
    SECRET_KEY: str
    # ... more settings
    
    class Config:
        env_file = ".env"
```

## Error Handling

### Custom Exceptions

```python
class AppException(Exception):
    """Base application exception"""
    
class NotFoundException(AppException):
    """Resource not found"""
    
class UnauthorizedException(AppException):
    """Unauthorized access"""
    
class ValidationException(AppException):
    """Validation error"""
```

### Exception Handlers

```python
@app.exception_handler(AppException)
async def app_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )
```

## Logging

### Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General informational messages
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for failures
- **CRITICAL**: Critical errors requiring immediate attention

### Log Files

- `logs/app.log`: General application log
- `logs/error.log`: Error-specific log

## Testing Strategy

### Unit Tests

Test individual components in isolation:
- Services
- Validators
- Utilities
- Decorators

### Integration Tests

Test API endpoints end-to-end:
- Authentication endpoints
- CRUD operations
- Error handling
- Authorization

### Test Fixtures

Reusable test data:
- User fixtures
- Goal fixtures
- Agent fixtures

## Best Practices

### 1. Separation of Concerns

- **Routers**: Handle HTTP requests/responses
- **Services**: Implement business logic
- **Models**: Define database schema
- **Schemas**: Validate request/response data

### 2. Dependency Injection

Use FastAPI's dependency injection for:
- Database sessions
- Authentication
- Configuration
- External services

### 3. Error Handling

- Use custom exceptions
- Provide meaningful error messages
- Log errors appropriately
- Return appropriate HTTP status codes

### 4. Validation

- Validate at schema level (Pydantic)
- Validate at service level (business rules)
- Validate at database level (constraints)

### 5. Security

- Hash passwords
- Use JWT tokens
- Validate input
- Implement CORS
- Add security headers

### 6. Logging

- Log important events
- Log errors with context
- Use appropriate log levels
- Rotate log files

### 7. Testing

- Write unit tests for services
- Write integration tests for endpoints
- Use fixtures for test data
- Aim for >80% code coverage

## Related Documentation

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

---

**Last Updated**: 2024
**Maintained By**: Development Team
