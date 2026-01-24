"""Application configuration management."""
import os
from typing import Dict, Type


class BaseConfig:
    """Base configuration with default settings."""
    
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # JWT Configuration
    JWT_SECRET_KEY: str = os.environ.get("JWT_SECRET_KEY", "jwt-secret-key-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES: int = 3600  # 1 hour
    JWT_REFRESH_TOKEN_EXPIRES: int = 2592000  # 30 days
    JWT_TOKEN_LOCATION = ["headers", "cookies", "json", "query_string"]
    JWT_CSRF_CHECK_FORM: bool = False
    JWT_CSRF_IN_HEADERS: bool = False
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI: str = os.environ.get(
        "DATABASE_URL", 
        "sqlite:///ksef.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SQLALCHEMY_ECHO: bool = False
    
    # KSeF API Configuration
    KSEF_API_URL: str = os.environ.get("KSEF_API_URL", "https://ksef-test.mf.gov.pl/api")
    KSEF_API_TIMEOUT: int = 30
    
    # Logging
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    
    # Cache Configuration
    CACHE_TYPE: str = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT: int = 300


class DevelopmentConfig(BaseConfig):
    """Development environment configuration."""
    
    DEBUG: bool = True
    SQLALCHEMY_ECHO: bool = True
    LOG_LEVEL: str = "DEBUG"


class TestingConfig(BaseConfig):
    """Testing environment configuration."""
    
    TESTING: bool = True
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///:memory:"
    JWT_ACCESS_TOKEN_EXPIRES: int = 300  # 5 minutes for testing
    WTF_CSRF_ENABLED: bool = False
    JWT_CSRF_CHECK_FORM: bool = False
    JWT_CSRF_IN_HEADERS: bool = False


class ProductionConfig(BaseConfig):
    """Production environment configuration."""
    
    DEBUG: bool = False
    TESTING: bool = False
    
    # Override with secure values from environment
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "")
    JWT_SECRET_KEY: str = os.environ.get("JWT_SECRET_KEY", "")
    
    # Production database
    SQLALCHEMY_DATABASE_URI: str = os.environ.get("DATABASE_URL", "")
    
    # KSeF Production API
    KSEF_API_URL: str = os.environ.get("KSEF_API_URL", "https://ksef.mf.gov.pl/api")


config: Dict[str, Type[BaseConfig]] = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
