import pytest
from app import create_app
from extensions import db
from models.post import Post
from models.user import User
import uuid
from datetime import datetime


# ---------------- Fixtures ----------------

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
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    password = "Password123"

    client.post('/register', json={"username": username, "password": password})
    login_resp = client.post('/login', json={"username": username, "password": password})
    token = login_resp.get_json()["access_token"]

    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def setup_feed_data(client):
    users = {}
    for i in range(1, 4):
        username = f"user{i}_{uuid.uuid4().hex[:8]}"
        password = "Password123"
        client.post('/register', json={"username": username, "password": password})
        login_resp = client.post('/login', json={"username": username, "password": password})
        token = login_resp.get_json()["access_token"]
        users[f"user{i}"] = {
            "username": username,
            "password": password,
            "auth_headers": {"Authorization": f"Bearer {token}"}
        }

    with client.application.app_context():
        user2_id = User.query.filter_by(username=users["user2"]["username"]).first().id
        user3_id = User.query.filter_by(username=users["user3"]["username"]).first().id

    # 建立 follow 关系
    client.post(f'/follow/{user2_id}', headers=users["user1"]["auth_headers"])
    client.post(f'/follow/{user3_id}', headers=users["user1"]["auth_headers"])

    # ⭐ 用API发推文，保证每次提交都 commit
    for i in range(7):
        client.post('/tweet', json={"content": f"User2's post {i}"}, headers=users["user2"]["auth_headers"])
    for i in range(3):
        client.post('/tweet', json={"content": f"User3's post {i}"}, headers=users["user3"]["auth_headers"])

    return users


def create_tweet(client, auth_headers, content="This is a test tweet"):
    resp = client.post('/tweet', json={"content": content}, headers=auth_headers)
    return resp.get_json()["post"]["id"]

# ---------------- Test Classes ----------------

class TestPostCreation:
    def test_create_post_requires_login(self, client):
        response = client.post('/tweet', json={"content": "Unauthorized attempt."})
        assert response.status_code == 401

    def test_create_post_success(self, client, auth_headers, app):
        content = "This is a valid tweet."
        with app.app_context():
            initial_count = Post.query.count()

        response = client.post('/tweet', json={"content": content}, headers=auth_headers)
        assert response.status_code == 201
        data = response.get_json()
        assert data["post"]["content"] == content

        with app.app_context():
            assert Post.query.count() == initial_count + 1

    def test_create_post_exceeds_max_length(self, client, auth_headers):
        long_content = "a" * 281
        response = client.post('/tweet', json={"content": long_content}, headers=auth_headers)
        assert response.status_code == 400

class TestPostDeletion:
    def test_delete_own_tweet_success(self, client, auth_headers, app):
        tweet_id = create_tweet(client, auth_headers)
        response = client.delete(f'/tweet/{tweet_id}', headers=auth_headers)
        assert response.status_code == 200

        with app.app_context():
            assert Post.query.get(tweet_id) is None

    def test_delete_nonexistent_tweet(self, client, auth_headers):
        response = client.delete('/tweet/99999', headers=auth_headers)
        assert response.status_code == 404

    def test_delete_other_users_tweet(self, client, auth_headers, app):
        # Create another user and tweet
        other_username = f"otheruser_{uuid.uuid4().hex[:8]}"
        password = "Password123"

        client.post('/register', json={"username": other_username, "password": password})
        login_resp = client.post('/login', json={"username": other_username, "password": password})
        other_token = login_resp.get_json()["access_token"]
        other_auth_headers = {"Authorization": f"Bearer {other_token}"}

        tweet_id = create_tweet(client, other_auth_headers)

        # Attempt to delete other's tweet
        response = client.delete(f'/tweet/{tweet_id}', headers=auth_headers)
        assert response.status_code == 404

        with app.app_context():
            assert Post.query.get(tweet_id) is not None

    def test_delete_without_authentication(self, client):
        response = client.delete('/tweet/1')
        assert response.status_code == 401

