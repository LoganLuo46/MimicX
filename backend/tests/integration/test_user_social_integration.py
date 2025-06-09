import pytest
from app import create_app
from extensions import db
from models.user import User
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


@pytest.fixture
def user1(client):
    """创建第一个用户"""
    username = f"user1_{uuid.uuid4().hex[:8]}"
    password = "Password123"
    
    client.post('/register', json={"username": username, "password": password})
    response = client.post('/login', json={"username": username, "password": password})
    token = response.get_json()["access_token"]
    user = User.query.filter_by(username=username).first()
    
    return {
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
        "user": user,
        "username": username
    }


@pytest.fixture
def user2(client):
    """创建第二个用户"""
    username = f"user2_{uuid.uuid4().hex[:8]}"
    password = "Password123"
    
    client.post('/register', json={"username": username, "password": password})
    response = client.post('/login', json={"username": username, "password": password})
    token = response.get_json()["access_token"]
    user = User.query.filter_by(username=username).first()
    
    return {
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
        "user": user,
        "username": username
    }


@pytest.fixture
def user3(client):
    """创建第三个用户"""
    username = f"user3_{uuid.uuid4().hex[:8]}"
    password = "Password123"
    
    client.post('/register', json={"username": username, "password": password})
    response = client.post('/login', json={"username": username, "password": password})
    token = response.get_json()["access_token"]
    user = User.query.filter_by(username=username).first()
    
    return {
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
        "user": user,
        "username": username
    }


