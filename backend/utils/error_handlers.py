from flask import jsonify

def register_error_handlers(app, jwt):
    """
    Register all error handlers for the application.
    """
    @app.errorhandler(401)
    def unauthorized_error(error):
        return jsonify({"error": "Unauthorized access"}), 401
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        return jsonify({"error": "Token has expired"}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({"error": "Invalid token"}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({"error": "Authentication token is missing"}), 401 