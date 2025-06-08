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