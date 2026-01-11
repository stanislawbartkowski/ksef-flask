"""Custom error types and error factories."""
from typing import Optional, Dict, Any


class APIError(Exception):
    """Base API error class."""
    
    def __init__(
        self, 
        message: str, 
        status_code: int = 400,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or "api_error"
        self.details = details or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary representation."""
        return {
            "error": self.error_code,
            "message": self.message,
            "details": self.details
        }


class ValidationError(APIError):
    """Validation error for invalid input data."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=422,
            error_code="validation_error",
            details=details
        )


class NotFoundError(APIError):
    """Resource not found error."""
    
    def __init__(self, resource: str, identifier: Any):
        super().__init__(
            message=f"{resource} with id '{identifier}' not found",
            status_code=404,
            error_code="not_found",
            details={"resource": resource, "identifier": str(identifier)}
        )


class AuthenticationError(APIError):
    """Authentication error for invalid credentials."""
    
    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(
            message=message,
            status_code=401,
            error_code="authentication_error"
        )


class AuthorizationError(APIError):
    """Authorization error for insufficient permissions."""
    
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(
            message=message,
            status_code=403,
            error_code="authorization_error"
        )


class KSeFError(APIError):
    """KSeF API specific error."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=502,
            error_code="ksef_error",
            details=details
        )
