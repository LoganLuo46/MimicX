from flask import Blueprint, jsonify, request, g
from services.follow_service import follow_user, unfollow_user, get_following_ids, is_following
from utils.auth_middleware import login_required

follow_bp = Blueprint('follow', __name__)

@follow_bp.route('/follow/<int:target_user_id>', methods=['POST'])
@login_required
def follow(current_user_id, target_user_id):
    """
    Follow a user
    Args:
        current_user_id: ID of the current user (from login_required)
        target_user_id: ID of the user to follow
    Returns:
        JSON response with follow status
    """
    try:
        if str(current_user_id) == str(target_user_id):
            return jsonify({"error": "Cannot follow yourself"}), 400
        follow = follow_user(int(current_user_id), target_user_id)
        return jsonify({
            "message": "Successfully followed user",
            "follow": follow
        }), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@follow_bp.route('/unfollow/<int:target_user_id>', methods=['POST'])
@login_required
def unfollow(current_user_id, target_user_id):
    """
    Unfollow a user
    Args:
        current_user_id: ID of the current user (from login_required)
        target_user_id: ID of the user to unfollow
    Returns:
        JSON response with unfollow status
    """
    try:
        if str(current_user_id) == str(target_user_id):
            return jsonify({"error": "Cannot unfollow yourself"}), 400
        unfollow_user(int(current_user_id), target_user_id)
        return jsonify({
            "message": "Successfully unfollowed user"
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@follow_bp.route('/following/<int:target_user_id>', methods=['GET'])
@login_required
def check_following(current_user_id, target_user_id):
    """
    Check if current user is following a specific user
    Args:
        current_user_id: ID of the current user (from login_required)
        target_user_id: ID of the user to check
    Returns:
        JSON response with following status
    """
    is_following_user = is_following(int(current_user_id), target_user_id)
    return jsonify({
        "is_following": is_following_user
    }), 200

@follow_bp.route('/following', methods=['GET'])
@login_required
def get_following(current_user_id):
    """
    Get list of users that the current user follows
    Args:
        current_user_id: ID of the current user (from login_required)
    Returns:
        JSON response with list of following user IDs
    """
    following = get_following_ids(int(current_user_id))
    return jsonify({
        "following": following
    }), 200
