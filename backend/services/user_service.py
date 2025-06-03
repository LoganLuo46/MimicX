from models.user import User
from extensions import db
from werkzeug.security import check_password_hash
from utils.validators import validate_username

def update_user_profile(user_id, data):
    """
    Update user profile information.
    Args:
        user_id: The ID of the user to update
        data: Dictionary containing the fields to update (username, bio, profile_picture_url)
    Returns:
        Updated user object
    Raises:
        ValueError: If validation fails or user not found
    """
    user = User.query.get(user_id)
    if not user:
        raise ValueError("User not found")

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

    db.session.commit()
    return user
