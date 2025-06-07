from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from utils.jwt_helper import get_current_user
from utils.auth_middleware import login_required
from services.user_service import update_user_profile
import logging

logger = logging.getLogger(__name__)

user_routes = Blueprint('user', __name__, url_prefix='/users')

@user_routes.route('/search', methods=['GET'])
@login_required
def search_users(current_user_id):
    """Search users by username or nickname"""
    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return jsonify([]), 200

    from models import User
    users = User.query.filter(
        (User.username.ilike(f'%{keyword}%')) | 
        (User.nickname.ilike(f'%{keyword}%'))
    ).all()
    
    return jsonify([{
        "id": user.id,
        "username": user.username,
        "nickname": user.nickname,
        "profile_picture_url": user.profile_picture_url,
        "bio": user.bio
    } for user in users]), 200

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
    """
    Update user profile information.
    Request body format:
    {
        "username": "new_username",  # optional
        "nickname": "new_nickname",  # optional
        "bio": "new bio",           # optional
        "profile_picture_url": "url", # optional
        "password": {               # optional
            "current_password": "current_password",
            "new_password": "new_password"
        }
    }
    """
    try:
        data = request.get_json()
        logger.info(f"Received profile update request for user {current_user_id}")
        logger.debug(f"Request data: {data}")
        
        if not data:
            logger.error("No data provided in request")
            return jsonify({"error": "No data provided"}), 400

        valid_fields = {'username', 'bio', 'profile_picture_url', 'password', 'nickname'}
        if not any(field in data for field in valid_fields):
            logger.error(f"Invalid fields provided. Valid fields are: {valid_fields}")
            return jsonify({
                "error": "At least one valid field must be provided",
                "valid_fields": list(valid_fields)
            }), 400

        user = update_user_profile(current_user_id, data)
        logger.info(f"Profile updated successfully for user {current_user_id}")
        return jsonify({
            "message": "Profile updated successfully",
            "user": {
                "id": user.id,
                "username": user.username,
                "nickname": user.nickname,
                "bio": user.bio,
                "profile_picture_url": user.profile_picture_url
            }
        }), 200
    except ValueError as e:
        logger.error(f"Error updating profile: {str(e)}")
        return jsonify({"error": str(e)}), 400
