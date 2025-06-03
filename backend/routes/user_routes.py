from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from utils.jwt_helper import get_current_user
from utils.auth_middleware import login_required
from services.user_service import update_user_profile

user_routes = Blueprint('user', __name__)

@user_routes.route('/profile', methods=['PUT'])
@login_required
def update_profile(user_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        # Validate that at least one field is being updated
        valid_fields = {'username', 'bio', 'profile_picture_url'}
        if not any(field in data for field in valid_fields):
            return jsonify({
                "error": "At least one valid field must be provided",
                "valid_fields": list(valid_fields)
            }), 400

        user = update_user_profile(user_id, data)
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