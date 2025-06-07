import pytest
from app import create_app
from extensions import db
from models.user import User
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


class TestUserAuthenticationIntegration:
    """用户认证集成测试"""
    
    def test_complete_user_registration_flow(self, client):
        """测试完整的用户注册流程"""
        # 1. 注册新用户
        username = f"testuser_{uuid.uuid4().hex[:8]}"
        password = "Password123"
        
        response = client.post('/register', json={
            "username": username,
            "password": password
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data["username"] == username
        assert "id" in data
        
        # 2. 验证用户在数据库中被创建
        user = User.query.filter_by(username=username).first()
        assert user is not None
        assert user.username == username
        
        # 3. 验证密码被正确加密
        from werkzeug.security import check_password_hash
        assert check_password_hash(user.password_hash, password)
        
    def test_complete_user_login_flow(self, client):
        """测试完整的用户登录流程"""
        # 1. 先注册用户
        username = f"testuser_{uuid.uuid4().hex[:8]}"
        password = "Password123"
        
        client.post('/register', json={
            "username": username,
            "password": password
        })
        
        # 2. 登录用户
        response = client.post('/login', json={
            "username": username,
            "password": password
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert "access_token" in data
        
        # 3. 验证token有效性 - 使用token访问受保护的路由
        token = data["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        profile_response = client.get('/users/profile', headers=headers)
        assert profile_response.status_code == 200
        profile_data = profile_response.get_json()
        assert profile_data["username"] == username
        
    def test_registration_with_existing_username(self, client):
        """测试使用已存在用户名注册"""
        username = f"testuser_{uuid.uuid4().hex[:8]}"
        password = "Password123"
        
        # 1. 注册第一个用户
        response1 = client.post('/register', json={
            "username": username,
            "password": password
        })
        assert response1.status_code == 201
        
        # 2. 尝试使用相同用户名注册
        response2 = client.post('/register', json={
            "username": username,
            "password": "AnotherPassword123"
        })
        
        assert response2.status_code == 400
        data = response2.get_json()
        assert "already exists" in data["error"].lower()
        
    def test_login_with_invalid_credentials(self, client):
        """测试使用错误凭据登录"""
        username = f"testuser_{uuid.uuid4().hex[:8]}"
        password = "Password123"
        
        # 1. 先注册用户
        client.post('/register', json={
            "username": username,
            "password": password
        })
        
        # 2. 使用错误密码登录
        response = client.post('/login', json={
            "username": username,
            "password": "WrongPassword"
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert "invalid" in data["error"].lower()
        
    def test_access_protected_route_without_token(self, client):
        """测试未认证访问受保护路由"""
        response = client.get('/users/profile')
        assert response.status_code == 401
        
    def test_access_protected_route_with_invalid_token(self, client):
        """测试使用无效token访问受保护路由"""
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = client.get('/users/profile', headers=headers)
        assert response.status_code == 401  # Invalid token returns 401
        
    def test_logout_functionality(self, client):
        """测试登出功能"""
        # 1. 注册并登录用户
        username = f"testuser_{uuid.uuid4().hex[:8]}"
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
        
        # 2. 验证token有效
        profile_response = client.get('/users/profile', headers=headers)
        assert profile_response.status_code == 200
        
        # 3. 登出
        logout_response = client.post('/logout', headers=headers)
        assert logout_response.status_code == 200
        
    def test_password_validation_on_registration(self, client):
        """测试注册时的密码验证"""
        username = f"testuser_{uuid.uuid4().hex[:8]}"
        
        # 测试密码太短
        response = client.post('/register', json={
            "username": username,
            "password": "123"
        })
        assert response.status_code == 400
        
        # 测试密码没有字母
        response = client.post('/register', json={
            "username": username,
            "password": "12345678"
        })
        assert response.status_code == 400
        
        # 测试密码没有数字
        response = client.post('/register', json={
            "username": username,
            "password": "Password"
        })
        assert response.status_code == 400
        
    def test_missing_required_fields(self, client):
        """测试缺少必要字段的请求"""
        # 注册时缺少用户名
        response = client.post('/register', json={
            "password": "Password123"
        })
        assert response.status_code == 400
        
        # 注册时缺少密码
        response = client.post('/register', json={
            "username": "testuser"
        })
        assert response.status_code == 400
        
        # 登录时缺少用户名
        response = client.post('/login', json={
            "password": "Password123"
        })
        assert response.status_code == 400
        
        # 登录时缺少密码
        response = client.post('/login', json={
            "username": "testuser"
        })
        assert response.status_code == 400 