from models.user import User
from extensions import db
from werkzeug.security import check_password_hash, generate_password_hash
from utils.validators import validate_username
import logging

logger = logging.getLogger(__name__)

def update_user_profile(user_id, data):
    """
    Update user profile information.
    Args:
        user_id: The ID of the user to update
        data: Dictionary containing the fields to update (username, bio, profile_picture_url, password)
    Returns:
        Updated user object
    Raises:
        ValueError: If validation fails or user not found
    """
    logger.info(f"Attempting to update profile for user_id: {user_id}")
    user = User.query.get(user_id)
    if not user:
        logger.error(f"User not found with id: {user_id}")
        raise ValueError("User not found")

    if 'password' in data:
        logger.info("Password update requested")
        password_data = data['password']
        logger.debug(f"Received password data type: {type(password_data)}")
        
        if not isinstance(password_data, dict):
            logger.error(f"Invalid password data format: {password_data}")
            raise ValueError("Password update requires a dictionary with 'current_password' and 'new_password' fields")
        
        current_password = password_data.get('current_password')
        new_password = password_data.get('new_password')
        
        if not current_password or not new_password:
            logger.error("Missing required password fields")
            raise ValueError("Both current_password and new_password are required in the password object")
            
        if not check_password_hash(user.password_hash, current_password):
            logger.error("Current password verification failed")
            raise ValueError("Current password is incorrect")
            
        if len(new_password) < 6:
            logger.error("New password too short")
            raise ValueError("New password must be at least 6 characters long")
            
        user.password_hash = generate_password_hash(new_password)
        logger.info("Password successfully updated")

    if 'username' in data:
        new_username = data['username']
        # Check if username is taken by another user
        existing_user = User.query.filter(
            User.username == new_username,
            User.id != user_id
        ).first()
        if existing_user:
            raise ValueError("Username already taken")
        validate_username(new_username)
        user.username = new_username

    if 'bio' in data:
        bio = data['bio']
        if len(bio) > 255:
            raise ValueError("Bio must be less than 255 characters")
        user.bio = bio

    if 'profile_picture_url' in data:
        url = data['profile_picture_url']
        user.profile_picture_url = url

    if 'nickname' in data:
        nickname = data['nickname']
        if len(nickname) > 64:  # 根据数据库字段长度限制
            raise ValueError("Nickname must be less than 64 characters")
        user.nickname = nickname

    db.session.commit()
    return user
