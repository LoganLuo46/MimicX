import pytest
from app import create_app
from extensions import db
from models.follow import Follow
from models.user import User
import uuid

@pytest.fixture
def app():
    app = create_app()
    app.testing = True
    return app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers(client, app):
    """Register a user and return their authentication information"""
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    password = "Password123"

    # Register
    client.post('/register', json={
        "username": username,
        "password": password
    })

    # Login
    login_resp = client.post('/login', json={
        "username": username,
        "password": password
    })
    access_token = login_resp.get_json()["access_token"]

    # Get user ID
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        return {
            "Authorization": f"Bearer {access_token}",
            "user_id": user.id
        }

@pytest.fixture
def other_user(client, app):
    """Create another test user"""
    username = f"otheruser_{uuid.uuid4().hex[:8]}"
    password = "Password123"

    client.post('/register', json={
        "username": username,
        "password": password
    })

    with app.app_context():
        user = User.query.filter_by(username=username).first()
        return user

class TestFollow:
    def test_follow_requires_login(self, client, other_user):
        """Test that following a user requires authentication"""
        response = client.post(f'/follow/{other_user.id}')
        assert response.status_code == 401
        assert "error" in response.get_json()

    def test_follow_success(self, client, auth_headers, other_user, app):
        """Test successful follow operation"""
        response = client.post(
            f'/follow/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert "message" in data
        assert "follow" in data
        
        # Verify follow relationship in database
        with app.app_context():
            follow = Follow.query.filter_by(
                follower_id=auth_headers["user_id"],
                followed_id=other_user.id
            ).first()
            assert follow is not None

    def test_follow_nonexistent_user(self, client, auth_headers):
        """Test following a non-existent user"""
        response = client.post(
            '/follow/99999',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 400
        assert "error" in response.get_json()

    def test_follow_self(self, client, auth_headers):
        """Test attempting to follow oneself"""
        response = client.post(
            f'/follow/{auth_headers["user_id"]}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 400
        assert "error" in response.get_json()

    def test_follow_already_following(self, client, auth_headers, other_user, app):
        """Test attempting to follow a user that is already being followed"""
        # First follow
        client.post(
            f'/follow/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        
        # Try to follow again
        response = client.post(
            f'/follow/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 400
        assert "error" in response.get_json()
        assert "Already following" in response.get_json()["error"]

class TestUnfollow:
    def test_unfollow_requires_login(self, client, other_user):
        """Test that unfollowing a user requires authentication"""
        response = client.post(f'/unfollow/{other_user.id}')
        assert response.status_code == 401
        assert "error" in response.get_json()

    def test_unfollow_success(self, client, auth_headers, other_user, app):
        """Test successful unfollow operation"""
        # First follow
        client.post(
            f'/follow/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        
        # Then unfollow
        response = client.post(
            f'/unfollow/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 200
        assert "message" in response.get_json()
        
        # Verify follow relationship is removed from database
        with app.app_context():
            follow = Follow.query.filter_by(
                follower_id=auth_headers["user_id"],
                followed_id=other_user.id
            ).first()
            assert follow is None

    def test_unfollow_not_following(self, client, auth_headers, other_user):
        """Test attempting to unfollow a user that is not being followed"""
        response = client.post(
            f'/unfollow/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 400
        assert "error" in response.get_json()
        assert "Not following" in response.get_json()["error"]

class TestFollowingCheck:
    def test_check_following_requires_login(self, client, other_user):
        """Test that checking follow status requires authentication"""
        response = client.get(f'/following/{other_user.id}')
        assert response.status_code == 401
        assert "error" in response.get_json()

    def test_check_following_status(self, client, auth_headers, other_user):
        """Test checking follow status"""
        # Initial status: not following
        response = client.get(
            f'/following/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 200
        assert response.get_json()["is_following"] == False

        # After following
        client.post(
            f'/follow/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        
        response = client.get(
            f'/following/{other_user.id}',
            headers={"Authorization": auth_headers["Authorization"]}
        )
        assert response.status_code == 200
        assert response.get_json()["is_following"] == True
