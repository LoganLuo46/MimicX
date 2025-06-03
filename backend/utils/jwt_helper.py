from flask_jwt_extended import create_access_token, get_jwt_identity, decode_token
from jwt.exceptions import InvalidTokenError

def generate_token(identity):
    """
    Generate a JWT token for the given identity (e.g., user ID).
    """
    return create_access_token(identity=identity)

def get_current_user():
    """
    Get the current user identity from the JWT token.
    """
    return get_jwt_identity()

def verify_token(token):
    """
    Verify the JWT token and return the user identity.
    Raises an exception if the token is invalid.
    """
    try:
        decoded = decode_token(token)
        return decoded['sub']  # 'sub' contains the user identity
    except InvalidTokenError:
        raise Exception("Invalid token")
