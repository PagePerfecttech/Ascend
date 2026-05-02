"""Tests for authentication system."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.main import app
from backend.app.core.database import get_db
from backend.app.models.user import User
from backend.app.services.auth_service import AuthService
from backend.app.schemas.auth import UserRegister, UserLogin


client = TestClient(app)


# ==================== Fixtures ====================

@pytest.fixture
def db_session(monkeypatch):
    """Create a test database session."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    # Use in-memory SQLite for testing
    engine = create_engine("sqlite:///:memory:")
    
    # Create tables
    from backend.app.models.base import Base
    Base.metadata.create_all(engine)
    
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    def override_get_db():
        try:
            yield session
        finally:
            session.close()
    
    app.dependency_overrides[get_db] = override_get_db
    
    yield session
    
    session.close()


@pytest.fixture
def auth_service(db_session):
    """Create authentication service."""
    return AuthService(db_session)


@pytest.fixture
def test_user_data():
    """Test user data."""
    return {
        "email": "test@example.com",
        "password": "TestPassword123!",
        "first_name": "Test",
        "last_name": "User",
        "company_name": "Test Company",
    }


# ==================== Registration Tests ====================

def test_register_user_success(auth_service, test_user_data):
    """Test successful user registration."""
    user_data = UserRegister(**test_user_data)
    user = auth_service.register_user(user_data)
    
    assert user.email == test_user_data["email"]
    assert user.first_name == test_user_data["first_name"]
    assert user.is_active is True


def test_register_user_duplicate_email(auth_service, test_user_data):
    """Test registration with duplicate email."""
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    # Try to register again with same email
    with pytest.raises(ValueError):
        auth_service.register_user(user_data)


def test_register_endpoint_success(client, test_user_data):
    """Test registration endpoint."""
    response = client.post("/api/auth/register", json=test_user_data)
    
    assert response.status_code == 201
    assert response.json()["email"] == test_user_data["email"]


def test_register_endpoint_invalid_email(client):
    """Test registration with invalid email."""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "invalid-email",
            "password": "TestPassword123!",
        },
    )
    
    assert response.status_code == 422  # Validation error


# ==================== Login Tests ====================

def test_login_user_success(auth_service, test_user_data):
    """Test successful user login."""
    # Register user first
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    # Login
    login_data = UserLogin(
        email=test_user_data["email"],
        password=test_user_data["password"],
    )
    tokens = auth_service.login_user(login_data)
    
    assert tokens.access_token
    assert tokens.refresh_token
    assert tokens.token_type == "bearer"


def test_login_user_invalid_email(auth_service):
    """Test login with invalid email."""
    login_data = UserLogin(
        email="nonexistent@example.com",
        password="TestPassword123!",
    )
    
    with pytest.raises(ValueError):
        auth_service.login_user(login_data)


def test_login_user_invalid_password(auth_service, test_user_data):
    """Test login with invalid password."""
    # Register user first
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    # Try to login with wrong password
    login_data = UserLogin(
        email=test_user_data["email"],
        password="WrongPassword123!",
    )
    
    with pytest.raises(ValueError):
        auth_service.login_user(login_data)


def test_login_endpoint_success(client, test_user_data):
    """Test login endpoint."""
    # Register first
    client.post("/api/auth/register", json=test_user_data)
    
    # Login
    response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"],
        },
    )
    
    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["refresh_token"]


# ==================== Token Tests ====================

def test_create_access_token():
    """Test access token creation."""
    data = {"sub": "user123", "email": "test@example.com"}
    token = AuthService.create_access_token(data)
    
    assert token
    assert isinstance(token, str)


def test_verify_token_success():
    """Test token verification."""
    data = {"sub": "user123", "email": "test@example.com"}
    token = AuthService.create_access_token(data)
    
    payload = AuthService.verify_token(token)
    
    assert payload
    assert payload["sub"] == "user123"
    assert payload["email"] == "test@example.com"


def test_verify_token_invalid():
    """Test verification of invalid token."""
    payload = AuthService.verify_token("invalid-token")
    
    assert payload is None


def test_refresh_token_success(auth_service, test_user_data):
    """Test token refresh."""
    # Register and login
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    login_data = UserLogin(
        email=test_user_data["email"],
        password=test_user_data["password"],
    )
    tokens = auth_service.login_user(login_data)
    
    # Refresh token
    new_tokens = auth_service.refresh_access_token(tokens.refresh_token)
    
    assert new_tokens.access_token
    assert new_tokens.refresh_token


# ==================== Password Tests ====================

def test_hash_password():
    """Test password hashing."""
    password = "TestPassword123!"
    hashed = AuthService.hash_password(password)
    
    assert hashed != password
    assert AuthService.verify_password(password, hashed)


def test_verify_password_incorrect():
    """Test password verification with incorrect password."""
    password = "TestPassword123!"
    hashed = AuthService.hash_password(password)
    
    assert not AuthService.verify_password("WrongPassword", hashed)


