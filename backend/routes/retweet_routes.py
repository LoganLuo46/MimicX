from models.retweet import Retweet
from models.post import Post
from extensions import db
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.retweet_service import retweet_post, unretweet_post
from utils.auth_middleware import login_required

retweet_routes = Blueprint('retweet_routes', __name__)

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

@retweet_routes.route('/retweet/<int:post_id>', methods=['POST'])
@login_required
def retweet(user_id, post_id):
    try:
        retweet_post(user_id, post_id)
        return jsonify({"message": "Post retweeted successfully"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@retweet_routes.route('/unretweet/<int:post_id>', methods=['POST'])
@login_required
def unretweet(user_id, post_id):
    try:
        unretweet_post(user_id, post_id)
        return jsonify({"message": "Post unretweeted successfully"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
