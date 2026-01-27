"""
User repository for user data operations.
"""

import logging
from typing import Dict, Optional, List
from datetime import datetime

from app.repositories.firestore_repo import FirestoreRepository

logger = logging.getLogger(__name__)


class UserRepository:
    """
    Repository responsible for user-specific database operations.
    """

    COLLECTION_NAME = "users"

    def __init__(self):
        logger.info("Initializing User repository")
        self.firestore_repo = FirestoreRepository()

    async def create_user(self, user_data: Dict) -> str:
        """
        Create a new user document.
        """
        payload = {
            **user_data,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "is_active": True,
        }

        logger.info("Creating user")
        return await self.firestore_repo.create(self.COLLECTION_NAME, payload)

    async def get_user(self, user_id: str) -> Optional[Dict]:
        """
        Get user by ID.
        """
        logger.info(f"Getting user {user_id}")
        user = await self.firestore_repo.read(self.COLLECTION_NAME, user_id)
        if user:
            user["id"] = user_id
        return user

    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """
        Get user by email address.
        """
        logger.info(f"Getting user by email {email}")

        users = await self.firestore_repo.list(self.COLLECTION_NAME)
        for user in users:
            if user.get("email") == email:
                return user
        return None

    async def update_user(self, user_id: str, user_data: Dict) -> bool:
        """
        Update user data.
        """
        payload = {
            **user_data,
            "updated_at": datetime.utcnow(),
        }

        logger.info(f"Updating user {user_id}")
        return await self.firestore_repo.update(
            self.COLLECTION_NAME,
            user_id,
            payload,
        )

    async def delete_user(self, user_id: str) -> bool:
        """
        Delete a user by ID.
        """
        logger.info(f"Deleting user {user_id}")
        return await self.firestore_repo.delete(self.COLLECTION_NAME, user_id)

    async def list_users(self) -> List[Dict]:
        """
        List all users.
        """
        logger.info("Listing all users")
        return await self.firestore_repo.list(self.COLLECTION_NAME)
