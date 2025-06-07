# services/post_service.py
from datetime import datetime
from sqlalchemy import func, and_, desc
from extensions import db
from models.post import Post
from models.retweet import Retweet
from models.like import Like
from models.block import Block
from services.follow_service import get_following_ids
from models.user import User
from flask_jwt_extended import get_jwt_identity
import logging
from sqlalchemy.orm import aliased
from flask import jsonify

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────
# 基础：发帖 / 删帖
# ──────────────────────────────────────────────────────────
def create_post(user_id: int, content: str) -> dict:
    if len(content) > 280:
        raise ValueError("Content exceeds 280 characters")
    post = Post(user_id=user_id, content=content)
    db.session.add(post)
    db.session.commit()
    return post.to_dict()

def delete_post_by_id(user_id: int, post_id: int) -> bool:
    post = Post.query.get(post_id)
    if not post or post.user_id != int(user_id):
        return False
    db.session.delete(post)
    db.session.commit()
    return True

# ──────────────────────────────────────────────────────────
# Feed / Refresh
# ──────────────────────────────────────────────────────────
def get_posts_feed(user_id: int, page: int = 1, per_page: int = 5) -> dict:
    """
    返回关注用户+自己 的原帖 + 转发（按时间倒序），
    并排除互相屏蔽的用户；每条记录带：
      like_count, liked_by_me, retweet_count, retweeted_by_me
    """
    try:
        # ① 关注 + 自己
        followed_ids = [int(i) for i in get_following_ids(user_id)] + [user_id]

        if not followed_ids:
            return _empty_feed(page)

        # ② 过滤被屏蔽 / 屏蔽我的
        blocked_ids = {
            *{b[0] for b in db.session.query(Block.blocked_id)
                                .filter(Block.blocker_id == user_id)},
            *{b[0] for b in db.session.query(Block.blocker_id)
                                .filter(Block.blocked_id == user_id)}
        }
        allowed_ids = [i for i in followed_ids if i not in blocked_ids]
        if not allowed_ids:
            return _empty_feed(page)

        # ③ 子查询：我是否点过赞 / 转发过
        def liked_by_me_sq(uid):
            return db.session.query(func.count(Like.id))\
                .filter(and_(Like.post_id == Post.id, Like.user_id == uid))\
                .correlate(Post).as_scalar()

        def retweeted_by_me_sq(uid):
            return db.session.query(func.count(Retweet.id))\
                .filter(and_(Retweet.post_id == Post.id, Retweet.user_id == uid))\
                .correlate(Post).as_scalar()

        # ④ 原帖 SELECT
        post_q = db.session.query(
            Post.id.label('id'),
            Post.user_id.label('user_id'),
            Post.content.label('content'),
            Post.created_at.label('created_at'),
            db.literal(False).label('is_retweet'),
            db.literal(None).label('retweeter_id'),
            db.literal(None).label('retweet_created_at'),
            Post.like_count.label('like_count'),
            Post.retweet_count.label('retweet_count'),
            liked_by_me_sq(user_id).label('liked_by_me'),
            retweeted_by_me_sq(user_id).label('retweeted_by_me'),
            User.nickname.label('user_nickname'),
            User.username.label('username'),
            db.literal(None).label('retweeter_nickname'),
            db.literal(None).label('retweeter_username'),
        ).join(User, User.id == Post.user_id)\
         .filter(Post.user_id.in_(allowed_ids))

        # ⑤ 转发 SELECT
        Retweeter = aliased(User)
        retweet_q = db.session.query(
            Post.id.label('id'),
            Post.user_id.label('user_id'),
            Post.content.label('content'),
            Retweet.created_at.label('created_at'),
            db.literal(True).label('is_retweet'),
            Retweet.user_id.label('retweeter_id'),
            Retweet.created_at.label('retweet_created_at'),
            Post.like_count.label('like_count'),
            Post.retweet_count.label('retweet_count'),
            liked_by_me_sq(user_id).label('liked_by_me'),
            retweeted_by_me_sq(user_id).label('retweeted_by_me'),
            User.nickname.label('user_nickname'),
            User.username.label('username'),
            Retweeter.nickname.label('retweeter_nickname'),
            Retweeter.username.label('retweeter_username'),
        ).join(Post, Post.id == Retweet.post_id)\
         .join(User, User.id == Post.user_id)\
         .join(Retweeter, Retweeter.id == Retweet.user_id)\
         .filter(Retweet.user_id.in_(allowed_ids))

        # ⑥ 合并并按时间倒序
        union_sq = post_q.union_all(retweet_q).subquery('u')
        feed_q = db.session.query(union_sq).order_by(
            func.coalesce(union_sq.c.retweet_created_at,
                          union_sq.c.created_at).desc()
        )

        total = feed_q.count()
        rows  = feed_q.offset((page - 1) * per_page).limit(per_page).all()

        posts = [{
            "id": r.id,
            "user_id": r.user_id,
            "content": r.content,
            "created_at": r.created_at.isoformat(),
            "is_retweet": r.is_retweet,
            "retweeter_id": r.retweeter_id,
            "retweet_created_at": (
                r.retweet_created_at.isoformat() if r.retweet_created_at else None
            ),
            "like_count": r.like_count,
            "liked_by_me": bool(r.liked_by_me),
            "retweet_count": r.retweet_count,
            "retweeted_by_me": bool(r.retweeted_by_me),
            "user_nickname": r.user_nickname,
            "username": r.username,
            "retweeter_nickname": getattr(r, "retweeter_nickname", None),
            "retweeter_username": getattr(r, "retweeter_username", None),
        } for r in rows]

        has_more = page * per_page < total
        return {
            "posts": posts,
            "has_more": has_more,
            "total": total,
            "current_page": page,
            "next_page": page + 1 if has_more else None
        }
    except Exception as e:
        print('get_posts_feed error:', e)
        return jsonify({"error": str(e)}), 400