def test_change_password(auth_service, test_user_data):
    """Test password change."""
    # Register user
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    # Get user
    user = auth_service.get_user_by_email(test_user_data["email"])
    
    # Change password
    result = auth_service.change_password(
        user_id=user.id,
        old_password=test_user_data["password"],
        new_password="NewPassword456!",
    )
    
    assert result is True


def test_reset_password(auth_service, test_user_data):
    """Test password reset."""
    # Register user
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    # Reset password
    result = auth_service.reset_password(
        email=test_user_data["email"],
        new_password="ResetPassword789!",
    )
    
    assert result is True


# ==================== User Profile Tests ====================

def test_get_user_by_id(auth_service, test_user_data):
    """Test getting user by ID."""
    # Register user
    user_data = UserRegister(**test_user_data)
    created_user = auth_service.register_user(user_data)
    
    # Get user
    user = auth_service.get_user_by_id(created_user.id)
    
    assert user
    assert user.email == test_user_data["email"]


def test_get_user_by_email(auth_service, test_user_data):
    """Test getting user by email."""
    # Register user
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    # Get user
    user = auth_service.get_user_by_email(test_user_data["email"])
    
    assert user
    assert user.email == test_user_data["email"]


def test_update_user_profile(auth_service, test_user_data):
    """Test updating user profile."""
    # Register user
    user_data = UserRegister(**test_user_data)
    created_user = auth_service.register_user(user_data)
    
    # Update profile
    updated_user = auth_service.update_user_profile(
        user_id=created_user.id,
        first_name="Updated",
        company_name="Updated Company",
    )
    
    assert updated_user.first_name == "Updated"
    assert updated_user.company_name == "Updated Company"


# ==================== MFA Tests ====================

def test_setup_mfa(auth_service, test_user_data):
    """Test MFA setup."""
    # Register user
    user_data = UserRegister(**test_user_data)
    created_user = auth_service.register_user(user_data)
    
    # Setup MFA
    mfa_setup = auth_service.setup_mfa(created_user.id)
    
    assert mfa_setup.secret
    assert mfa_setup.qr_code
    assert len(mfa_setup.backup_codes) > 0


def test_verify_mfa(auth_service, test_user_data):
    """Test MFA verification."""
    from backend.app.schemas.auth import MFAVerify
    
    # Register user
    user_data = UserRegister(**test_user_data)
    created_user = auth_service.register_user(user_data)
    
    # Setup MFA
    auth_service.setup_mfa(created_user.id)
    
    # Verify MFA
    mfa_data = MFAVerify(code="123456")
    result = auth_service.verify_mfa(created_user.id, mfa_data)
    
    assert result is True


# ==================== OAuth Tests ====================

def test_create_oauth_token_new_user(auth_service):
    """Test creating OAuth token for new user."""
    tokens = auth_service.create_oauth_token(
        provider="google",
        provider_user_id="google123",
        email="oauth@example.com",
        name="OAuth User",
    )
    
    assert tokens.access_token
    assert tokens.refresh_token


def test_create_oauth_token_existing_user(auth_service, test_user_data):
    """Test creating OAuth token for existing user."""
    # Register user
    user_data = UserRegister(**test_user_data)
    auth_service.register_user(user_data)
    
    # Create OAuth token with same email
    tokens = auth_service.create_oauth_token(
        provider="google",
        provider_user_id="google123",
        email=test_user_data["email"],
        name="OAuth User",
    )
    
    assert tokens.access_token
    assert tokens.refresh_token


# ==================== Integration Tests ====================

def test_full_auth_flow(client, test_user_data):
    """Test full authentication flow."""
    # Register
    register_response = client.post("/api/auth/register", json=test_user_data)
    assert register_response.status_code == 201
    
    # Login
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"],
        },
    )
    assert login_response.status_code == 200
    
    access_token = login_response.json()["access_token"]
    
    # Get current user
    me_response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == test_user_data["email"]


def test_auth_endpoints_health_check(client):
    """Test authentication health check endpoint."""
    response = client.get("/api/auth/health")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# ==================== Error Handling Tests ====================

def test_missing_authorization_header(client):
    """Test missing authorization header."""
    response = client.get("/api/auth/me")
    
    assert response.status_code == 401


def test_invalid_authorization_token(client):
    """Test invalid authorization token."""
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )
    
    assert response.status_code == 401


def test_expired_token(auth_service, test_user_data):
    """Test expired token handling."""
    from datetime import timedelta
    
    # Register user
    user_data = UserRegister(**test_user_data)
    created_user = auth_service.register_user(user_data)
    
    # Create expired token
    expired_token = AuthService.create_access_token(
        data={"sub": created_user.id},
        expires_delta=timedelta(seconds=-1),
    )
    
    # Verify token should return None
    payload = AuthService.verify_token(expired_token)
    assert payload is None
