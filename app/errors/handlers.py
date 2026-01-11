"""Global error handlers for the application."""
from flask import Flask, jsonify
from marshmallow import ValidationError as MarshmallowValidationError
from werkzeug.exceptions import HTTPException

from app.errors import APIError


def register_error_handlers(app: Flask) -> None:
    """Register global error handlers for the application.
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(APIError)
    def handle_api_error(error: APIError):
        """Handle custom API errors."""
        app.logger.warning(f"API Error: {error.message}", extra={"details": error.details})
        return jsonify(error.to_dict()), error.status_code
    
    @app.errorhandler(MarshmallowValidationError)
    def handle_validation_error(error: MarshmallowValidationError):
        """Handle Marshmallow validation errors."""
        app.logger.warning(f"Validation Error: {error.messages}")
        return jsonify({
            "error": "validation_error",
            "message": "Input validation failed",
            "details": error.messages
        }), 422
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        """Handle Werkzeug HTTP exceptions."""
        return jsonify({
            "error": error.name.lower().replace(" ", "_"),
            "message": error.description
        }), error.code
    
    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        """Handle unexpected errors."""
        app.logger.exception(f"Unexpected error: {str(error)}")
        return jsonify({
            "error": "internal_error",
            "message": "An unexpected error occurred"
        }), 500
