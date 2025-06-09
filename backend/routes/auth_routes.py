from flask import Blueprint, request, jsonify
from services.auth_service import register_user, login_user
from utils.auth_middleware import login_required
from flask_jwt_extended import get_jwt
from extensions import token_blacklist

auth_routes = Blueprint('auth', __name__)

@auth_routes.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    nickname = data.get('nickname', username)

    # Validate input
    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    try:
        # Attempt to register the user
        new_user = register_user(username, password, nickname)
        return jsonify({
            "id": new_user.id,
            "username": new_user.username,
            "nickname": new_user.nickname
        }), 201
    except ValueError as e:
        # Handle errors such as username already existing
        return jsonify({"error": str(e)}), 400

@auth_routes.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    try:
        token = login_user(username, password)
        return jsonify({"access_token": token}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 401

@auth_routes.route('/logout', methods=['POST'])
@login_required
def logout(user_id):
    """
    Simple logout endpoint that returns a success message.
    The client is responsible for removing the token.
    """
    jti = get_jwt()["jti"]  # jti是JWT的唯一标识
    token_blacklist.add(jti)
    return jsonify({
        "message": "Successfully logged out",
        "details": "Token has been revoked."
    }), 200
    

