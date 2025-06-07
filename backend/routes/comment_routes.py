from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Comment, Post, User

comment_routes = Blueprint("comment", __name__)

@comment_routes.route("/posts/<int:post_id>/comments", methods=["GET"])
@jwt_required()
def get_comments(post_id):
    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": "Post not found"}), 404

    comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.asc()).all()
    return jsonify([
        {
            "id": c.id,
            "user_id": c.user_id,
            "post_id": c.post_id,
            "content": c.content,
            "timestamp": c.created_at.isoformat(),
            "username": User.query.get(c.user_id).username,
            "user_nickname": User.query.get(c.user_id).nickname
        }
        for c in comments
    ])

@comment_routes.route("/posts/<int:post_id>/comments", methods=["POST"])
@jwt_required()
def post_comment(post_id):
    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": "Post not found"}), 404

    user_id = get_jwt_identity()
    data = request.get_json()
    content = data.get("content", "").strip()

    if not content:
        return jsonify({"error": "Content is required"}), 400

    comment = Comment(user_id=user_id, post_id=post_id, content=content)
    db.session.add(comment)
    db.session.commit()

    user = User.query.get(user_id)
    return jsonify({
        "id": comment.id,
        "user_id": comment.user_id,
        "post_id": comment.post_id,
        "content": comment.content,
        "timestamp": comment.created_at.isoformat(),
        "username": user.username,
        "user_nickname": user.nickname
    }), 201
