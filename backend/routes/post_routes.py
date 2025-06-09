# routes/post_routes.py
from flask import Blueprint, request, jsonify, session
from services.post_service import create_post, delete_post_by_id, get_posts_feed, refresh_posts_feed, get_post_by_id, get_user_posts_feed
from utils.auth_middleware import login_required
import logging

logger = logging.getLogger(__name__)

post_routes = Blueprint('post', __name__)

@post_routes.route('/tweet', methods=['POST'])
@login_required
def post_tweet(user_id):  
    data = request.get_json()
    content = data.get('content')
    try:
        post = create_post(user_id, content)
        # Ensure post has an id field
        if isinstance(post, dict) and 'id' not in post:
            post['id'] = post.get('post_id')
        return jsonify({"message": "Post created successfully", "post": post}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@post_routes.route('/tweet/<int:tweet_id>', methods=['DELETE'])
@login_required
def delete_tweet(user_id, tweet_id):
    """Delete a tweet"""
    try:
        # Convert IDs to integers
        user_id = int(user_id)
        tweet_id = int(tweet_id)
        
        deleted = delete_post_by_id(user_id, tweet_id)
        if deleted:
            return jsonify({"message": "Tweet deleted successfully."}), 200
        return jsonify({"error": "Tweet not found or not authorized to delete."}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@post_routes.route('/feed', methods=['GET'])
@login_required
def get_feed(user_id):
    """
    Get tweet feed from followed users, with pagination support
    """
    try:
        page = request.args.get('page', 1, type=int)
        # Handle invalid page numbers by defaulting to page 1
        if page < 1:
            page = 1
            
        feed_data = get_posts_feed(user_id, page=page)
        
        # Store current page in session for refresh
        session['current_feed_page'] = page
        
        if not feed_data["posts"] and page > 1:
            return jsonify({"message": "No posts found for this page"}), 204
            
        return jsonify(feed_data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@post_routes.route('/feed/refresh', methods=['GET'])
@login_required
def refresh_feed(user_id):
    try:
        current_page = session.get('current_feed_page', 1)
        next_page = current_page + 1

        feed_data = refresh_posts_feed(user_id, next_page)

        if feed_data is None:
            return jsonify({"message": "No more posts available"}), 204

        session['current_feed_page'] = next_page
        return jsonify(feed_data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@post_routes.route('/tweet/<int:tweet_id>', methods=['GET'])
@login_required
def get_tweet(user_id, tweet_id):
    """Get a single tweet by ID"""
    try:
        logger.info(f"Getting tweet {tweet_id} for user {user_id}")
        post = get_post_by_id(tweet_id, user_id)
        if not post:
            logger.warning(f"Tweet {tweet_id} not found")
            return jsonify({"error": "Tweet not found"}), 404
        logger.info(f"Successfully retrieved tweet {tweet_id}")
        return jsonify(post), 200
    except Exception as e:
        logger.error(f"Error getting tweet {tweet_id}: {str(e)}")
        return jsonify({"error": str(e)}), 400

@post_routes.route('/user/<int:target_user_id>/tweets', methods=['GET'])
@login_required
def get_user_tweets(user_id, target_user_id):
    """Get all tweets and retweets for a specific user's profile"""
    try:
        page = request.args.get('page', 1, type=int)
        if page < 1:
            page = 1
            
        feed_data = get_user_posts_feed(user_id, target_user_id, page=page)
        
        if not feed_data["posts"] and page > 1:
            return jsonify({"message": "No posts found for this page"}), 204
            
        return jsonify(feed_data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

