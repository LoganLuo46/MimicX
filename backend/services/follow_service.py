from models.follow import Follow
from models.user import User
from extensions import db
from sqlalchemy.exc import IntegrityError
import logging
from services.block_service import is_blocked

logger = logging.getLogger(__name__)

def follow_user(follower_id, followed_id):
    """
    Follow a user
    Args:
        follower_id: ID of the user who follows
        followed_id: ID of the user being followed
    Returns:
        follow: Follow relationship object
    Raises:
        ValueError: If user doesn't exist or trying to follow themselves
    """
    # Convert IDs to integers
    follower_id = int(follower_id)
    followed_id = int(followed_id)
    
    logger.info(f"Attempting to follow user {followed_id} by user {follower_id}")
    
    # Check if trying to follow themselves
    if follower_id == followed_id:
        logger.warning(f"User {follower_id} attempted to follow themselves")
        raise ValueError("Cannot follow yourself")
    
    # Check if the user to follow exists
    followed_user = User.query.get(followed_id)
    if not followed_user:
        logger.warning(f"User {followed_id} not found")
        raise ValueError("User to follow does not exist")
    
    # Check if the user is blocked
    if is_blocked(follower_id, followed_id):
        logger.warning(f"User {follower_id} attempted to follow blocked user {followed_id}")
        raise ValueError("Cannot follow a blocked user")
    
    try:
        follow = Follow(follower_id=follower_id, followed_id=followed_id)
        db.session.add(follow)
        db.session.commit()
        logger.info(f"Successfully followed user {followed_id}")
        return follow.to_dict()
    except IntegrityError:
        db.session.rollback()
        logger.warning(f"User {follower_id} already following user {followed_id}")
        raise ValueError("Already following this user")

def unfollow_user(follower_id, followed_id):
    """
    Unfollow a user
    Args:
        follower_id: ID of the user who unfollows
        followed_id: ID of the user being unfollowed
    Returns:
        bool: Whether the unfollow was successful
    """
    # Convert IDs to integers
    follower_id = int(follower_id)
    followed_id = int(followed_id)
    
    logger.info(f"Attempting to unfollow user {followed_id} by user {follower_id}")
    
    if follower_id == followed_id:
        logger.warning(f"User {follower_id} attempted to unfollow themselves")
        raise ValueError("Cannot unfollow yourself")
    
    follow = Follow.query.filter_by(
        follower_id=follower_id,
        followed_id=followed_id
    ).first()
    
    if not follow:
        logger.warning(f"User {follower_id} not following user {followed_id}")
        raise ValueError("Not following this user")
    
    db.session.delete(follow)
    db.session.commit()
    logger.info(f"Successfully unfollowed user {followed_id}")
    return True

def get_following_ids(user_id):
    """
    Get IDs of all users followed by the given user
    """
    user_id = int(user_id)
    follows = Follow.query.filter_by(follower_id=user_id).all()
    return [follow.followed_id for follow in follows]

def is_following(follower_id, followed_id):
    """
    Check if a user is following another user
    """
    follower_id = int(follower_id)
    followed_id = int(followed_id)
    return Follow.query.filter_by(
        follower_id=follower_id,
        followed_id=followed_id
    ).first() is not None
