from models.like import Like
from models.post import Post
from extensions import db

def add_like(user_id: int, post_id: int) -> int:
    post = Post.query.get(post_id)
    if not post:
        raise ValueError("Post not found")
    if Like.query.filter_by(user_id=user_id, post_id=post_id).first():
        return post.like_count                # 已点过赞

    db.session.add(Like(user_id=user_id, post_id=post_id))
    post.like_count += 1                      # ⭐ 增加计数
    db.session.commit()
    return post.like_count

def remove_like(user_id: int, post_id: int) -> int:
    like = Like.query.filter_by(user_id=user_id, post_id=post_id).first()
    post = Post.query.get(post_id)
    if not like or not post:
        raise ValueError("Not liked")
    db.session.delete(like)
    post.like_count = max(0, post.like_count - 1)  # ⭐ 减计数
    db.session.commit()
    return post.like_count

# services/like_service.py
def get_like_count(post_id: int) -> int:
    from models.like import Like
    return Like.query.filter_by(post_id=post_id).count()

