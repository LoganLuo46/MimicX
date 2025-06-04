# services/retweet_service.py
from models.retweet import Retweet
from models.post import Post
from extensions import db

def _ensure_post(post_id: int):
    post = Post.query.get(post_id)
    if not post:
        raise ValueError("Post not found.")

def _count(post_id: int) -> int:
    return Retweet.query.filter_by(post_id=post_id).count()

def add_retweet(user_id: int, post_id: int) -> int:
    _ensure_post(post_id)
    post = Post.query.get(post_id)
    if Retweet.query.filter_by(user_id=user_id, post_id=post_id).first():
        return _count(post_id)           # 已转发直接返回计数
    post.retweet_count += 1
    db.session.add(Retweet(user_id=user_id, post_id=post_id))
    db.session.commit()
    return _count(post_id)

def remove_retweet(user_id: int, post_id: int) -> int:
    post = Post.query.get(post_id)
    retweet = Retweet.query.filter_by(user_id=user_id, post_id=post_id).first()
    if not retweet:
        return _count(post_id)           # 未转发直接返回计数
    post.retweet_count = max(0, post.retweet_count - 1)  # ⭐ 减计数
    db.session.delete(retweet)
    db.session.commit()
    return _count(post_id)

def get_retweet_count(post_id: int) -> int:
    _ensure_post(post_id)
    return _count(post_id)

