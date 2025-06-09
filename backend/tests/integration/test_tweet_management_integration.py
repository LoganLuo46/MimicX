import pytest
from app import create_app
from extensions import db
from models.user import User
from models.post import Post
from models.like import Like
from models.retweet import Retweet
from models.comment import Comment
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


@pytest.fixture
def authenticated_user(client):
    """创建并返回已认证用户的token和信息"""
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    password = "Password123"
    
    # 注册用户
    client.post('/register', json={
        "username": username,
        "password": password
    })
    
    # 登录获取token
    response = client.post('/login', json={
        "username": username,
        "password": password
    })
    
    token = response.get_json()["access_token"]
    user = User.query.filter_by(username=username).first()
    
    return {
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
        "user": user,
        "username": username
    }


@pytest.fixture
def second_authenticated_user(client):
    """创建第二个已认证用户"""
    username = f"testuser2_{uuid.uuid4().hex[:8]}"
    password = "Password123"
    
    # 注册用户
    client.post('/register', json={
        "username": username,
        "password": password
    })
    
    # 登录获取token
    response = client.post('/login', json={
        "username": username,
        "password": password
    })
    
    token = response.get_json()["access_token"]
    user = User.query.filter_by(username=username).first()
    
    return {
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
        "user": user,
        "username": username
    }


