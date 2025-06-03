from models.retweet import Retweet
from models.post import Post
from extensions import db

def retweet_post(user_id, post_id):
    post = Post.query.get(post_id)
    if not post:
        raise ValueError("Post not found.")

    existing_retweet = Retweet.query.filter_by(user_id=user_id, post_id=post_id).first()
    if existing_retweet:
        raise ValueError("Already retweeted this post.")

    retweet = Retweet(user_id=user_id, post_id=post_id)
    db.session.add(retweet)
    db.session.commit()

def unretweet_post(user_id, post_id):
    retweet = Retweet.query.filter_by(user_id=user_id, post_id=post_id).first()
    if not retweet:
        raise ValueError("You haven't retweeted this post.")

    db.session.delete(retweet)
    db.session.commit()
