from functools import wraps
from flask_jwt_extended import jwt_required as flask_jwt_required, get_jwt_identity, verify_jwt_in_request, get_jwt
from extensions import token_blacklist
from flask import jsonify

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()

        jti = get_jwt()["jti"]
        if jti in token_blacklist:
            return jsonify({"error": "Token has been revoked"}), 401

        current_user = get_jwt_identity()
        return fn(current_user, *args, **kwargs)
    return wrapper

# def login_required(f):
#     @wraps(f)
#     @flask_jwt_required()
#     def decorated_function(*args, **kwargs):
#         kwargs['user_id'] = get_jwt_identity()
#         return f(*args, **kwargs)
#     return decorated_function 