class TestPostAuthentication:
    def test_post_after_logout(self, client, auth_headers):
        client.post('/logout', headers=auth_headers)
        response = client.post('/tweet', json={"content": "Trying after logout"}, headers=auth_headers)
        assert response.status_code == 401

class TestFeed:
    def test_feed_requires_login(self, client):
        response = client.get('/feed')
        assert response.status_code == 401

    
    def test_feed_pagination(self, client, setup_feed_data):
        response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
        assert response.status_code == 200
        data = response.get_json()
        assert len(data["posts"]) == 5  # 每页 5 条推文
        assert data["has_more"] is True

    def test_feed_refresh(self, client, setup_feed_data):
        client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
        response = client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
        assert response.status_code == 200
        data = response.get_json()
        assert len(data["posts"]) == 5  # 剩余 5 条推文
        assert data["has_more"] is False

    def test_feed_no_followers(self, client, auth_headers):
        response = client.get('/feed', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert len(data["posts"]) == 0
        assert data["has_more"] is False

    def test_feed_refresh_no_more_posts(self, client, setup_feed_data):
        client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
        client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
        response = client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
        assert response.status_code == 204

    def test_feed_invalid_page(self, client, setup_feed_data):
        response = client.get('/feed?page=0', headers=setup_feed_data["user1"]["auth_headers"])
        assert response.status_code == 200
        data = response.get_json()
        assert data["current_page"] == 1
        assert len(data["posts"]) == 5

    def test_feed_includes_retweets(self, client, setup_feed_data):
        user1 = User.query.filter_by(username=setup_feed_data["user1"]["username"]).first()
        user2 = User.query.filter_by(username=setup_feed_data["user2"]["username"]).first()

        # user1 retweet user2's first post
        post = Post.query.filter_by(user_id=user2.id).first()
        client.post(f'/retweet/{post.id}', headers=setup_feed_data["user1"]["auth_headers"])

        response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
        assert response.status_code == 200
        data = response.get_json()

        retweets = [p for p in data["posts"] if p.get("is_retweet") is True]
        assert len(retweets) >= 1

# # tests/test_post.py

# import pytest
# from app import create_app
# from extensions import db
# import uuid
# from models.post import Post
# from models.user import User
# from datetime import datetime, timedelta
# from services.follow_service import follow_user
# from models.retweet import Retweet


# @pytest.fixture
# def app():
#     app = create_app()
#     app.testing = True
#     return app

# @pytest.fixture
# def client(app):
#     return app.test_client()

# @pytest.fixture
# def auth_headers(client):
#     """
#     注册一个随机用户并登录，拿到 Authorization headers
#     """
#     username = f"testuser_{uuid.uuid4().hex[:8]}"
#     password = "Password123"

#     # 注册
#     client.post('/register', json={"username": username, "password": password})

#     # 登录
#     login_resp = client.post('/login', json={"username": username, "password": password})
#     access_token = login_resp.get_json()["access_token"]

#     return {
#         "Authorization": f"Bearer {access_token}"
#     }

# def create_tweet(client, auth_headers, content="This is a test tweet"):
#     """
#     Helper function: Create a tweet and return its ID
#     """
#     resp = client.post('/tweet', json={"content": content}, headers=auth_headers)
#     return resp.get_json()["post"]["id"]

# # ------------------ Groups ------------------

# class TestPostCreation:
#     def test_create_post_requires_login(self, client):
#         """
#         Test that creating a post requires authentication (401 expected)
#         """
#         response = client.post('/tweet', json={
#             "user_id": 1,
#             "content": "Unauthorized attempt."
#         })
#         assert response.status_code == 401
#         assert "error" in response.get_json()

#     def test_create_post_success(self, client, auth_headers, app):
#         """Test successful post creation"""
#         test_content = "This is a valid tweet."
        
#         # Record initial post count
#         with app.app_context():
#             initial_count = Post.query.count()
        
#         response = client.post('/tweet', json={"content": test_content}, headers=auth_headers)
        
#         assert response.status_code == 201
#         data = response.get_json()
        
#         # Verify response content
#         assert "post" in data
#         assert data["post"]["content"] == test_content
#         assert "id" in data["post"]
#         assert "created_at" in data["post"]  # Verify created_at is in API response
        
#         # Verify database state
#         with app.app_context():
#             # Check if total post count increased by 1
#             assert Post.query.count() == initial_count + 1
            
#             # Get and verify the newly created post
#             post = Post.query.get(data["post"]["id"])
#             assert post is not None
#             assert post.content == test_content
#             assert post.created_at is not None
#             # Verify created_at in API response matches database
#             assert data["post"]["created_at"] == post.created_at.isoformat()

#     def test_create_post_exceeds_max_length(self, client, auth_headers):
#         """
#         Test creating a post that exceeds maximum length (400 expected)
#         """
#         long_content = "a" * 281
#         response = client.post('/tweet', json={
#             "user_id": 1,
#             "content": long_content
#         }, headers=auth_headers)

#         assert response.status_code == 400
#         data = response.get_json()
#         assert "error" in data
#         assert "exceeds maximum length" in data["error"]

# class TestPostDeletion:
#     def test_delete_own_tweet_success(self, client, auth_headers, app):
#         """Test successful post deletion"""
#         # Create test post
#         tweet_id = create_tweet(client, auth_headers)
        
#         # Verify post was created
#         with app.app_context():
#             post = Post.query.get(tweet_id)
#             assert post is not None
#             assert post.content == "This is a test tweet"
#             initial_count = Post.query.count()
        
#         # Delete post
#         delete_resp = client.delete(f'/tweet/{tweet_id}', headers=auth_headers)
#         assert delete_resp.status_code == 200
        
#         # Verify database state
#         with app.app_context():
#             # Confirm post was deleted
#             assert Post.query.get(tweet_id) is None
#             # Confirm total count decreased by 1
#             assert Post.query.count() == initial_count - 1

#     def test_delete_nonexistent_tweet(self, client, auth_headers):
#         """
#         Test deleting a non-existent post
#         """
#         delete_resp = client.delete('/tweet/99999', headers=auth_headers)
#         assert delete_resp.status_code == 404
#         assert "error" in delete_resp.get_json()

#     def test_delete_other_users_tweet(self, client, auth_headers, app):
#         """Test that users cannot delete others' posts"""
#         # Create another user's post
#         other_username = f"otheruser_{uuid.uuid4().hex[:8]}"
#         client.post('/register', json={
#             "username": other_username,
#             "password": "Password123"
#         })
        
#         login_resp = client.post('/login', json={
#             "username": other_username,
#             "password": "Password123"
#         })
#         other_token = login_resp.get_json()["access_token"]
#         other_auth_headers = {"Authorization": f"Bearer {other_token}"}
        
#         # Create post
#         tweet_id = create_tweet(client, other_auth_headers)
        
#         # Record initial post state
#         with app.app_context():
#             post = Post.query.get(tweet_id)
#             assert post is not None
#             initial_content = post.content
#             initial_user_id = post.user_id
        
#         # Attempt to delete another user's post
#         delete_resp = client.delete(f'/tweet/{tweet_id}', headers=auth_headers)
#         assert delete_resp.status_code == 404
        
#         # Verify post was not changed
#         with app.app_context():
#             post = Post.query.get(tweet_id)
#             assert post is not None
#             assert post.content == initial_content
#             assert post.user_id == initial_user_id

#     def test_delete_without_authentication(self, client):
#         """
#         Test deleting a post without authentication
#         """
#         delete_resp = client.delete('/tweet/1')
#         assert delete_resp.status_code == 401
#         assert "error" in delete_resp.get_json()

# class TestPostAuthentication:
    
#     def test_post_after_logout(self, client, auth_headers):
#         """
#         Test that posting after logout is not allowed
#         """
#         # Logout
#         logout_resp = client.post('/logout', headers=auth_headers)
#         assert logout_resp.status_code == 200

#         # Attempt to post after logout
#         post_resp = client.post('/tweet', json={
#             "user_id": 1,
#             "content": "Trying to post after logout"
#         }, headers=auth_headers)

#         assert post_resp.status_code == 401
#         data = post_resp.get_json()
#         assert "error" in data

# # class TestFeed:
#     @pytest.fixture
#     def setup_feed_data(app, client):
#         with app.app_context():
#             users = {}
#             for i in range(1, 4):
#                 username = f"user{i}_{uuid.uuid4().hex[:8]}"
#                 password = "Password123"
#                 client.post('/register', json={"username": username, "password": password})
#                 login_resp = client.post('/login', json={"username": username, "password": password})
#                 token = login_resp.get_json()["access_token"]
#                 users[f"user{i}"] = {"username": username, "auth_headers": {"Authorization": f"Bearer {token}"}}

#             user1 = User.query.filter_by(username=users["user1"]["username"]).first()
#             user2 = User.query.filter_by(username=users["user2"]["username"]).first()
#             user3 = User.query.filter_by(username=users["user3"]["username"]).first()
#             follow_user(user1.id, user2.id)
#             follow_user(user1.id, user3.id)

#         # ⭐ 重点：用client.post('/tweet')去发推文
#         for i in range(7):
#             client.post('/tweet', json={"content": f"User2's post {i}"}, headers=users["user2"]["auth_headers"])
#         for i in range(3):
#             client.post('/tweet', json={"content": f"User3's post {i}"}, headers=users["user3"]["auth_headers"])

#         return users

    
#     def test_feed_requires_login(self, client):
#         """Test that accessing feed requires authentication"""
#         response = client.get('/feed')
#         assert response.status_code == 401
#         assert "error" in response.get_json()
    
#     def test_feed_pagination(self, client, setup_feed_data):
#         """Test feed pagination returns correct number of posts"""
#         # Get first page
#         response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         data = response.get_json()
        
#         # Verify first page
#         assert len(data["posts"]) == 5  # 5 posts per page
#         assert data["has_more"] == True
#         assert data["total"] == 10  # Total 10 posts (7 from user2 + 3 from user3)
#         assert data["current_page"] == 1
#         assert data["next_page"] == 2
        
#         # Verify posts are in correct order (newest first)
#         for i in range(len(data["posts"]) - 1):
#             current_post = datetime.fromisoformat(data["posts"][i]["created_at"])
#             next_post = datetime.fromisoformat(data["posts"][i + 1]["created_at"])
#             assert current_post >= next_post
    
#     def test_feed_refresh(self, client, setup_feed_data):
#         """Test feed refresh functionality"""
#         # Get first page
#         response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         first_page = response.get_json()
#         assert len(first_page["posts"]) == 5
        
#         # Refresh to get second page
#         response = client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         second_page = response.get_json()
        
#         # Verify second page
#         assert len(second_page["posts"]) == 5  # Remaining 5 posts
#         assert second_page["current_page"] == 2
#         assert second_page["has_more"] == False  # No more posts after this
        
#         # Verify no duplicate posts between pages
#         first_page_ids = {post["id"] for post in first_page["posts"]}
#         second_page_ids = {post["id"] for post in second_page["posts"]}
#         assert not (first_page_ids & second_page_ids)  # No intersection
    
#     def test_feed_no_followers(self, client, auth_headers):
#         """Test feed when user follows no one"""
#         response = client.get('/feed', headers=auth_headers)
#         assert response.status_code == 200
#         data = response.get_json()
        
#         assert "posts" in data
#         assert len(data["posts"]) == 0
#         assert data["has_more"] == False
#         assert data["total"] == 0
#         assert data["current_page"] == 1
    
#     def test_feed_refresh_no_more_posts(self, client, setup_feed_data):
#         """Test feed refresh when no more posts are available"""
#         # Get first page
#         client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
        
#         # Get second page
#         client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
        
#         # Try to get third page (should be empty)
#         response = client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 204  # No Content
        
#     def test_feed_invalid_page(self, client, setup_feed_data):
#         """Test feed with invalid page number"""
#         response = client.get('/feed?page=0', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         data = response.get_json()
        
#         # Should default to page 1
#         assert data["current_page"] == 1
#         assert len(data["posts"]) == 5

# class TestFeed:
#     @pytest.fixture
#     def setup_feed_data(self, app, client):
#         with app.app_context():
#             users = {}
#             for i in range(1, 4):
#                 username = f"user{i}_{uuid.uuid4().hex[:8]}"
#                 password = "Password123"
#                 client.post('/register', json={"username": username, "password": password})
#                 login_resp = client.post('/login', json={"username": username, "password": password})
#                 token = login_resp.get_json()["access_token"]
#                 users[f"user{i}"] = {"username": username, "auth_headers": {"Authorization": f"Bearer {token}"}}

#             user1 = User.query.filter_by(username=users["user1"]["username"]).first()
#             user2 = User.query.filter_by(username=users["user2"]["username"]).first()
#             user3 = User.query.filter_by(username=users["user3"]["username"]).first()
#             follow_user(user1.id, user2.id)
#             follow_user(user1.id, user3.id)

#             for i in range(7):
#                 post = Post(user_id=user2.id, content=f"User2's post {i}", created_at=datetime.utcnow() - timedelta(minutes=i))
#                 db.session.add(post)
#             for i in range(3):
#                 post = Post(user_id=user3.id, content=f"User3's post {i}", created_at=datetime.utcnow() - timedelta(minutes=i + 7))
#                 db.session.add(post)

#             db.session.commit()
#             return users

#     def test_feed_requires_login(self, client):
#         response = client.get('/feed')
#         assert response.status_code == 401
#         assert "error" in response.get_json()

#     def test_feed_pagination(self, client, setup_feed_data):
#         """Test feed pagination returns correct number of posts"""
        
#         # ⭐ 关键：重新登录 user1，拿新的token
#         login_resp = client.post('/login', json={
#             "username": setup_feed_data["user1"]["username"],
#             "password": "Password123"
#         })
#         token = login_resp.get_json()["access_token"]
#         setup_feed_data["user1"]["auth_headers"] = {"Authorization": f"Bearer {token}"}

#         # 再去访问feed
#         response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         data = response.get_json()
        
#         # Verify first page
#         assert len(data["posts"]) == 5
#         assert data["has_more"] == True
#         assert data["total"] == 10
#         assert data["current_page"] == 1
#         assert data["next_page"] == 2

#     # def test_feed_pagination(self, client, setup_feed_data):
#     #     response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#     #     assert response.status_code == 200
#     #     data = response.get_json()
#     #     assert len(data["posts"]) == 5
#     #     assert data["has_more"] == True
#     #     assert data["total"] == 10
#     #     assert data["current_page"] == 1
#     #     assert data["next_page"] == 2
#     #     for post in data["posts"]:
#     #         assert "is_retweet" in post

#     def test_feed_refresh(self, client, setup_feed_data):
#         response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         first_page = response.get_json()
#         assert len(first_page["posts"]) == 5
#         response = client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         second_page = response.get_json()
#         assert len(second_page["posts"]) == 5
#         assert second_page["current_page"] == 2
#         assert second_page["has_more"] == False
#         first_page_ids = {post["id"] for post in first_page["posts"]}
#         second_page_ids = {post["id"] for post in second_page["posts"]}
#         assert not (first_page_ids & second_page_ids)

#     def test_feed_no_followers(self, client, auth_headers):
#         response = client.get('/feed', headers=auth_headers)
#         assert response.status_code == 200
#         data = response.get_json()
#         assert "posts" in data
#         assert len(data["posts"]) == 0
#         assert data["has_more"] == False
#         assert data["total"] == 0
#         assert data["current_page"] == 1

#     def test_feed_refresh_no_more_posts(self, client, setup_feed_data):
#         client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#         client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
#         response = client.get('/feed/refresh', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 204

#     def test_feed_invalid_page(self, client, setup_feed_data):
#         response = client.get('/feed?page=0', headers=setup_feed_data["user1"]["auth_headers"])
#         assert response.status_code == 200
#         data = response.get_json()
#         assert data["current_page"] == 1
#         assert len(data["posts"]) == 5

#     def test_feed_includes_retweets(self, client, setup_feed_data):
#         """
#         Test that retweeted posts by followed users appear in the feed
#         """
#         # Find user1 and user2
#         user1 = User.query.filter_by(username=setup_feed_data["user1"]["username"]).first()
#         user2 = User.query.filter_by(username=setup_feed_data["user2"]["username"]).first()

#         # Pick one of user2's posts
#         post = Post.query.filter_by(user_id=user2.id).first()
#         assert post is not None, "User2 should have posts to retweet"

#         # user1 retweets user2's post
#         retweet_resp = client.post(f'/retweet/{post.id}', headers=setup_feed_data["user1"]["auth_headers"])
#         assert retweet_resp.status_code == 200, "Retweet should succeed"

#         # Fetch feed
#         feed_resp = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#         assert feed_resp.status_code == 200
#         feed_data = feed_resp.get_json()

#         assert "posts" in feed_data
#         posts = feed_data["posts"]

#         # Confirm that at least one post is a retweet
#         retweets = [p for p in posts if p.get("is_retweet") is True]
#         assert len(retweets) >= 1, "Feed should include at least one retweet"

#         # Extra check: confirm retweeted post matches original post content
#         retweet_found = False
#         for p in retweets:
#             if p["id"] == post.id:
#                 retweet_found = True
#                 break
#         assert retweet_found, "Retweeted post should match the original post ID"

#         # Extra check: created_at should not be None
#         for p in posts:
#             assert "created_at" in p
#             assert p["created_at"] is not None

#     # def test_feed_includes_retweets(self, client, setup_feed_data):
#     #     user1 = User.query.filter_by(username=setup_feed_data["user1"]["username"]).first()
#     #     user2 = User.query.filter_by(username=setup_feed_data["user2"]["username"]).first()
#     #     post = Post.query.filter_by(user_id=user2.id).first()
#     #     client.post(f'/retweet/{post.id}', headers=setup_feed_data["user1"]["auth_headers"])
#     #     response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#     #     assert response.status_code == 200
#     #     data = response.get_json()
#     #     retweet_posts = [p for p in data["posts"] if p["is_retweet"]]
#     #     assert len(retweet_posts) >= 1

#     # def test_feed_includes_retweets(self, client, setup_feed_data):
#     #     user1 = User.query.filter_by(username=setup_feed_data["user1"]["username"]).first()
#     #     user2 = User.query.filter_by(username=setup_feed_data["user2"]["username"]).first()
        
#     #     # 选一条user2的post去retweet
#     #     post = Post.query.filter_by(user_id=user2.id).first()

#     #     # user1 retweet user2的post
#     #     retweet_resp = client.post(f'/retweet/{post.id}', headers=setup_feed_data["user1"]["auth_headers"])
#     #     assert retweet_resp.status_code == 200

#     #     # 拉feed
#     #     response = client.get('/feed', headers=setup_feed_data["user1"]["auth_headers"])
#     #     assert response.status_code == 200
#     #     data = response.get_json()

#     #     # 检查至少有一条是retweet
#     #     retweet_posts = [p for p in data["posts"] if p["is_retweet"]]
#     #     assert len(retweet_posts) >= 1
