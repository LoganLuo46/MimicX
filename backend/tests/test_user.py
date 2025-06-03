import pytest
from unittest.mock import MagicMock
from models.user import User
from services.user_service import update_user_profile
from flask_jwt_extended import create_access_token

@pytest.fixture
def mock_user():
    return User(
        id=1,
        username="testuser",
        password_hash="fakehash",
        bio="Original bio",
        profile_picture_url="http://example.com/original.jpg"
    )

@pytest.fixture
def mock_db_session(monkeypatch):
    mock_session = MagicMock()
    monkeypatch.setattr("extensions.db.session", mock_session)
    return mock_session

def test_update_user_profile_success(monkeypatch, mock_user, mock_db_session):
    mock_query = MagicMock()
    mock_query.get.return_value = mock_user
    mock_query.filter.return_value.first.return_value = None
    monkeypatch.setattr(User, "query", mock_query)

    updated_data = {
        "username": "newusername",
        "bio": "New bio",
        "profile_picture_url": "http://example.com/new.jpg"
    }
    
    user = update_user_profile(1, updated_data)
    assert user.username == "newusername"
    assert user.bio == "New bio"
    assert user.profile_picture_url == "http://example.com/new.jpg"
    mock_db_session.commit.assert_called_once()

def test_update_user_profile_username_taken(monkeypatch, mock_user):
    mock_query = MagicMock()
    mock_query.get.return_value = mock_user
    mock_query.filter.return_value.first.return_value = User(id=2, username="taken")
    monkeypatch.setattr(User, "query", mock_query)

    with pytest.raises(ValueError, match="Username already taken"):
        update_user_profile(1, {"username": "taken"})

def test_update_user_profile_invalid_bio(monkeypatch, mock_user):
    mock_query = MagicMock()
    mock_query.get.return_value = mock_user
    monkeypatch.setattr(User, "query", mock_query)

    with pytest.raises(ValueError, match="Bio must be less than 255 characters"):
        update_user_profile(1, {"bio": "x" * 256})

def test_update_profile_route_success(client):
    with client.application.app_context():
        token = create_access_token(identity="1")
        headers = {"Authorization": f"Bearer {token}"}
        
        # Mock the service response
        def mock_update_profile(user_id, data):
            return User(
                id=1,
                username=data.get("username", "testuser"),
                bio=data.get("bio", "Test bio"),
                profile_picture_url=data.get("profile_picture_url", "http://example.com/pic.jpg")
            )
        
        monkeypatch = pytest.MonkeyPatch()
        monkeypatch.setattr("routes.user_routes.update_user_profile", mock_update_profile)
        
        update_data = {
            "username": "newname",
            "bio": "New bio",
            "profile_picture_url": "http://example.com/new.jpg"
        }
        
        response = client.put("/profile", json=update_data, headers=headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data["message"] == "Profile updated successfully"
        assert data["user"]["username"] == "newname"
        assert data["user"]["bio"] == "New bio"
        assert data["user"]["profile_picture_url"] == "http://example.com/new.jpg"

def test_update_profile_route_no_data(client):
    with client.application.app_context():
        token = create_access_token(identity="1")
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.put("/profile", json={}, headers=headers)
        assert response.status_code == 400
        assert "error" in response.get_json()

def test_update_profile_route_invalid_fields(client):
    with client.application.app_context():
        token = create_access_token(identity="1")
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.put("/profile", json={"invalid_field": "value"}, headers=headers)
        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data
        assert "valid_fields" in data
