import pytest
from unittest.mock import MagicMock
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from utils.jwt_helper import generate_token, get_current_user, verify_token
from app import create_app
from models.user import User
from extensions import db
from utils.validators import validate_password
from services.auth_service import register_user, login_user
from jwt.exceptions import InvalidTokenError
from utils.auth_middleware import login_required
from datetime import timedelta

# JWT Helper Tests
@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = "test-secret-key"
    JWTManager(app)
    return app

@pytest.fixture
def client(app):
    return app.test_client()

def test_generate_token(app):
    """
    Test that `generate_token` creates a valid JWT token.
    """
    with app.app_context():
        user_id = "123"
        token = generate_token(identity=user_id)
        assert token is not None
        assert isinstance(token, str)

def test_get_current_user():
    from flask import Flask, jsonify
    from flask_jwt_extended import JWTManager, create_access_token
    from utils.jwt_helper import get_current_user

    app = Flask(__name__)
    app.config.update({
        "JWT_SECRET_KEY": "test-secret-key",
        "PROPAGATE_EXCEPTIONS": True,
        "DEBUG": True,
    })
    jwt = JWTManager(app)

    @app.route("/protected", methods=["GET"])
    @jwt_required() 
    def protected():
        current_user = get_current_user()
        return jsonify({"user_id": current_user}), 200

    client = app.test_client()

    with app.app_context():
        user_id = "123"
        token = create_access_token(identity=user_id)

    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/protected", headers=headers)

    assert response.status_code == 200
    assert response.get_json() == {"user_id": user_id}


# Validator tests
def test_validate_password_valid():
    validate_password("Password123")  # Should not raise any exception

def test_validate_password_too_short():
    with pytest.raises(ValueError, match="Password must be at least 8 characters long."):
        validate_password("Pass1")

def test_validate_password_no_letter():
    with pytest.raises(ValueError, match="Password must contain at least one letter."):
        validate_password("12345678")

def test_validate_password_no_number():
    with pytest.raises(ValueError, match="Password must contain at least one number."):
        validate_password("Password")

# Service tests
@pytest.fixture
def mock_db_session(monkeypatch):
    original_session = db.session
    mock_session = MagicMock()
    monkeypatch.setattr(db, "session", mock_session)
    yield mock_session
    monkeypatch.setattr(db, "session", original_session)

@pytest.fixture
def mock_user_query(monkeypatch):
    mock_query = MagicMock()
    monkeypatch.setattr(User, "query", mock_query)
    yield mock_query

def test_register_user_success(mock_db_session, mock_user_query):
    mock_user_query.filter_by.return_value.first.return_value = None  # No existing user
    new_user = register_user("newuser", "Password123")
    assert new_user.username == "newuser"
    db.session.add.assert_called_once()
    db.session.commit.assert_called_once()

def test_register_user_existing_username(mock_user_query):
    mock_user_query.filter_by.return_value.first.return_value = User(username="existinguser")
    with pytest.raises(ValueError, match="Username already exists"):
        register_user("existinguser", "Password123")

# Service tests for login_user
def test_login_user_success(mock_user_query):
    from werkzeug.security import generate_password_hash, check_password_hash

    # Generate a valid password hash
    valid_password_hash = generate_password_hash("password123", method="pbkdf2:sha256")

    mock_user = User(username="testuser", password_hash=valid_password_hash)
    mock_user_query.filter_by.return_value.first.return_value = mock_user
    
    with pytest.MonkeyPatch.context() as monkeypatch:
        check_password_hash_mock = MagicMock(return_value=True)
        monkeypatch.setattr("services.auth_service.check_password_hash", check_password_hash_mock)

        token = login_user("testuser", "password123")
        assert token is not None
        check_password_hash_mock.assert_called_once_with(mock_user.password_hash, "password123")

def test_login_user_invalid_username(mock_user_query):
    mock_user_query.filter_by.return_value.first.return_value = None

    with pytest.raises(ValueError, match="Invalid username or password"):
        login_user("invaliduser", "password123")

def test_login_user_invalid_password(mock_user_query):
    mock_user = User(username="testuser", password_hash="$pbkdf2-sha256$29000$...")
    mock_user_query.filter_by.return_value.first.return_value = mock_user

    # Mock password hash check
    from werkzeug.security import check_password_hash
    check_password_hash_mock = MagicMock(return_value=False)
    with pytest.MonkeyPatch.context() as monkeypatch:
        monkeypatch.setattr("services.auth_service.check_password_hash", check_password_hash_mock)

        with pytest.raises(ValueError, match="Invalid username or password"):
            login_user("testuser", "wrongpassword")

# Route tests
@pytest.fixture
def client():
    app = create_app()
    app.testing = True
    with app.test_client() as client:
        with app.app_context():
            yield client

