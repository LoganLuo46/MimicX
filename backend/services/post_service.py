# services/post_service.py

from models.post import Post
from extensions import db
from utils.validators import validate_tweet_content
from sqlalchemy import desc, and_, not_
from services.follow_service import get_following_ids
from models.retweet import Retweet
from models.user import User
from sqlalchemy import or_
from models.user import User
from models.block import Block
from datetime import datetime

def create_post(user_id: int, content: str) -> dict:
    """Create a new post"""
    if len(content) > 280:
        raise ValueError("Content exceeds maximum length of 280 characters")
    
    post = Post(user_id=user_id, content=content)
    db.session.add(post)
    db.session.commit()
    return post.to_dict()

def delete_post_by_id(user_id: int, post_id: int) -> bool:
    """Delete a post by ID"""
    post = Post.query.get(post_id)
    if not post:
        return False
    if post.user_id != int(user_id):  # Ensure user_id is compared as integer
        return False
    
    db.session.delete(post)
    db.session.commit()
    return True

def get_posts_feed(user_id: int, page: int = 1, per_page: int = 5) -> dict:
    """
    Get posts feed including retweets, excluding blocked users.
    Args:
        user_id: ID of the current user.
        page: Current page number for pagination.
        per_page: Number of posts per page.
    Returns:
        A dictionary containing posts, pagination info, and metadata.
    """
    from models.retweet import Retweet
    from models.block import Block
    from sqlalchemy import func

    try:
        print(f"🔥 get_posts_feed for user_id {user_id}, page {page}")

        # Step 1: Get IDs of users the current user follows, including self
        following_ids = [int(id) for id in get_following_ids(user_id) + [user_id]]
        print(f"🔥 following_ids + self: {following_ids}")

        if not following_ids:
            return {
                "posts": [],
                "has_more": False,
                "total": 0,
                "current_page": page,
                "next_page": None
            }

        # Step 2: Get blocked and blocking users
        blocked_users = db.session.query(Block.blocked_id).filter(Block.blocker_id == user_id).all()
        blocking_users = db.session.query(Block.blocker_id).filter(Block.blocked_id == user_id).all()
        blocked_ids = set([id[0] for id in blocked_users + blocking_users])

        # Step 3: Filter allowed user IDs (exclude blocked users)
        allowed_user_ids = [int(id) for id in following_ids if id not in blocked_ids]
        print(f"🔥 allowed_user_ids after filtering blocked users: {allowed_user_ids}")

        if not allowed_user_ids:
            return {
                "posts": [],
                "has_more": False,
                "total": 0,
                "current_page": page,
                "next_page": None
            }

        # Step 4: Query original posts
        post_query = db.session.query(
            Post.id.label('post_id'),
            Post.user_id.label('author_id'),
            Post.content.label('content'),
            Post.created_at.label('created_at'),  # ⭐给Post的created_at明确label
            db.literal(False).label('is_retweet'),
            db.literal(None).label('retweeter_id'),
            db.literal(None).label('retweet_created_at')
        ).filter(Post.user_id.in_(allowed_user_ids))

        # Step 5: Query retweets
        retweet_query = db.session.query(
            Post.id.label('post_id'),
            Post.user_id.label('author_id'),
            Post.content.label('content'),
            Retweet.created_at.label('created_at'),  # ⭐给Retweet的created_at明确label
            db.literal(True).label('is_retweet'),
            Retweet.user_id.label('retweeter_id'),
            Retweet.created_at.label('retweet_created_at')
        ).join(Post, Post.id == Retweet.post_id)\
        .filter(Retweet.user_id.in_(allowed_user_ids))

        # 加一个行内给subquery起名字
        posts_and_retweets = post_query.union_all(retweet_query).subquery('posts_and_retweets')

        # 然后用这个名字继续query
        feed_query = db.session.query(posts_and_retweets).order_by(
            func.coalesce(posts_and_retweets.c.retweet_created_at, posts_and_retweets.c.created_at).desc()
        )

        # Step 8: Pagination
        total = feed_query.count()
        feed_items = feed_query.offset((page - 1) * per_page).limit(per_page).all()

        # Step 9: Format posts
        posts_list = []
        for item in feed_items:
            posts_list.append({
                "post_id": item.post_id,
                "author_id": item.author_id,
                "content": item.content,
                "created_at": item.created_at.isoformat(),
                "is_retweet": item.is_retweet,
                "retweeter_id": item.retweeter_id,
                "retweet_created_at": item.retweet_created_at.isoformat() if item.retweet_created_at else None
            })

        # Step 10: Determine pagination info
        has_more = (page * per_page) < total
        next_page = page + 1 if has_more else None

        return {
            "posts": posts_list,
            "has_more": has_more,
            "total": total,
            "current_page": page,
            "next_page": next_page
        }

    except Exception as e:
        print(f"🔥 Error in get_posts_feed: {e}")
        return {
            "posts": [],
            "has_more": False,
            "total": 0,
            "current_page": page,
            "next_page": None,
            "error": str(e)
        }

def refresh_posts_feed(user_id: int, page: int = 1) -> dict:
    """Refresh posts feed with next page"""
    feed_data = get_posts_feed(user_id, page=page)
    if not feed_data["posts"]:
        return None  # 返回 None 表示没有更多推文
    return feed_data
