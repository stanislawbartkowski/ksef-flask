"""Health check blueprint for monitoring."""
from flask import Blueprint, jsonify
from flask_restful import Api, Resource

health_bp = Blueprint("health", __name__)
api = Api(health_bp)


class HealthCheck(Resource):
    """Health check endpoint for monitoring and load balancers."""
    
    def get(self):
        """Return application health status.
        
        Returns:
            JSON response with health status
        """
        return {
            "status": "healthy",
            "service": "ksef-flask",
            "version": "1.0.0"
        }, 200


class ReadinessCheck(Resource):
    """Readiness check for Kubernetes-style deployments."""
    
    def get(self):
        """Check if application is ready to accept traffic.
        
        Returns:
            JSON response with readiness status
        """
        # Add database connectivity check here if needed
        is_ready = True
        
        if not is_ready:
            return {"status": "not_ready"}, 503
        
        return {"status": "ready"}, 200


api.add_resource(HealthCheck, "/")
api.add_resource(ReadinessCheck, "/ready")
