# 4. 创建推文然后立即删除
tweet_response = client.post('/tweet',
                           json={"content": "即将被删除的推文"},
                           headers=headers)
tweet_id = tweet_response.get_json()["post"]["id"]

# 删除推文
delete_response = client.delete(f'/tweet/{tweet_id}', headers=headers)
assert delete_response.status_code == 200

# 验证推文已被删除
get_response = client.get(f'/tweet/{tweet_id}', headers=headers)
assert get_response.status_code == 404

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
    following_response = client.get(f'/following/{user1_id}', headers=user2_headers)
    following_data = following_response.get_json()
    assert following_data["is_following"] == True

    # 检查点赞关系
    like = Like.query.filter_by(
        user_id=user2_id,
        post_id=tweet_id
    ).first()
    assert like is not None

    # 检查转发关系
    retweet = Retweet.query.filter_by(
        user_id=user2_id,
        post_id=tweet_id
    ).first()
    assert retweet is not None

    # 检查评论关系
    comment = Comment.query.filter_by(
        user_id=user2_id,
        post_id=tweet_id
    ).first()
    assert comment is not None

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

    # 删除推文
    delete_response = client.delete(f'/tweet/{tweet_id}', headers=headers)
    assert delete_response.status_code == 200

    # 验证推文已被删除
    get_response = client.get(f'/tweet/{tweet_id}', headers=headers)
    assert get_response.status_code == 404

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

    # 5. 验证点赞在数据库中被删除
    like = Like.query.filter_by(
        user_id=second_authenticated_user["user"].id,
        post_id=tweet_id
    ).first()
    assert like is None