class TestTweetManagementIntegration:
    """推文管理集成测试"""
    
    def test_complete_tweet_creation_flow(self, client, authenticated_user):
        """测试完整的推文创建流程"""
        tweet_content = "这是我的第一条推文！"
        
        # 1. 创建推文
        response = client.post('/tweet', 
                             json={"content": tweet_content},
                             headers=authenticated_user["headers"])
        
        assert response.status_code == 201
        data = response.get_json()
        # API返回格式: {"message": "Post created successfully", "post": {...}}
        post_data = data["post"]
        assert post_data["content"] == tweet_content
        assert post_data["user_id"] == authenticated_user["user"].id
        assert "id" in post_data
        assert "created_at" in post_data  # 使用created_at而不是timestamp
        
        # 2. 验证推文在数据库中被创建
        tweet = Post.query.filter_by(content=tweet_content).first()
        assert tweet is not None
        assert tweet.user_id == authenticated_user["user"].id
        
    def test_fetch_tweet_feed(self, client, authenticated_user):
        """测试获取推文feed"""
        # 1. 创建几条推文
        tweets = [
            "第一条推文",
            "第二条推文", 
            "第三条推文"
        ]
        
        created_tweets = []
        for content in tweets:
            response = client.post('/tweet',
                                 json={"content": content},
                                 headers=authenticated_user["headers"])
            created_tweets.append(response.get_json()["post"])  # 从post字段获取数据
        
        # 2. 获取推文feed
        response = client.get('/feed', headers=authenticated_user["headers"])
        
        assert response.status_code == 200
        feed_data = response.get_json()
        # API返回格式: {"posts": [...], "has_more": ..., "total": ..., ...}
        posts = feed_data["posts"]
        assert isinstance(posts, list)
        assert len(posts) >= len(tweets)
        
        # 验证推文内容
        feed_contents = [tweet["content"] for tweet in posts]
        for tweet_content in tweets:
            assert tweet_content in feed_contents
            
    def test_tweet_like_functionality(self, client, authenticated_user, second_authenticated_user):
        """测试推文点赞功能"""
        # 1. 用户1创建推文
        tweet_content = "这是一条测试推文"
        tweet_response = client.post('/tweet',
                                   json={"content": tweet_content},
                                   headers=authenticated_user["headers"])
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 2. 用户2点赞推文
        like_response = client.post(f'/like/{tweet_id}',
                                  headers=second_authenticated_user["headers"])
        
        assert like_response.status_code == 200
        like_data = like_response.get_json()
        assert like_data["liked"] == True
        assert like_data["like_count"] == 1
        
        # 3. 验证点赞在数据库中被记录
        like = Like.query.filter_by(
            user_id=second_authenticated_user["user"].id,
            post_id=tweet_id
        ).first()
        assert like is not None
        
        # 4. 用户2取消点赞
        unlike_response = client.delete(f'/like/{tweet_id}',
                                    headers=second_authenticated_user["headers"])
        
        assert unlike_response.status_code == 200
        unlike_data = unlike_response.get_json()
        assert unlike_data["liked"] == False
        assert unlike_data["like_count"] == 0
        
    def test_tweet_retweet_functionality(self, client, authenticated_user, second_authenticated_user):
        """测试推文转发功能"""
        # 1. 用户1创建推文
        tweet_content = "这是一条要被转发的推文"
        tweet_response = client.post('/tweet',
                                   json={"content": tweet_content},
                                   headers=authenticated_user["headers"])
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 2. 用户2转发推文
        retweet_response = client.post(f'/retweet/{tweet_id}',
                                     headers=second_authenticated_user["headers"])
        
        assert retweet_response.status_code == 200
        retweet_data = retweet_response.get_json()
        assert retweet_data["retweeted"] == True
        assert retweet_data["retweet_count"] == 1
        
        # 3. 验证转发记录在数据库中被创建
        retweet_record = Retweet.query.filter_by(
            post_id=tweet_id, 
            user_id=second_authenticated_user["user"].id
        ).first()
        assert retweet_record is not None
        
        # 4. 取消转发
        unretweet_response = client.delete(f'/retweet/{tweet_id}',
                                         headers=second_authenticated_user["headers"])
        
        assert unretweet_response.status_code == 200
        unretweet_data = unretweet_response.get_json()
        assert unretweet_data["retweeted"] == False
        assert unretweet_data["retweet_count"] == 0
        
    def test_tweet_comment_functionality(self, client, authenticated_user, second_authenticated_user):
        """测试推文评论功能"""
        # 1. 用户1创建推文
        tweet_content = "这是一条要被评论的推文"
        tweet_response = client.post('/tweet',
                                   json={"content": tweet_content},
                                   headers=authenticated_user["headers"])
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 2. 用户2评论推文
        comment_content = "这是一条评论"
        comment_response = client.post(f'/posts/{tweet_id}/comments',
                                     json={"content": comment_content},
                                     headers=second_authenticated_user["headers"])
        
        assert comment_response.status_code == 201
        comment_data = comment_response.get_json()
        assert comment_data["content"] == comment_content
        assert comment_data["post_id"] == tweet_id
        assert comment_data["user_id"] == second_authenticated_user["user"].id
        
        # 3. 获取推文的所有评论
        comments_response = client.get(f'/posts/{tweet_id}/comments',
                                     headers=authenticated_user["headers"])
        
        assert comments_response.status_code == 200
        comments_data = comments_response.get_json()
        assert isinstance(comments_data, list)
        assert len(comments_data) >= 1
        assert any(comment["content"] == comment_content for comment in comments_data)
        
    def test_tweet_delete_functionality(self, client, authenticated_user):
        """测试推文删除功能"""
        # 1. 创建推文
        tweet_content = "这条推文将被删除"
        tweet_response = client.post('/tweet',
                                   json={"content": tweet_content},
                                   headers=authenticated_user["headers"])
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 2. 删除推文
        delete_response = client.delete(f'/tweet/{tweet_id}',
                                      headers=authenticated_user["headers"])
        
        assert delete_response.status_code == 200
        
        # 3. 验证推文在数据库中被删除
        deleted_tweet = Post.query.get(tweet_id)
        assert deleted_tweet is None
        
    def test_unauthorized_tweet_operations(self, client, authenticated_user, second_authenticated_user):
        """测试未授权的推文操作"""
        # 1. 用户1创建推文
        tweet_response = client.post('/tweet',
                                   json={"content": "测试推文"},
                                   headers=authenticated_user["headers"])
        assert tweet_response.status_code == 201
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 2. 用户2尝试删除用户1的推文（应该失败）
        delete_response = client.delete(f'/tweet/{tweet_id}',
                                      headers=second_authenticated_user["headers"])
        
        assert delete_response.status_code == 404
        
    def test_tweet_without_authentication(self, client):
        """测试未认证时的推文操作"""
        # 1. 尝试创建推文（应该失败）
        response = client.post('/tweet', json={"content": "测试推文"})
        assert response.status_code == 401
        
        # 2. 尝试获取feed（应该失败）
        response = client.get('/feed')
        assert response.status_code == 401
        
    def test_tweet_with_empty_content(self, client, authenticated_user):
        """测试创建空内容推文"""
        response = client.post('/tweet',
                             json={"content": ""},
                             headers=authenticated_user["headers"])
        
        assert response.status_code == 201
        
    def test_like_nonexistent_tweet(self, client, authenticated_user):
        """测试点赞不存在的推文"""
        response = client.post('/like/99999',
                             headers=authenticated_user["headers"])
        
        assert response.status_code == 400
        
    def test_complex_tweet_interaction_flow(self, client, authenticated_user, second_authenticated_user):
        """测试复杂的推文交互流程"""
        # 1. 用户1创建推文
        tweet_response = client.post('/tweet',
                                   json={"content": "这是一条复杂交互的推文"},
                                   headers=authenticated_user["headers"])
        tweet_id = tweet_response.get_json()["post"]["id"]
        
        # 2. 用户2点赞推文
        client.post(f'/like/{tweet_id}', headers=second_authenticated_user["headers"])
        
        # 3. 用户2转发推文
        client.post(f'/retweet/{tweet_id}', headers=second_authenticated_user["headers"])
        
        # 4. 用户2评论推文
        client.post(f'/posts/{tweet_id}/comments',
                   json={"content": "很棒的推文！"},
                   headers=second_authenticated_user["headers"])
        
        # 5. 获取feed，验证所有交互都被正确记录
        feed_response = client.get('/feed', headers=authenticated_user["headers"])
        feed_data = feed_response.get_json()
        
        # 找到我们的推文
        our_tweet = next((tweet for tweet in feed_data["posts"] if tweet["id"] == tweet_id), None)
        assert our_tweet is not None
        assert our_tweet["like_count"] == 1
        assert our_tweet["retweet_count"] == 1
        assert our_tweet["liked_by_me"] == False  # 用户1没有点赞自己的推文
        assert our_tweet["retweeted_by_me"] == False  # 用户1没有转发自己的推文 