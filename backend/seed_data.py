from flask import Flask
from extensions import db, migrate
from sqlalchemy.exc import IntegrityError
import random
from faker import Faker
from datetime import datetime, timezone

# Import models after db initialization
from models.user import User
from models.post import Post
from models.follow import Follow
from models.block import Block
from models.like import Like
from models.retweet import Retweet
from models.comment import Comment

app = Flask(__name__)
app.config.from_object('config')

# Initialize extensions
db.init_app(app)
migrate.init_app(app, db)

faker = Faker()

with app.app_context():
    # create users
    users = []
    for _ in range(25):
        user = User(
            username=faker.user_name(),
            password_hash="hashedpassword",  # fake hash
            bio=faker.sentence(),
            profile_picture_url=faker.image_url()
        )
        db.session.add(user)
        users.append(user)
    db.session.commit()
    
    # create posts
    posts = []
    for _ in range(200):
        post = Post(
            user_id=random.choice(users).id,
            content=faker.text(max_nb_chars=140)
        )
        db.session.add(post)
        posts.append(post)
    db.session.commit()

    # random follow
    for _ in range(50):
        f1, f2 = random.sample(users, 2)
        if f1.id == f2.id:
            continue

        follow = Follow(
            follower_id=f1.id, 
            followed_id=f2.id, 
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(follow)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()

    # random block
    for _ in range(30):
        u1, u2 = random.sample(users, 2)
        if u1.id == u2.id:
            continue

        block = Block(
            blocker_id=u1.id,
            blocked_id=u2.id,
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(block)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()

    # random like
    for _ in range(100):
        like = Like(
            user_id=random.choice(users).id,
            post_id=random.choice(posts).id,
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(like)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()

    # random retweet
    for _ in range(50):
        retweet = Retweet(
            user_id=random.choice(users).id,
            post_id=random.choice(posts).id,
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(retweet)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()

    # random comments
    for _ in range(100):
        comment = Comment(
            user_id=random.choice(users).id,
            post_id=random.choice(posts).id,
            content=faker.text(max_nb_chars=140),
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(comment)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()

    print("✅ Seed data inserted successfully!")
