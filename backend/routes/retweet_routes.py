# routes/retweet_routes.py
from flask import Blueprint, jsonify
from services.retweet_service import add_retweet, remove_retweet, get_retweet_count
from utils.auth_middleware import login_required
from models.user import User

retweet_routes = Blueprint('retweet', __name__)

# 🔁 转发
@retweet_routes.route('/retweet/<int:post_id>', methods=['POST'])
@login_required
def retweet(current_user_id, post_id):
    try:
        count = add_retweet(current_user_id, post_id)
        user = User.query.get(current_user_id)
        return jsonify({
            "retweet_count": count,
            "retweeted": True,
            "retweeter_id": user.id,
            "retweeter_nickname": user.nickname,
            "retweeter_username": user.username
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# ↩️ 取消转发
@retweet_routes.route('/retweet/<int:post_id>', methods=['DELETE'])
@login_required
def unretweet(current_user_id, post_id):
    try:
        count = remove_retweet(current_user_id, post_id)
        return jsonify({"retweet_count": count, "retweeted": False}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# （可选）单独查转发数
@retweet_routes.route('/retweet/<int:post_id>/count', methods=['GET'])
@login_required
def retweet_count(current_user_id, post_id):
    return jsonify({"retweet_count": get_retweet_count(post_id)}), 200