def refresh_posts_feed(user_id: int, page: int = 1) -> dict:
    data = get_posts_feed(user_id, page)
    return data if data["posts"] else None

# ──────────────────────────────────────────────────────────
# Helper
# ──────────────────────────────────────────────────────────
def _empty_feed(page: int):
    return {
        "posts": [],
        "has_more": False,
        "total": 0,
        "current_page": page,
        "next_page": None
    }

def get_post_by_id(post_id, user_id=None):
    """
    Get a single post by ID
    Args:
        post_id: ID of the post to retrieve
        user_id: ID of the current user (optional)
    Returns:
        Post object or None if not found
    """
    logger.info(f"Getting post by ID: {post_id}, user_id: {user_id}")
    from models import Post, User
    post = Post.query.get(post_id)
    if not post:
        logger.warning(f"Post not found with ID: {post_id}")
        return None
        
    # Get user info
    user = User.query.get(post.user_id)
    if not user:
        logger.warning(f"User not found for post {post_id}, user_id: {post.user_id}")
        return None

    # Check if current user has liked/retweeted this post
    from models.like import Like
    from models.retweet import Retweet
    
    liked_by_me = False
    retweeted_by_me = False
    if user_id:
        liked_by_me = bool(Like.query.filter_by(user_id=user_id, post_id=post.id).first())
        retweeted_by_me = bool(Retweet.query.filter_by(user_id=user_id, post_id=post.id).first())
    
    result = {
        "id": post.id,
        "user_id": post.user_id,
        "content": post.content,
        "created_at": post.created_at.isoformat(),
        "is_retweet": False,
        "retweeter_id": None,
        "retweet_created_at": None,
        "like_count": post.like_count,
        "liked_by_me": liked_by_me,
        "retweet_count": post.retweet_count,
        "retweeted_by_me": retweeted_by_me,
        "user_nickname": user.nickname,
        "username": user.username
    }
    logger.info(f"Successfully retrieved post: {result}")
    return result

