# tests/test_like.py
import pytest
from models.post import Post
from extensions import db

@pytest.fixture
def create_post(client, auth_headers, app):
    def _create(content="Hello World"):
        with app.app_context():
            response = client.post('/tweet', json={"content": content}, headers=auth_headers)
            return response.get_json()["post"]["id"]
    return _create

def test_like_post_success(client, auth_headers, create_post):
    post_id = create_post()

    response = client.post(f'/like/{post_id}', headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["message"] == "Post liked successfully"

def test_like_post_already_liked(client, auth_headers, create_post):
    post_id = create_post()

    client.post(f'/like/{post_id}', headers=auth_headers)  # 第一次点赞
    response = client.post(f'/like/{post_id}', headers=auth_headers)  # 再点赞

    assert response.status_code == 400
    assert "Already liked" in response.get_json()["error"]

def test_unlike_post_success(client, auth_headers, create_post):
    post_id = create_post()

    client.post(f'/like/{post_id}', headers=auth_headers)
    response = client.post(f'/unlike/{post_id}', headers=auth_headers)

    assert response.status_code == 200
    data = response.get_json()
    assert data["message"] == "Post unliked successfully"

def test_unlike_post_not_liked(client, auth_headers, create_post):
    post_id = create_post()

    response = client.post(f'/unlike/{post_id}', headers=auth_headers)

    assert response.status_code == 400
    assert "haven't liked" in response.get_json()["error"]
