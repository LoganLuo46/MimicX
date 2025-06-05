from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from utils.jwt_helper import get_current_user
from utils.auth_middleware import login_required
from services.user_service import update_user_profile

user_routes = Blueprint('user', __name__)

@user_routes.route('/profile', methods=['GET'])
@login_required
def get_current_profile(current_user_id):
    from models import User
    user = User.query.get(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "id": user.id,
        "username": user.username,
        "nickname": user.nickname,
        "profile_picture_url": user.profile_picture_url,
        "bio": user.bio
    }), 200

@user_routes.route('/profile/<int:user_id>', methods=['GET'])
@login_required
def get_profile(current_user_id, user_id):
    from models import User
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "id": user.id,
        "username": user.username,
        "nickname": user.nickname,
        "profile_picture_url": user.profile_picture_url,
        "bio": user.bio
    }), 200


@user_routes.route('/profile', methods=['PUT'])
@login_required
def update_profile(current_user_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        valid_fields = {'username', 'bio', 'profile_picture_url'}
        if not any(field in data for field in valid_fields):
            return jsonify({
                "error": "At least one valid field must be provided",
                "valid_fields": list(valid_fields)
            }), 400

        # 查的是当前用户（由 token 提供）
        user = update_user_profile(current_user_id, data)
        return jsonify({
            "message": "Profile updated successfully",
            "user": {
                "id": user.id,
                "username": user.username,
                "bio": user.bio,
                "profile_picture_url": user.profile_picture_url
            }
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
