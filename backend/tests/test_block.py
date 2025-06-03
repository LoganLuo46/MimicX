import pytest
from app import create_app
from extensions import db
from models.user import User
from models.post import Post
from models.block import Block
import uuid
from datetime import datetime

@pytest.fixture
def app():
    app = create_app()
    app.testing = True
    return app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    """Create a test user and get auth headers"""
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
    token = login_resp.get_json()["access_token"]
    
    return {
        "Authorization": f"Bearer {token}"
    }

@pytest.fixture
def setup_users(app, client):
    """Setup test users and return their credentials"""
    users = {}
    for i in range(1, 4):  # Create 3 users
        username = f"user{i}_{uuid.uuid4().hex[:8]}"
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
        token = login_resp.get_json()["access_token"]
        
        # Store user info
        users[f"user{i}"] = {
            "username": username,
            "auth_headers": {"Authorization": f"Bearer {token}"}
        }
        
    return users

class TestBlock:
    def test_block_requires_login(self, client):
        """Test that blocking a user requires authentication"""
        response = client.post('/block/1')
        assert response.status_code == 401
        assert "error" in response.get_json()
    
    def test_block_success(self, client, setup_users):
        """Test successful blocking of a user"""
        # Get user IDs
        with client.application.app_context():
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            user2 = User.query.filter_by(username=setup_users["user2"]["username"]).first()
            
            # User1 blocks User2
            response = client.post(
                f'/block/{user2.id}',
                headers=setup_users["user1"]["auth_headers"]
            )
            
            assert response.status_code == 201
            data = response.get_json()
            assert "message" in data
            assert "block" in data
            assert data["block"]["blocker_id"] == user1.id
            assert data["block"]["blocked_id"] == user2.id
            
            # Verify block relationship in database
            block = Block.query.filter_by(
                blocker_id=user1.id,
                blocked_id=user2.id
            ).first()
            assert block is not None
    
    def test_block_nonexistent_user(self, client, auth_headers):
        """Test blocking a non-existent user"""
        response = client.post('/block/99999', headers=auth_headers)
        assert response.status_code == 400
        assert "error" in response.get_json()
    
    def test_block_self(self, client, setup_users):
        """Test that a user cannot block themselves"""
        with client.application.app_context():
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            
            response = client.post(
                f'/block/{user1.id}',
                headers=setup_users["user1"]["auth_headers"]
            )
            
            assert response.status_code == 400
            assert "error" in response.get_json()
            assert "Cannot block yourself" in response.get_json()["error"]
    
    def test_block_already_blocked(self, client, setup_users):
        """Test that a user cannot block someone they've already blocked"""
        with client.application.app_context():
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            user2 = User.query.filter_by(username=setup_users["user2"]["username"]).first()
            
            # First block
            client.post(f'/block/{user2.id}', headers=setup_users["user1"]["auth_headers"])
            
            # Try to block again
            response = client.post(
                f'/block/{user2.id}',
                headers=setup_users["user1"]["auth_headers"]
            )
            
            assert response.status_code == 400
            assert "error" in response.get_json()
            assert "Already blocked" in response.get_json()["error"]

