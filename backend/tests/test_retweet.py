import pytest
from services.retweet_service import retweet_post, unretweet_post
from models.retweet import Retweet
from extensions import db


@pytest.fixture
def create_post(client, auth_headers, app):
    def _create(content="Hello World"):
        with app.app_context():
            response = client.post('/tweet', json={"content": content}, headers=auth_headers)
            return response.get_json()["post"]["id"]
    return _create

def test_retweet_success(client, auth_headers, create_post):
    post_id = create_post()
    response = client.post(f'/retweet/{post_id}', headers=auth_headers)
    assert response.status_code == 200
    assert "retweeted successfully" in response.get_json()["message"]

def test_retweet_already_retweeted(client, auth_headers, create_post):
    post_id = create_post()
    client.post(f'/retweet/{post_id}', headers=auth_headers)
    response = client.post(f'/retweet/{post_id}', headers=auth_headers)
    assert response.status_code == 400
    assert "Already retweeted" in response.get_json()["error"]

def test_unretweet_success(client, auth_headers, create_post):
    post_id = create_post()
    client.post(f'/retweet/{post_id}', headers=auth_headers)
    response = client.post(f'/unretweet/{post_id}', headers=auth_headers)
    assert response.status_code == 200
    assert "unretweeted successfully" in response.get_json()["message"]

def test_unretweet_not_retweeted(client, auth_headers, create_post):
    post_id = create_post()
    response = client.post(f'/unretweet/{post_id}', headers=auth_headers)
    assert response.status_code == 400
    assert "haven't retweeted" in response.get_json()["error"]

def test_retweet_post_not_found(client, auth_headers):
    response = client.post('/retweet/999999', headers=auth_headers)
    assert response.status_code == 400
    assert "Post not found" in response.get_json()["error"]

def test_unretweet_post_not_found(client, auth_headers):
    response = client.post('/unretweet/999999', headers=auth_headers)
    assert response.status_code == 400
    assert "haven't retweeted" in response.get_json()["error"]

def test_retweet_unauthorized(client):
    response = client.post('/retweet/1')
    assert response.status_code == 401
    assert "Authentication token is missing" in response.get_json()["error"]

def test_unretweet_unauthorized(client):
    response = client.post('/unretweet/1')
    assert response.status_code == 401
    assert "Authentication token is missing" in response.get_json()["error"]

def test_retweet_without_auth(client, create_post):
    post_id = create_post()
    response = client.post(f'/retweet/{post_id}')
    assert response.status_code == 401
    assert "Authentication token is missing" in response.get_json()["error"]

def test_retweet_post_not_found_service(app):
    with app.app_context():
        # 随便用一个不存在的post_id
        non_existent_post_id = 99999
        try:
            retweet_post(user_id=1, post_id=non_existent_post_id)
        except ValueError as e:
            assert str(e) == "Post not found."
        else:
            assert False, "Expected ValueError was not raised"

def test_unretweet_post_not_retweeted_service(app):
    with app.app_context():
        # 随便用一个不存在的retweet关系
        try:
            unretweet_post(user_id=1, post_id=99999)
        except ValueError as e:
            assert str(e) == "You haven't retweeted this post."
        else:
            assert False, "Expected ValueError was not raised"

def test_retweet_post_success_service(app, client, auth_headers, create_post):
    with app.app_context():
        post_id = create_post()
        # 正常调用retweet_post，不应该报错
        retweet_post(user_id=1, post_id=post_id)
        
        retweet = Retweet.query.filter_by(user_id=1, post_id=post_id).first()
        assert retweet is not None

def test_unretweet_post_success_service(app, client, auth_headers, create_post):
    with app.app_context():
        post_id = create_post()
        # 先retweet一下
        retweet_post(user_id=1, post_id=post_id)
        # 然后unretweet
        unretweet_post(user_id=1, post_id=post_id)
        
        retweet = Retweet.query.filter_by(user_id=1, post_id=post_id).first()
        assert retweet is None
