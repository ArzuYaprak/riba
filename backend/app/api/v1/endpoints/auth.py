"""
Authentication endpoints.
"""

from fastapi import APIRouter, HTTPException, status, Header
from typing import Optional

from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserInfoResponse,
)

from app.integrations.firebase_client import firebase_client
from app.repositories.user_repo import UserRepository

router = APIRouter()

user_repo = UserRepository()


@router.post(
    "/register",
    response_model=UserInfoResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(payload: RegisterRequest):
    """
    Register a new user using Firebase Auth
    and store user profile in Firestore.
    """

    try:
        # 1️⃣ Create user in Firebase Auth
        firebase_user = firebase_client.create_user(
            email=payload.email,
            password=payload.password,
        )

        # 2️⃣ Store user profile in Firestore
        await user_repo.create_user(
            {
                "email": payload.email,
                "role": payload.role,
                "firebase_uid": firebase_user["uid"],
            }
        )

        return UserInfoResponse(
            user_id=firebase_user["uid"],
            email=payload.email,
            role=payload.role,
            is_active=True,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
async def login(payload: LoginRequest):
    """
    Login endpoint.

    NOTE:
    Firebase password verification is normally done
    on the frontend using Firebase SDK.
    Backend trusts the ID token.
    """

    # 🔐 In real Firebase flow:
    # Frontend sends Firebase ID token instead of password.
    # For MVP, we simulate a token-based login.

    user = await user_repo.get_user_by_email(payload.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    return TokenResponse(
        access_token="firebase-id-token",
        token_type="bearer",
        role=user.get("role"),
        user_id=user.get("firebase_uid"),
    )


@router.get(
    "/me",
    response_model=UserInfoResponse,
    status_code=status.HTTP_200_OK,
)
async def get_current_user(
    authorization: Optional[str] = Header(None),
):
    """
    Get current authenticated user from Firebase token.
    """

    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing",
        )

    token = authorization.replace("Bearer ", "")

    try:
        decoded = firebase_client.verify_token(token)
        firebase_uid = decoded.get("uid")

        user = await user_repo.get_user(firebase_uid)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return UserInfoResponse(
            user_id=firebase_uid,
            email=user.get("email"),
            role=user.get("role"),
            is_active=user.get("is_active", True),
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
