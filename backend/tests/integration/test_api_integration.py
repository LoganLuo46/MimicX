import pytest
from app import create_app
from extensions import db
from models.user import User
from models.post import Post
from models.comment import Comment
from models.like import Like
from models.retweet import Retweet
from models.follow import Follow
from models.block import Block
import uuid


@pytest.fixture
def app():
    """创建用于集成测试的应用实例"""
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "postgresql://myuser:mypassword@localhost:5432/mydatabase",
        "JWT_SECRET_KEY": "test-secret-key"
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture(autouse=True)
def app_context(app):
    """自动提供应用上下文"""
    with app.app_context():
        yield


class TestAPIIntegration:
    """API端到端集成测试"""
    
    def test_complete_user_journey(self, client):
        """测试完整的用户使用流程"""
        # 1. 注册新用户
        username = f"user_{uuid.uuid4().hex[:8]}"
        password = "Password123"
        
        register_response = client.post('/register', json={
            "username": username,
            "password": password
        })
        assert register_response.status_code == 201
        user_id = register_response.get_json()["id"]
        
        # 2. 登录获取token
        login_response = client.post('/login', json={
            "username": username,
            "password": password
        })
        assert login_response.status_code == 200
        token = login_response.get_json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 3. 获取用户资料
        profile_response = client.get('/users/profile', headers=headers)
        assert profile_response.status_code == 200
        profile_data = profile_response.get_json()
        assert profile_data["username"] == username
        
        # 4. 创建推文
        tweet_response = client.post('/tweet', 
                                   json={"content": "测试推文"},
                                   headers=headers)
        assert tweet_response.status_code == 201
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 5. 获取feed验证推文存在
        feed_response = client.get('/feed', headers=headers)
        assert feed_response.status_code == 200
        feed_data = feed_response.get_json()
        tweet_contents = [tweet["content"] for tweet in feed_data["posts"]]
        assert "测试推文" in tweet_contents
        
        # 6. 登出
        logout_response = client.post('/logout', headers=headers)
        assert logout_response.status_code == 200
        
    def test_multi_user_interaction_flow(self, client):
        """测试多用户交互流程"""
        users = []
        
        # 1. 创建三个用户
        for i in range(3):
            username = f"user{i}_{uuid.uuid4().hex[:6]}"
            password = "Password123"
            
            # 注册
            register_response = client.post('/register', json={
                "username": username,
                "password": password
            })
            assert register_response.status_code == 201
            
            # 登录
            login_response = client.post('/login', json={
                "username": username,
                "password": password
            })
            token = login_response.get_json()["access_token"]
            
            users.append({
                "username": username,
                "token": token,
                "headers": {"Authorization": f"Bearer {token}"},
                "id": register_response.get_json()["id"]
            })
        
        # 2. 用户0创建推文
        tweet_response = client.post('/tweet',
                                   json={"content": "大家好，这是我的推文！"},
                                   headers=users[0]["headers"])
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 3. 用户1关注用户0
        follow_response = client.post(f'/follow/{users[0]["id"]}',
                                    headers=users[1]["headers"])
        assert follow_response.status_code == 201
        
        # 4. 用户1点赞用户0的推文
        like_response = client.post(f'/like/{tweet_id}',
                                  headers=users[1]["headers"])
        assert like_response.status_code == 200
        assert like_response.get_json()["liked"] == True
        
        # 5. 用户2转发用户0的推文
        retweet_response = client.post(f'/retweet/{tweet_id}',
                                     headers=users[2]["headers"])
        assert retweet_response.status_code == 200
        assert retweet_response.get_json()["retweeted"] == True
        
        # 6. 用户2评论用户0的推文
        comment_response = client.post(f'/posts/{tweet_id}/comments',
                                     json={"content": "很棒的推文！"},
                                     headers=users[2]["headers"])
        assert comment_response.status_code == 201
        
        # 7. 验证所有交互都被正确记录
        feed_response = client.get('/feed', headers=users[0]["headers"])
        feed_data = feed_response.get_json()
        
        our_tweet = next((tweet for tweet in feed_data["posts"] if tweet["id"] == tweet_id), None)
        assert our_tweet is not None
        assert our_tweet["like_count"] == 1
        assert our_tweet["retweet_count"] == 1
        
        # 8. 获取评论验证评论存在
        comments_response = client.get(f'/posts/{tweet_id}/comments',
                                     headers=users[0]["headers"])
        comments_data = comments_response.get_json()
        assert len(comments_data) == 1
        assert comments_data[0]["content"] == "很棒的推文！"
        
    def test_error_handling_flow(self, client):
        """测试错误处理流程"""
        # 1. 尝试使用无效凭据登录
        invalid_login = client.post('/login', json={
            "username": "nonexistent",
            "password": "wrongpassword"
        })
        assert invalid_login.status_code == 401
        
        # 2. 尝试访问需要认证的路由而不提供token
        unauthorized_access = client.get('/users/profile')
        assert unauthorized_access.status_code == 401
        
        # 3. 注册用户
        username = f"user_{uuid.uuid4().hex[:8]}"
        password = "Password123"
        
        client.post('/register', json={
            "username": username,
            "password": password
        })
        
        login_response = client.post('/login', json={
            "username": username,
            "password": password
        })
        token = login_response.get_json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 4. 尝试点赞不存在的推文
        like_nonexistent = client.post('/like/99999', headers=headers)
        assert like_nonexistent.status_code == 400
        
        # 5. 尝试关注不存在的用户
        follow_nonexistent = client.post('/follow/99999', headers=headers)
        assert follow_nonexistent.status_code == 400
        
        # 6. 尝试创建空内容推文
        empty_tweet_response = client.post('/tweet', 
                                         json={"content": ""},
                                         headers=headers)
        assert empty_tweet_response.status_code == 201
        
    def test_data_consistency_across_operations(self, client):
        """测试跨操作的数据一致性"""
        # 1. 创建两个用户
        user1_data = {"username": f"user1_{uuid.uuid4().hex[:6]}", "password": "Password123"}
        user2_data = {"username": f"user2_{uuid.uuid4().hex[:6]}", "password": "Password123"}
        
        # 注册用户
        client.post('/register', json=user1_data)
        client.post('/register', json=user2_data)
        
        # 登录用户
        login1 = client.post('/login', json=user1_data)
        login2 = client.post('/login', json=user2_data)
        
        user1_token = login1.get_json()["access_token"]
        user2_token = login2.get_json()["access_token"]
        
        user1_headers = {"Authorization": f"Bearer {user1_token}"}
        user2_headers = {"Authorization": f"Bearer {user2_token}"}
        
        # 获取用户ID
        profile1 = client.get('/users/profile', headers=user1_headers)
        profile2 = client.get('/users/profile', headers=user2_headers)
        
        user1_id = profile1.get_json()["id"]
        user2_id = profile2.get_json()["id"]
        
        # 2. 用户1创建推文
        tweet_response = client.post('/tweet',
                                   json={"content": "数据一致性测试推文"},
                                   headers=user1_headers)
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 3. 用户2进行各种操作
        # 关注用户1
        client.post(f'/follow/{user1_id}', headers=user2_headers)
        
        # 点赞推文
        client.post(f'/like/{tweet_id}', headers=user2_headers)
        
        # 转发推文
        client.post(f'/retweet/{tweet_id}', headers=user2_headers)
        
        # 评论推文
        client.post(f'/posts/{tweet_id}/comments',
                   json={"content": "测试评论"},
                   headers=user2_headers)
        
        # 4. 验证数据库中的数据一致性
        # 检查用户关注关系
        following_response = client.get('/following', headers=user2_headers)
        following_data = following_response.get_json()
        following_ids = [user_id for user_id in following_data["following"]]
        assert user1_id in following_ids
        
        # 检查推文统计
        feed_response = client.get('/feed', headers=user1_headers)
        feed_data = feed_response.get_json()
        our_tweet = next((tweet for tweet in feed_data["posts"] if tweet["id"] == tweet_id), None)
        
        assert our_tweet["like_count"] == 1
        assert our_tweet["retweet_count"] == 1
        assert our_tweet["liked_by_me"] == False  # 用户1没有点赞自己的推文
        assert our_tweet["retweeted_by_me"] == False  # 用户1没有转发自己的推文
        
        # 从用户2的角度检查
        feed_response2 = client.get('/feed', headers=user2_headers)
        feed_data2 = feed_response2.get_json()
        our_tweet2 = next((tweet for tweet in feed_data2["posts"] if tweet["id"] == tweet_id), None)
        
        assert our_tweet2["liked_by_me"] == True  # 用户2点赞了推文
        assert our_tweet2["retweeted_by_me"] == True  # 用户2转发了推文
        
        # 5. 测试取消操作的一致性
        # 取消点赞
        client.delete(f'/like/{tweet_id}', headers=user2_headers)
        
        # 取消转发
        client.delete(f'/retweet/{tweet_id}', headers=user2_headers)
        
        # 取消关注
        client.post(f'/unfollow/{user1_id}', headers=user2_headers)
        
        # 验证所有计数都正确更新
        final_feed = client.get('/feed', headers=user1_headers)
        final_feed_data = final_feed.get_json()
        final_tweet = next((tweet for tweet in final_feed_data["posts"] if tweet["id"] == tweet_id), None)
        
        assert final_tweet["like_count"] == 0
        assert final_tweet["retweet_count"] == 0
        
        final_following = client.get('/following', headers=user2_headers)
        final_following_data = final_following.get_json()
        final_following_ids = [user_id for user_id in final_following_data["following"]]
        assert user1_id not in final_following_ids
        
    def test_application_health_check(self, client):
        """测试应用健康检查"""
        # 测试根路由
        response = client.get('/')
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "ok"
        
    def test_concurrent_operations_simulation(self, client):
        """模拟并发操作测试"""
        # 1. 创建用户
        username = f"concurrent_user_{uuid.uuid4().hex[:6]}"
        password = "Password123"
        
        client.post('/register', json={"username": username, "password": password})
        login_response = client.post('/login', json={"username": username, "password": password})
        token = login_response.get_json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. 快速创建多条推文（模拟快速点击）
        tweet_ids = []
        for i in range(5):
            tweet_response = client.post('/tweet',
                                       json={"content": f"并发测试推文 {i}"},
                                       headers=headers)
            assert tweet_response.status_code == 201
            tweet_id = tweet_response.get_json()["post"]["id"]
            tweet_ids.append(tweet_id)
        
        # 3. 验证所有推文都被正确创建
        feed_response = client.get('/feed', headers=headers)
        feed_data = feed_response.get_json()
        feed_tweet_ids = [tweet["id"] for tweet in feed_data["posts"]]
        
        for tweet_id in tweet_ids:
            assert tweet_id in feed_tweet_ids
            
    def test_edge_cases_and_boundary_conditions(self, client):
        """测试边界条件和特殊情况"""
        # 1. 注册用户
        username = f"edge_case_user_{uuid.uuid4().hex[:6]}"
        password = "Password123"
        
        client.post('/register', json={"username": username, "password": password})
        login_response = client.post('/login', json={"username": username, "password": password})
        token = login_response.get_json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. 尝试关注自己
        profile_response = client.get('/users/profile', headers=headers)
        user_id = profile_response.get_json()["id"]
        
        self_follow = client.post(f'/follow/{user_id}', headers=headers)
        assert self_follow.status_code == 400
        
        # 3. 尝试屏蔽自己
        self_block = client.post(f'/block/{user_id}', headers=headers)
        assert self_block.status_code == 400
        
        # 4. 创建推文然后立即删除
        tweet_response = client.post('/tweet',
                                   json={"content": "即将被删除的推文"},
                                   headers=headers)
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        delete_response = client.delete(f'/tweet/{tweet_id}', headers=headers)
        assert delete_response.status_code == 200
        
        # 验证推文确实被删除
        feed_response = client.get('/feed', headers=headers)
        feed_data = feed_response.get_json()
        tweet_contents = [tweet["content"] for tweet in feed_data["posts"]]
        assert "即将被删除的推文" not in tweet_contents 