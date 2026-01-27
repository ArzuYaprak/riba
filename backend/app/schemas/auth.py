"""
Authentication and authorization schemas.

This module defines request/response models related to
authentication, roles, and tokens.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Literal, Optional


# -------------------------
# Common Types
# -------------------------

RoleType = Literal["student", "teacher", "parent"]


# -------------------------
# Requests
# -------------------------

class LoginRequest(BaseModel):
    """
    Login request payload.
    """
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="User password")


class RegisterRequest(BaseModel):
    """
    Register request payload.
    """
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="User password")
    role: RoleType = Field(..., description="User role (student, teacher, parent)")


# -------------------------
# Responses
# -------------------------

class TokenResponse(BaseModel):
    """
    Authentication token response.
    """
    access_token: str = Field(..., description="JWT or Firebase access token")
    token_type: str = Field(default="bearer", description="Token type")
    role: RoleType = Field(..., description="User role")
    user_id: str = Field(..., description="Authenticated user ID")


class UserInfoResponse(BaseModel):
    """
    Basic authenticated user information.
    """
    user_id: str = Field(..., description="User ID")
    email: EmailStr = Field(..., description="User email")
    role: RoleType = Field(..., description="User role")
    is_active: bool = Field(default=True, description="Is user active")


# -------------------------
# Token Validation
# -------------------------

class TokenPayload(BaseModel):
    """
    Token payload after decoding / verification.
    """
    user_id: str
    role: RoleType
    exp: Optional[int] = Field(
        default=None,
        description="Token expiration timestamp (unix)"
    )
