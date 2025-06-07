from flask import Flask, jsonify
from flask_cors import CORS
from config import SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS, JWT_SECRET_KEY, SECRET_KEY
from extensions import db, jwt, migrate
from routes.auth_routes import auth_routes
from routes.user_routes import user_routes 
from routes.block_routes import block_routes
from routes.post_routes import post_routes
from routes.comment_routes import comment_routes
from routes.follow_routes import follow_bp
from flask_jwt_extended import JWTManager
from routes.like_routes import like_routes
from datetime import timedelta
from utils.error_handlers import register_error_handlers
from routes.retweet_routes import retweet_routes
import models

def create_app():
    app = Flask(__name__)
    CORS(app, 
         resources={r"/*": {
             "origins": ["http://localhost:3000"],
             "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
             "allow_headers": ["Content-Type", "Authorization"],
             "expose_headers": ["Content-Type", "Authorization"],
             "supports_credentials": True
         }},
         automatic_options=True)
    
    app.config["SQLALCHEMY_DATABASE_URI"] = SQLALCHEMY_DATABASE_URI
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = SQLALCHEMY_TRACK_MODIFICATIONS
    app.config["JWT_SECRET_KEY"] = JWT_SECRET_KEY
    app.config["SECRET_KEY"] = SECRET_KEY  # Added for Flask session management
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)  # Token expires in 1 hour
    
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    
    register_error_handlers(app, jwt)
    
    # Register blueprints with URL prefixes
    app.register_blueprint(auth_routes)  # No prefix for /login, /register, /logout
    app.register_blueprint(user_routes, url_prefix='/users')  # /users/search, /users/profile
    app.register_blueprint(block_routes, url_prefix='/block')
    app.register_blueprint(post_routes, url_prefix='')  # No prefix for /tweet, /feed
    app.register_blueprint(follow_bp)  # No prefix for /follow, /unfollow, /following
    app.register_blueprint(like_routes)  # No prefix for /like
    app.register_blueprint(retweet_routes)  # No prefix for /retweet
    app.register_blueprint(comment_routes, url_prefix='')  # No prefix for /posts/:id/comments

    @app.route("/")
    def index():
        return {"status": "ok"}, 200

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=True)
