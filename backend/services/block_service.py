from extensions import db
from models.block import Block
from models.user import User
from models.follow import Follow
from sqlalchemy.exc import IntegrityError

def block_user(blocker_id: int, blocked_id: int) -> dict:
    """Block a user"""
    # check if user exists
    blocked_user = User.query.get(blocked_id)
    if not blocked_user:
        raise ValueError("User to block does not exist")
        
    # check if blocking yourself
    if blocker_id == blocked_id:
        raise ValueError("Cannot block yourself")
    
    # create blocking relationship
    try:
        # First try to unfollow the user if following
        follow = Follow.query.filter_by(
            follower_id=blocker_id,
            followed_id=blocked_id
        ).first()
        if follow:
            db.session.delete(follow)
            
        block = Block(blocker_id=blocker_id, blocked_id=blocked_id)
        db.session.add(block)
        db.session.commit()
        return block.to_dict()
    except IntegrityError:
        db.session.rollback()
        raise ValueError("Already blocked this user")

def unblock_user(blocker_id: int, blocked_id: int) -> bool:
    """Unblock a user"""
    block = Block.query.filter_by(
        blocker_id=blocker_id,
        blocked_id=blocked_id
    ).first()
    
    if not block:
        return False
    
    db.session.delete(block)
    db.session.commit()
    return True

def is_blocked(user_id: int, target_id: int) -> bool:
    """Check if target_id is blocked by user_id"""
    return Block.query.filter_by(
        blocker_id=user_id,
        blocked_id=target_id
    ).first() is not None

def get_blocked_users(user_id: int) -> list:
    """Get all users blocked by the given user"""
    blocks = Block.query.filter_by(blocker_id=user_id).all()
    return [block.to_dict() for block in blocks]

def get_blocking_users(user_id: int) -> list:
    """Get all users who have blocked the given user"""
    blocks = Block.query.filter_by(blocked_id=user_id).all()
    return [block.to_dict() for block in blocks]