def test_register_success(client, monkeypatch):
    def mock_register_user(username, password):
        class MockUser:
            def __init__(self):
                self.id = 1
                self.username = username
        return MockUser()
    monkeypatch.setattr("routes.auth_routes.register_user", mock_register_user)

    response = client.post('/register', json={"username": "newuser", "password": "Password123"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "username": "newuser"}

def test_register_missing_fields(client):
    response = client.post('/register', json={"username": "newuser"})
    assert response.status_code == 400
    assert response.get_json() == {"error": "Username and password are required."}

def test_register_user_existing_username(client, mock_user_query):
    class FakeUser:
        username = "existinguser"
    
    mock_user_query.filter_by.return_value.first.return_value = FakeUser()
    with client.application.app_context():
        with pytest.raises(ValueError, match="Username already exists"):
            register_user("existinguser", "Password123")

# Route tests for /login
def test_login_success(client, monkeypatch):
    def mock_login_user(username, password):
        return "mocked.jwt.token"
    monkeypatch.setattr("routes.auth_routes.login_user", mock_login_user)

    response = client.post('/login', json={"username": "testuser", "password": "password123"})
    assert response.status_code == 200
    assert response.get_json() == {"access_token": "mocked.jwt.token"}

def test_login_missing_fields(client):
    response = client.post('/login', json={"username": "testuser"})
    assert response.status_code == 400
    assert response.get_json() == {"error": "Username and password are required."}

def test_login_invalid_credentials(client, monkeypatch):
    def mock_login_user(username, password):
        raise ValueError("Invalid username or password")
    monkeypatch.setattr("routes.auth_routes.login_user", mock_login_user)

    response = client.post('/login', json={"username": "testuser", "password": "wrongpassword"})
    assert response.status_code == 401
    assert response.get_json() == {"error": "Invalid username or password"}

# New test cases for token verification
def test_verify_token_valid(app):
    """
    Test that verify_token successfully validates a valid token
    """
    with app.app_context():
        user_id = "123"
        token = create_access_token(identity=user_id)
        result = verify_token(token)
        assert result == user_id

def test_verify_token_invalid():
    """
    Test that verify_token raises exception for invalid token
    """
    with pytest.raises(Exception, match="Invalid token"):
        verify_token("invalid.token.string")

# Test cases for auth middleware
def test_login_required_decorator():
    """
    Test that the login_required decorator properly protects routes
    """
    app = Flask(__name__)
    app.config.update({
        "JWT_SECRET_KEY": "test-secret-key",
        "JWT_ACCESS_TOKEN_EXPIRES": timedelta(hours=1),
        "JWT_TOKEN_LOCATION": ["headers"],
        "JWT_HEADER_NAME": "Authorization",
        "JWT_HEADER_TYPE": "Bearer",
        "PROPAGATE_EXCEPTIONS": True
    })
    
    jwt = JWTManager(app)

    @app.route("/test-protected")
    @login_required
    def protected_route(user_id):
        return jsonify({"message": "success", "user_id": user_id}), 200

    client = app.test_client()

    # Test without token
    response = client.get("/test-protected")
    assert response.status_code == 401
    assert "msg" in response.get_json()  # Flask-JWT-Extended uses 'msg' key

    # Test with invalid token format
    response = client.get("/test-protected", headers={"Authorization": "invalid-format"})
    assert response.status_code == 401
    assert "msg" in response.get_json()

    # Test with invalid token
    response = client.get("/test-protected", headers={"Authorization": "Bearer invalid.token"})
    assert response.status_code == 422  # Flask-JWT-Extended uses 422 for invalid tokens
    assert "msg" in response.get_json()

    # Test with valid token
    with app.app_context():
        valid_token = create_access_token(identity="123")
        headers = {"Authorization": f"Bearer {valid_token}"}
        response = client.get("/test-protected", headers=headers)
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["message"] == "success"
        assert json_data["user_id"] == "123"

def test_error_handlers():
    """
    Test that error handlers return appropriate responses
    """
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = "test-secret-key"
    jwt = JWTManager(app)

    from utils.error_handlers import register_error_handlers
    register_error_handlers(app, jwt)

    @app.route("/test-401")
    def unauthorized_route():
        return jsonify({"error": "Custom error"}), 401

    @app.route("/test-protected")
    @jwt_required()
    def protected_route():
        return jsonify({"message": "success"})

    client = app.test_client()

    # Test 401 error handler
    response = client.get("/test-401")
    assert response.status_code == 401
    assert response.get_json() == {"error": "Custom error"}

    # Test with expired/invalid token
    headers = {"Authorization": "Bearer invalid.token"}
    response = client.get("/test-protected", headers=headers)
    assert response.status_code == 401
    assert "error" in response.get_json()

def test_logout_without_token(client):
    """
    Test logout endpoint without authentication token
    """
    response = client.post('/logout')
    assert response.status_code == 401
    assert "error" in response.get_json()

def test_logout_with_invalid_token(client):
    """
    Test logout endpoint with invalid token
    """
    headers = {"Authorization": "Bearer invalid.token"}
    response = client.post('/logout', headers=headers)
    assert response.status_code == 401
    assert "error" in response.get_json()

def test_logout_success(client):
    """
    Test successful logout
    """
    # Create token using the client's application context
    token = None
    with client.application.app_context():
        token = create_access_token(identity="123")
    
    # Use token in request
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post('/logout', headers=headers)
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["message"] == "Successfully logged out"
    assert "details" in json_data