def get_user_posts_feed(user_id: int, target_user_id: int, page: int = 1, per_page: int = 5) -> dict:
    """
    Get all posts and retweets for a specific user's profile.
    Args:
        user_id: ID of the current user (for like/retweet status)
        target_user_id: ID of the user whose profile we're viewing
        page: Page number for pagination
        per_page: Number of posts per page
    Returns:
        Dictionary containing posts and pagination info
    """
    try:
        # ① 子查询：我是否点过赞 / 转发过
        def liked_by_me_sq(uid):
            return db.session.query(func.count(Like.id))\
                .filter(and_(Like.post_id == Post.id, Like.user_id == uid))\
                .correlate(Post).as_scalar()

        def retweeted_by_me_sq(uid):
            return db.session.query(func.count(Retweet.id))\
                .filter(and_(Retweet.post_id == Post.id, Retweet.user_id == uid))\
                .correlate(Post).as_scalar()

        # ② 原帖 SELECT
        post_q = db.session.query(
            Post.id.label('id'),
            Post.user_id.label('user_id'),
            Post.content.label('content'),
            Post.created_at.label('created_at'),
            db.literal(False).label('is_retweet'),
            db.literal(None).label('retweeter_id'),
            db.literal(None).label('retweet_created_at'),
            Post.like_count.label('like_count'),
            Post.retweet_count.label('retweet_count'),
            liked_by_me_sq(user_id).label('liked_by_me'),
            retweeted_by_me_sq(user_id).label('retweeted_by_me'),
            User.nickname.label('user_nickname'),
            User.username.label('username'),
            db.literal(None).label('retweeter_nickname'),
            db.literal(None).label('retweeter_username'),
        ).join(User, User.id == Post.user_id)\
         .filter(Post.user_id == target_user_id)

        # ③ 转发 SELECT
        Retweeter = aliased(User)
        retweet_q = db.session.query(
            Post.id.label('id'),
            Post.user_id.label('user_id'),
            Post.content.label('content'),
            Retweet.created_at.label('created_at'),
            db.literal(True).label('is_retweet'),
            Retweet.user_id.label('retweeter_id'),
            Retweet.created_at.label('retweet_created_at'),
            Post.like_count.label('like_count'),
            Post.retweet_count.label('retweet_count'),
            liked_by_me_sq(user_id).label('liked_by_me'),
            retweeted_by_me_sq(user_id).label('retweeted_by_me'),
            User.nickname.label('user_nickname'),
            User.username.label('username'),
            Retweeter.nickname.label('retweeter_nickname'),
            Retweeter.username.label('retweeter_username'),
        ).join(Post, Post.id == Retweet.post_id)\
         .join(User, User.id == Post.user_id)\
         .join(Retweeter, Retweeter.id == Retweet.user_id)\
         .filter(Retweet.user_id == target_user_id)

        # ④ 合并并按时间倒序
        union_sq = post_q.union_all(retweet_q).subquery('u')
        feed_q = db.session.query(union_sq).order_by(
            func.coalesce(union_sq.c.retweet_created_at,
                          union_sq.c.created_at).desc()
        )

        total = feed_q.count()
        rows  = feed_q.offset((page - 1) * per_page).limit(per_page).all()

        posts = [{
            "id": r.id,
            "user_id": r.user_id,
            "content": r.content,
            "created_at": r.created_at.isoformat(),
            "is_retweet": r.is_retweet,
            "retweeter_id": r.retweeter_id,
            "retweet_created_at": (
                r.retweet_created_at.isoformat() if r.retweet_created_at else None
            ),
            "like_count": r.like_count,
            "liked_by_me": bool(r.liked_by_me),
            "retweet_count": r.retweet_count,
            "retweeted_by_me": bool(r.retweeted_by_me),
            "user_nickname": r.user_nickname,
            "username": r.username,
            "retweeter_nickname": getattr(r, "retweeter_nickname", None),
            "retweeter_username": getattr(r, "retweeter_username", None),
        } for r in rows]

        has_more = page * per_page < total
        return {
            "posts": posts,
            "has_more": has_more,
            "total": total,
            "current_page": page,
            "next_page": page + 1 if has_more else None
        }
    except Exception as e:
        print('get_user_posts_feed error:', e)
        return jsonify({"error": str(e)}), 400