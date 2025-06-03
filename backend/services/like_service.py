# services/like_service.py
from models.like import Like
from models.post import Post
from extensions import db

def like_post(user_id, post_id):
    """
    点赞一条推文
    """
    post = Post.query.get(post_id)
    if not post:
        raise ValueError("Post not found.")

    # 检查是否已经点赞过
    existing_like = Like.query.filter_by(user_id=user_id, post_id=post_id).first()
    if existing_like:
        raise ValueError("Already liked this post.")

    like = Like(user_id=user_id, post_id=post_id)
    db.session.add(like)
    db.session.commit()
    return True

def unlike_post(user_id, post_id):
    """
    取消点赞
    """
    like = Like.query.filter_by(user_id=user_id, post_id=post_id).first()
    if not like:
        raise ValueError("You haven't liked this post.")

    db.session.delete(like)
    db.session.commit()
    return True
