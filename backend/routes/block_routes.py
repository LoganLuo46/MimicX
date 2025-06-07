from flask import Blueprint, jsonify, request
from services.block_service import (
    block_user, unblock_user, is_blocked,
    get_blocked_users, get_blocking_users
)
from utils.auth_middleware import login_required
from flask_jwt_extended import jwt_required, get_jwt_identity

block_routes = Blueprint('block', __name__)

@block_routes.route('/block/<int:blocked_id>', methods=['POST'])
@login_required
def block(user_id, blocked_id):
    """Block a user"""
    # Convert IDs to integers for comparison
    user_id = int(user_id)
    blocked_id = int(blocked_id)
    
    # Check for self-blocking first
    if user_id == blocked_id:
        return jsonify({"error": "Cannot block yourself"}), 400
        
    try:
        block_data = block_user(user_id, blocked_id)
        return jsonify({
            "message": "User blocked successfully",
            "block": block_data
        }), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@block_routes.route('/unblock/<int:blocked_id>', methods=['POST'])
@login_required
def unblock(user_id, blocked_id):
    """Unblock a user"""
    # Convert IDs to integers for comparison
    user_id = int(user_id)
    blocked_id = int(blocked_id)
    
    # Check for self-unblocking first
    if user_id == blocked_id:
        return jsonify({"error": "Cannot unblock yourself"}), 400
        
    if unblock_user(user_id, blocked_id):
        return jsonify({"message": "User unblocked successfully"}), 200
    return jsonify({"error": "Block relationship not found"}), 404

@block_routes.route('/check/<int:target_id>', methods=['GET', 'OPTIONS'])
@jwt_required(optional=True)
def check_block(target_id):
    """Check if a user is blocked"""
    if request.method == "OPTIONS":
        return '', 204
        
    current_user_id = get_jwt_identity()
    if not current_user_id:
        return jsonify({"is_blocked": False}), 200
        
    is_user_blocked = is_blocked(current_user_id, target_id)
    return jsonify({
        "is_blocked": is_user_blocked
    }), 200

@block_routes.route('/block/blocked', methods=['GET'])
@login_required
def list_blocked(user_id):
    """Get list of users blocked by current user"""
    blocked_users = get_blocked_users(user_id)
    return jsonify({
        "blocked_users": blocked_users
    }), 200

@block_routes.route('/block/blocking', methods=['GET'])
@login_required
def list_blocking(user_id):
    """Get list of users who have blocked current user"""
    blocking_users = get_blocking_users(user_id)
    return jsonify({
        "blocking_users": blocking_users
    }), 200
