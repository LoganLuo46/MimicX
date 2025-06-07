from flask import Blueprint, jsonify, request
from services.block_service import (
    block_user, unblock_user, is_blocked,
    get_blocked_users, get_blocking_users
)
from utils.auth_middleware import login_required
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_cors import cross_origin

block_routes = Blueprint('block', __name__)

@block_routes.route('/<int:blocked_id>', methods=['POST', 'OPTIONS'])
@jwt_required()
def block(blocked_id):
    """Block a user"""
    if request.method == "OPTIONS":
        return '', 204
        
    current_user_id = get_jwt_identity()
    blocked_id = int(blocked_id)
    
    # Check for self-blocking first - ensure both are integers for comparison
    if int(current_user_id) == blocked_id:
        return jsonify({"error": "Cannot block yourself"}), 400
        
    try:
        block_data = block_user(current_user_id, blocked_id)
        return jsonify({
            "message": "User blocked successfully",
            "block": block_data
        }), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400



@block_routes.route('/unblock/<int:blocked_id>', methods=['POST', 'OPTIONS'])
@cross_origin(origins=["http://localhost:3000"], supports_credentials=True)
@jwt_required(optional=True)  # ✅ 关键点：让 OPTIONS 不被拦截
def unblock(blocked_id):
    if request.method == "OPTIONS":
        # ✅ 明确返回 CORS header
        response = jsonify({'message': 'Preflight OK'})
        response.headers.add("Access-Control-Allow-Origin", "http://localhost:3000")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type, Authorization")
        response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        response.headers.add("Access-Control-Allow-Credentials", "true")
        return response, 204

    current_user_id = get_jwt_identity()
    if current_user_id == blocked_id:
        return jsonify({"error": "Cannot unblock yourself"}), 400

    if unblock_user(current_user_id, blocked_id):
        return jsonify({"message": "User unblocked successfully"}), 200
    return jsonify({"error": "Block relationship not found"}), 404


# @block_routes.route('/unblock/<int:blocked_id>', methods=['POST', 'OPTIONS'])
# @cross_origin()
# @jwt_required()
# def unblock(blocked_id):
#     """Unblock a user"""
#     if request.method == "OPTIONS":
#         return '', 204
        
#     current_user_id = get_jwt_identity()
#     blocked_id = int(blocked_id)
    
#     # Check for self-unblocking first
#     if current_user_id == blocked_id:
#         return jsonify({"error": "Cannot unblock yourself"}), 400
        
#     if unblock_user(current_user_id, blocked_id):
#         return jsonify({"message": "User unblocked successfully"}), 200
#     return jsonify({"error": "Block relationship not found"}), 404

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

@block_routes.route('/blocked', methods=['GET', 'OPTIONS'])
@jwt_required()
def list_blocked():
    """Get list of users blocked by current user"""
    if request.method == "OPTIONS":
        return '', 204
        
    current_user_id = get_jwt_identity()
    blocked_users = get_blocked_users(current_user_id)
    return jsonify({
        "blocked_users": blocked_users
    }), 200

@block_routes.route('/blocking', methods=['GET', 'OPTIONS'])
@jwt_required()
def list_blocking():
    """Get list of users who have blocked current user"""
    if request.method == "OPTIONS":
        return '', 204
        
    current_user_id = get_jwt_identity()
    blocking_users = get_blocking_users(current_user_id)
    return jsonify({
        "blocking_users": blocking_users
    }), 200
