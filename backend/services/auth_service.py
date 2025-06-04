from models.user import User
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from utils.validators import validate_password
from utils.jwt_helper import generate_token

def register_user(username, password, nickname):
    validate_password(password)
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        raise ValueError("Username already exists")

    # Hash the password and create a new user
    password_hash = generate_password_hash(password, method="pbkdf2:sha256")
    new_user = User(username=username, password_hash=password_hash, nickname=nickname)
    db.session.add(new_user)
    db.session.commit()
    return new_user

def login_user(username, password):
    """
    Authenticate the user and return a JWT token if successful.
    """
    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        raise ValueError("Invalid username or password")

    # Generate a JWT token for the authenticated user
    token = generate_token(identity=str(user.id))
    return token