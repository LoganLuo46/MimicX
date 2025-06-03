# routes/like_routes.py
from flask import Blueprint, jsonify
from services.like_service import like_post, unlike_post
from utils.auth_middleware import login_required

like_routes = Blueprint('like', __name__)

@like_routes.route('/like/<int:post_id>', methods=['POST'])
@login_required
def like(user_id, post_id):
    try:
        like_post(user_id, post_id)
        return jsonify({"message": "Post liked successfully"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@like_routes.route('/unlike/<int:post_id>', methods=['POST'])
@login_required
def unlike(user_id, post_id):
    try:
        unlike_post(user_id, post_id)
        return jsonify({"message": "Post unliked successfully"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
