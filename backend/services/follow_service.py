from models.follow import Follow
from models.user import User
from extensions import db
from sqlalchemy.exc import IntegrityError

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
    # Check if trying to follow themselves
    if follower_id == followed_id:
        raise ValueError("Cannot follow yourself")
    
    # Check if the user to follow exists
    followed_user = User.query.get(followed_id)
    if not followed_user:
        raise ValueError("User to follow does not exist")
    
    try:
        follow = Follow(follower_id=follower_id, followed_id=followed_id)
        db.session.add(follow)
        db.session.commit()
        return follow.to_dict()
    except IntegrityError:
        db.session.rollback()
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
    if follower_id == followed_id:
        raise ValueError("Cannot unfollow yourself")
    
    follow = Follow.query.filter_by(
        follower_id=follower_id,
        followed_id=followed_id
    ).first()
    
    if not follow:
        raise ValueError("Not following this user")
    
    db.session.delete(follow)
    db.session.commit()
    return True

def get_following_ids(user_id):
    """
    Get IDs of all users followed by the given user
    """
    follows = Follow.query.filter_by(follower_id=user_id).all()
    return [follow.followed_id for follow in follows]

def is_following(follower_id, followed_id):
    """
    Check if a user is following another user
    """
    return Follow.query.filter_by(
        follower_id=follower_id,
        followed_id=followed_id
    ).first() is not None
