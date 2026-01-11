"""Flask extensions initialization."""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_jwt_extended import JWTManager
from flask_caching import Cache

# Initialize extensions without app context
db = SQLAlchemy()
ma = Marshmallow()
jwt = JWTManager()
cache = Cache()


def init_extensions(app: Flask) -> None:
    """Initialize all Flask extensions with the application.
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    ma.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Setup JWT callbacks
    _setup_jwt_callbacks(app)


def _setup_jwt_callbacks(app: Flask) -> None:
    """Setup JWT error handlers and callbacks.
    
    Args:
        app: Flask application instance
    """
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return {
            "error": "token_expired",
            "message": "The access token has expired"
        }, 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return {
            "error": "invalid_token",
            "message": "Token verification failed"
        }, 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return {
            "error": "authorization_required",
            "message": "Access token is missing"
        }, 401
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return {
            "error": "token_revoked",
            "message": "The token has been revoked"
        }, 401