class TestUserSocialIntegration:
    """用户社交功能集成测试"""
    
    def test_complete_follow_flow(self, client, user1, user2):
        """测试完整的关注流程"""
        # 1. 用户1关注用户2
        follow_response = client.post(f'/follow/{user2["user"].id}',
                                    headers=user1["headers"])
        
        assert follow_response.status_code == 201
        follow_data = follow_response.get_json()
        assert "message" in follow_data
        assert "follow" in follow_data
        assert follow_data["message"] == "Successfully followed user"
        
        # 2. 验证关注记录在数据库中被创建
        follow_record = Follow.query.filter_by(
            follower_id=user1["user"].id,
            followed_id=user2["user"].id
        ).first()
        assert follow_record is not None
        
        # 3. 获取用户1的关注列表
        following_response = client.get('/following', headers=user1["headers"])
        assert following_response.status_code == 200
        following_data = following_response.get_json()
        
        user_ids = [user_id for user_id in following_data["following"]]
        assert user2["user"].id in user_ids
        
        # 4. 取消关注
        unfollow_response = client.post(f'/unfollow/{user2["user"].id}',
                                       headers=user1["headers"])
        
        assert unfollow_response.status_code == 200
        unfollow_data = unfollow_response.get_json()
        assert "message" in unfollow_data
        
        # 5. 验证关注记录被删除
        follow_record = Follow.query.filter_by(
            follower_id=user1["user"].id,
            followed_id=user2["user"].id
        ).first()
        assert follow_record is None
        
    def test_complete_block_flow(self, client, user1, user2):
        """测试完整的屏蔽流程"""
        # 1. 用户1屏蔽用户2
        block_response = client.post(f'/block/{user2["user"].id}',
                                   headers=user1["headers"])
        
        assert block_response.status_code == 201
        block_data = block_response.get_json()
        assert "message" in block_data
        assert "block" in block_data
        assert block_data["message"] == "User blocked successfully"
        
        # 2. 验证屏蔽记录在数据库中被创建
        block_record = Block.query.filter_by(
            blocker_id=user1["user"].id,
            blocked_id=user2["user"].id
        ).first()
        assert block_record is not None
        
        # 3. 获取用户1的屏蔽列表
        blocked_response = client.get('/block/blocked', headers=user1["headers"])
        assert blocked_response.status_code == 200
        blocked_data = blocked_response.get_json()
        
        blocked_user_ids = [block["blocked_id"] for block in blocked_data["blocked_users"]]
        assert user2["user"].id in blocked_user_ids
        
        # 4. 取消屏蔽
        unblock_response = client.post(f'/block/unblock/{user2["user"].id}',
                                      headers=user1["headers"])
        
        assert unblock_response.status_code == 200
        unblock_data = unblock_response.get_json()
        assert "message" in unblock_data
        
        # 5. 验证屏蔽记录被删除
        block_record = Block.query.filter_by(
            blocker_id=user1["user"].id,
            blocked_id=user2["user"].id
        ).first()
        assert block_record is None
        
    def test_user_search_functionality(self, client, user1, user2, user3):
        """测试用户搜索功能"""
        # 1. 搜索用户（使用部分用户名）
        search_term = user2["username"][:5]  # 搜索用户名的前5个字符
        
        search_response = client.get(f'/users/search?keyword={search_term}',
                                   headers=user1["headers"])
        
        assert search_response.status_code == 200
        search_data = search_response.get_json()
        assert isinstance(search_data, list)
        
        # 2. 验证搜索结果包含匹配的用户
        usernames = [user["username"] for user in search_data]
        assert any(search_term in username for username in usernames)
        
    def test_user_profile_access(self, client, user1, user2):
        """测试用户资料访问"""
        # 1. 获取自己的资料
        profile_response = client.get('/users/profile', headers=user1["headers"])
        assert profile_response.status_code == 200
        profile_data = profile_response.get_json()
        assert profile_data["username"] == user1["username"]
        
        # 2. 获取其他用户的资料
        other_profile_response = client.get(f'/users/profile/{user2["user"].id}',
                                          headers=user1["headers"])
        assert other_profile_response.status_code == 200
        other_profile_data = other_profile_response.get_json()
        assert other_profile_data["username"] == user2["username"]
        
    def test_follow_block_interaction(self, client, user1, user2):
        """测试关注和屏蔽的交互"""
        # 1. 用户1关注用户2
        follow_response = client.post(f'/follow/{user2["user"].id}',
                                    headers=user1["headers"])
        assert follow_response.status_code == 201
        
        # 2. 用户1屏蔽用户2（应该自动取消关注）
        block_response = client.post(f'/block/{user2["user"].id}',
                                   headers=user1["headers"])
        assert block_response.status_code == 201
        
        # 3. 验证关注关系被删除
        follow_record = Follow.query.filter_by(
            follower_id=user1["user"].id,
            followed_id=user2["user"].id
        ).first()
        assert follow_record is None
        
        # 4. 验证屏蔽记录存在
        block_record = Block.query.filter_by(
            blocker_id=user1["user"].id,
            blocked_id=user2["user"].id
        ).first()
        assert block_record is not None
        
    def test_cannot_follow_blocked_user(self, client, user1, user2):
        """测试不能关注已屏蔽的用户"""
        # 1. 用户1屏蔽用户2
        block_response = client.post(f'/block/{user2["user"].id}',
                                   headers=user1["headers"])
        assert block_response.status_code == 201
        
        # 2. 尝试关注已屏蔽的用户（应该失败）
        follow_response = client.post(f'/follow/{user2["user"].id}',
                                    headers=user1["headers"])
        assert follow_response.status_code == 400
        
    def test_follow_self_prevention(self, client, user1):
        """测试防止用户关注自己"""
        follow_response = client.post(f'/follow/{user1["user"].id}',
                                    headers=user1["headers"])
        assert follow_response.status_code == 400
        
    def test_block_self_prevention(self, client, user1):
        """测试防止用户屏蔽自己"""
        block_response = client.post(f'/block/{user1["user"].id}',
                                   headers=user1["headers"])
        assert block_response.status_code == 400
        
    def test_follow_nonexistent_user(self, client, user1):
        """测试关注不存在的用户"""
        follow_response = client.post('/follow/99999', headers=user1["headers"])
        assert follow_response.status_code == 400
        
    def test_block_nonexistent_user(self, client, user1):
        """测试屏蔽不存在的用户"""
        block_response = client.post('/block/99999', headers=user1["headers"])
        assert block_response.status_code == 400
        
    def test_duplicate_follow_prevention(self, client, user1, user2):
        """测试防止重复关注"""
        # 1. 第一次关注
        follow_response1 = client.post(f'/follow/{user2["user"].id}',
                                     headers=user1["headers"])
        assert follow_response1.status_code == 201
        
        # 2. 尝试再次关注同一用户
        follow_response2 = client.post(f'/follow/{user2["user"].id}',
                                     headers=user1["headers"])
        assert follow_response2.status_code == 400
        
    def test_duplicate_block_prevention(self, client, user1, user2):
        """测试防止重复屏蔽"""
        # 1. 第一次屏蔽
        block_response1 = client.post(f'/block/{user2["user"].id}',
                                    headers=user1["headers"])
        assert block_response1.status_code == 201
        
        # 2. 尝试再次屏蔽同一用户
        block_response2 = client.post(f'/block/{user2["user"].id}',
                                    headers=user1["headers"])
        assert block_response2.status_code == 400
        
    def test_social_operations_without_authentication(self, client, user1):
        """测试未认证时的社交操作"""
        # 关注
        follow_response = client.post(f'/follow/{user1["user"].id}')
        assert follow_response.status_code == 401
        
        # 屏蔽
        block_response = client.post(f'/block/{user1["user"].id}')
        assert block_response.status_code == 401
        
        # 搜索用户
        search_response = client.get('/users/search?q=test')
        assert search_response.status_code == 401
        
        # 获取资料
        profile_response = client.get('/users/profile')
        assert profile_response.status_code == 401
        
    def test_complex_social_network_scenario(self, client, user1, user2, user3):
        """测试复杂的社交网络场景"""
        # 1. 用户1关注用户2和用户3
        client.post(f'/follow/{user2["user"].id}', headers=user1["headers"])
        client.post(f'/follow/{user3["user"].id}', headers=user1["headers"])
        
        # 2. 用户2关注用户3
        client.post(f'/follow/{user3["user"].id}', headers=user2["headers"])
        
        # 3. 用户3关注用户1（形成关注循环）
        client.post(f'/follow/{user1["user"].id}', headers=user3["headers"])
        
        # 4. 验证所有关注关系
        # 用户1的关注列表
        following1_response = client.get('/following', headers=user1["headers"])
        following1_data = following1_response.get_json()
        following1_ids = [user_id for user_id in following1_data["following"]]
        assert user2["user"].id in following1_ids
        assert user3["user"].id in following1_ids
        
        # 用户2的关注列表
        following2_response = client.get('/following', headers=user2["headers"])
        following2_data = following2_response.get_json()
        following2_ids = [user_id for user_id in following2_data["following"]]
        assert user3["user"].id in following2_ids
        
        # 用户3的关注列表
        following3_response = client.get('/following', headers=user3["headers"])
        following3_data = following3_response.get_json()
        following3_ids = [user_id for user_id in following3_data["following"]]
        assert user1["user"].id in following3_ids
        
        # 5. 用户1屏蔽用户2（应该取消关注关系）
        client.post(f'/block/{user2["user"].id}', headers=user1["headers"])
        
        # 6. 验证关注关系被正确更新
        following1_response_after = client.get('/following', headers=user1["headers"])
        following1_data_after = following1_response_after.get_json()
        following1_ids_after = [user_id for user_id in following1_data_after["following"]]
        assert user2["user"].id not in following1_ids_after
        assert user3["user"].id in following1_ids_after 