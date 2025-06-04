from extensions import db
from datetime import datetime, timezone

class Post(db.Model):
    __tablename__ = 'posts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    content = db.Column(db.String(280), nullable=False) 
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)  # ✅ 更现代写法，防止deprecation
    user = db.relationship('User', backref=db.backref('posts', lazy=True))
    like_count = db.Column(db.Integer, default=0)
    retweet_count = db.Column(db.Integer, default=0)
    def to_dict(self, liked_by_me = False, retweeted_by_me = False):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "like_count": self.like_count,
            "liked_by_me": liked_by_me,
            "retweet_count": self.retweet_count,
            "retweeted_by_me": retweeted_by_me
        }
