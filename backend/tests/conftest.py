import pytest
from app import create_app
from extensions import db
import uuid

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "postgresql://myuser:mypassword@localhost:5432/mydatabase",
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(autouse=True)
def app_context(app):
    with app.app_context():
        yield

@pytest.fixture
def auth_headers(client):
    """
    注册一个随机用户并登录，拿到 Authorization headers
    """
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    password = "Password123"

    # 注册
    client.post('/register', json={"username": username, "password": password})

    # 登录
    resp = client.post('/login', json={"username": username, "password": password})
    access_token = resp.get_json()["access_token"]

    return {"Authorization": f"Bearer {access_token}"}