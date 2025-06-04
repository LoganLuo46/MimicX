# routes/like_routes.py
from flask import Blueprint, jsonify
from services.like_service import add_like, remove_like, get_like_count
from utils.auth_middleware import login_required

like_routes = Blueprint('like', __name__)

# 👍 点赞
@like_routes.route('/like/<int:post_id>', methods=['POST'])
@login_required
def like(current_user_id, post_id):
    try:
        like_count = add_like(current_user_id, post_id)
        return jsonify({"like_count": like_count, "liked": True}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# 👎 取消点赞
@like_routes.route('/like/<int:post_id>', methods=['DELETE'])
@login_required
def unlike(current_user_id, post_id):
    try:
        like_count = remove_like(current_user_id, post_id)
        return jsonify({"like_count": like_count, "liked": False}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# （可选）查询某条 post 的点赞数
@like_routes.route('/like/<int:post_id>/count', methods=['GET'])
@login_required
def like_count(current_user_id, post_id):
    like_count = get_like_count(post_id)
    return jsonify({"like_count": like_count}), 200

