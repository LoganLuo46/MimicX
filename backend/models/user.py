from extensions import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)
    bio = db.Column(db.String(255), default='')
    profile_picture_url = db.Column(db.String(255), default='')
    nickname = db.Column(db.String(64), default='')

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "bio": self.bio,
            "profile_picture_url": self.profile_picture_url
        }
