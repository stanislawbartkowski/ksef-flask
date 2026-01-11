"""Authentication schemas for request/response serialization."""
from marshmallow import Schema, fields, validate, post_load


class LoginSchema(Schema):
    """Schema for login request validation."""
    
    email = fields.Email(required=True, load_only=True)
    password = fields.Str(
        required=True, 
        load_only=True,
        validate=validate.Length(min=6, max=128)
    )


class TokenSchema(Schema):
    """Schema for JWT token response."""
    
    access_token = fields.Str(dump_only=True)
    refresh_token = fields.Str(dump_only=True)
    token_type = fields.Str(dump_only=True, load_default="Bearer")


class UserSchema(Schema):
    """Schema for user serialization/deserialization."""
    
    id = fields.Int(dump_only=True)
    email = fields.Email(required=True)
    password = fields.Str(
        load_only=True,
        required=True,
        validate=validate.Length(min=6, max=128)
    )
    name = fields.Str(validate=validate.Length(max=255))
    is_active = fields.Bool(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
