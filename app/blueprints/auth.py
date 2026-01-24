"""Authentication blueprint with JWT support."""
from flask import Blueprint, request
from flask_restful import Api, Resource
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)

from app.schemas.auth import LoginSchema, TokenSchema, UserSchema
from app.errors import AuthenticationError, ValidationError
from app.utils.auth import verify_password, hash_password
from app.models.user import User
from app.extensions import db

auth_bp = Blueprint("auth", __name__)
api = Api(auth_bp)

# Schema instances
login_schema = LoginSchema()
token_schema = TokenSchema()
user_schema = UserSchema()


class Login(Resource):
    """User login endpoint."""
    
    def post(self):
        """Authenticate user and return JWT tokens.
        
        Returns:
            JSON response with access and refresh tokens
        """
        json_data = request.get_json()
        
        if not json_data:
            raise ValidationError("No input data provided")
        
        # Validate input
        data = login_schema.load(json_data)
        
        # Find user
        user = User.query.filter_by(email=data["email"]).first()
        
        if not user:
            raise AuthenticationError("Invalid email or password")
        
        if not verify_password(data["password"], user.password_hash):
            raise AuthenticationError("Invalid email or password")
        
        if not user.is_active:
            raise AuthenticationError("Account is deactivated")
        
        # Create tokens
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={"email": user.email}
        )
        refresh_token = create_refresh_token(identity=str(user.id))
        
        return token_schema.dump({
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer"
        }), 200


class Register(Resource):
    """User registration endpoint."""
    
    def post(self):
        """Register a new user.
        
        Returns:
            JSON response with created user data
        """
        json_data = request.get_json()
        
        if not json_data:
            raise ValidationError("No input data provided")
        
        # Validate input
        data = user_schema.load(json_data)
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=data["email"]).first()
        if existing_user:
            raise ValidationError("Email already registered")
        
        # Create new user
        user = User(
            email=data["email"],
            password_hash=hash_password(data["password"]),
            name=data.get("name", "")
        )
        
        db.session.add(user)
        db.session.commit()
        
        return user_schema.dump(user), 201


class Refresh(Resource):
    """Token refresh endpoint."""
    
    @jwt_required(refresh=True)
    def post(self):
        """Refresh access token using refresh token.
        
        Returns:
            JSON response with new access token
        """
        current_user_id = get_jwt_identity()
        
        access_token = create_access_token(identity=current_user_id)
        
        return {
            "access_token": access_token,
            "token_type": "Bearer"
        }, 200


class Profile(Resource):
    """User profile endpoint."""
    
    @jwt_required()
    def get(self):
        """Get current user profile.
        
        Returns:
            JSON response with user data
        """
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            raise AuthenticationError("User not found")
        
        return user_schema.dump(user), 200


api.add_resource(Login, "/login")
api.add_resource(Register, "/register")
api.add_resource(Refresh, "/refresh")
api.add_resource(Profile, "/profile")