class TestBlockContent:
    def test_blocked_user_content_hidden(self, client, setup_users):
        """Test that blocked user's content is hidden"""
        with client.application.app_context():
            # Get users
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            user2 = User.query.filter_by(username=setup_users["user2"]["username"]).first()
            
            # User1 follows User2
            client.post(f'/follow/{user2.id}', headers=setup_users["user1"]["auth_headers"])
            
            # User2 creates some posts
            for i in range(3):
                post = Post(
                    user_id=user2.id,
                    content=f"Test post {i}",
                    created_at=datetime.utcnow()
                )
                db.session.add(post)
            db.session.commit()
            
            # Verify posts are visible before blocking
            response = client.get('/feed', headers=setup_users["user1"]["auth_headers"])
            assert response.status_code == 200
            data = response.get_json()
            # assert any(post["user_id"] == user2.id for post in data["posts"])
            assert any(post["author_id"] == user2.id for post in data["posts"])

            
            # User1 blocks User2
            client.post(f'/block/{user2.id}', headers=setup_users["user1"]["auth_headers"])
            
            # Check User1's feed
            response = client.get('/feed', headers=setup_users["user1"]["auth_headers"])
            assert response.status_code == 200
            data = response.get_json()
            
            # Verify User2's posts are not in the feed
            for post in data["posts"]:
                assert post["author_id"] != user2.id
    
    def test_blocking_user_content_hidden(self, client, setup_users):
        """Test that content is hidden from blocked user"""
        with client.application.app_context():
            # Get users
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            user2 = User.query.filter_by(username=setup_users["user2"]["username"]).first()
            
            # User2 follows User1
            client.post(f'/follow/{user1.id}', headers=setup_users["user2"]["auth_headers"])
            
            # User1 creates some posts
            for i in range(3):
                post = Post(
                    user_id=user1.id,
                    content=f"Test post {i}",
                    created_at=datetime.utcnow()
                )
                db.session.add(post)
            db.session.commit()
            
            # Verify posts are visible before blocking
            response = client.get('/feed', headers=setup_users["user2"]["auth_headers"])
            assert response.status_code == 200
            data = response.get_json()
            assert any(post["author_id"] == user1.id for post in data["posts"])
            
            # User1 blocks User2
            client.post(f'/block/{user2.id}', headers=setup_users["user1"]["auth_headers"])
            
            # Check User2's feed
            response = client.get('/feed', headers=setup_users["user2"]["auth_headers"])
            assert response.status_code == 200
            data = response.get_json()
            
            # Verify User1's posts are not in the feed
            for post in data["posts"]:
                assert post["author_id"] != user1.id

class TestUnblock:
    def test_unblock_requires_login(self, client):
        """Test that unblocking a user requires authentication"""
        response = client.post('/unblock/1')
        assert response.status_code == 401
        assert "error" in response.get_json()
    
    def test_unblock_success(self, client, setup_users):
        """Test successful unblocking of a user"""
        with client.application.app_context():
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            user2 = User.query.filter_by(username=setup_users["user2"]["username"]).first()
            
            # User1 blocks User2
            client.post(
                f'/block/{user2.id}',
                headers=setup_users["user1"]["auth_headers"]
            )
            
            # User1 unblocks User2
            response = client.post(
                f'/unblock/{user2.id}',
                headers=setup_users["user1"]["auth_headers"]
            )
            
            assert response.status_code == 200
            data = response.get_json()
            assert "message" in data
            assert "User unblocked successfully" in data["message"]
            
            # Verify block relationship is removed from database
            block = Block.query.filter_by(
                blocker_id=user1.id,
                blocked_id=user2.id
            ).first()
            assert block is None
    
    def test_unblock_nonexistent_block(self, client, setup_users):
        """Test unblocking when no block relationship exists"""
        with client.application.app_context():
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            user2 = User.query.filter_by(username=setup_users["user2"]["username"]).first()
            
            response = client.post(
                f'/unblock/{user2.id}',
                headers=setup_users["user1"]["auth_headers"]
            )
            
            assert response.status_code == 404
            assert "error" in response.get_json()
            assert "Block relationship not found" in response.get_json()["error"]
    
    def test_unblock_self(self, client, setup_users):
        """Test that a user cannot unblock themselves"""
        with client.application.app_context():
            user1 = User.query.filter_by(username=setup_users["user1"]["username"]).first()
            
            response = client.post(
                f'/unblock/{user1.id}',
                headers=setup_users["user1"]["auth_headers"]
            )
            
            assert response.status_code == 400
            assert "error" in response.get_json()
            assert "Cannot unblock yourself" in response.get_json()["error"]
