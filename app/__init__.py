"""Flask application factory."""
from flask import Flask

from app.config import config
from app.extensions import init_extensions
from app.errors.handlers import register_error_handlers


def create_app(config_name: str = "development") -> Flask:
    """Create and configure the Flask application.
    
    Args:
        config_name: Configuration environment name (development, testing, production)
    
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    init_extensions(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register blueprints
    _register_blueprints(app)
    
    # Log application startup
    app.logger.info(f"Application started in {config_name} mode")
    
    return app


def _register_blueprints(app: Flask) -> None:
    """Register all application blueprints.
    
    Args:
        app: Flask application instance
    """
    from app.blueprints.health import health_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.invoices import invoices_bp
    
    app.register_blueprint(health_bp, url_prefix="/api/health")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(invoices_bp, url_prefix="/api/invoices")
