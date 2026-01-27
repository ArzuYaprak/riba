"""
Firebase client for Firebase / Firestore integration.
"""

import logging
from typing import Optional

import firebase_admin
from firebase_admin import credentials, firestore, auth

from app.core.config import settings

logger = logging.getLogger(__name__)


class FirebaseClient:
    """
    Singleton-style Firebase client.
    Responsible only for initializing Firebase Admin SDK
    and providing Firestore and Auth clients.
    """

    _app: Optional[firebase_admin.App] = None
    _firestore_client: Optional[firestore.Client] = None

    def initialize(self) -> None:
        """
        Initialize Firebase Admin SDK if not already initialized.
        """
        if FirebaseClient._app:
            return

        logger.info("Initializing Firebase Admin SDK")

        # Uses GOOGLE_APPLICATION_CREDENTIALS from environment
        cred = credentials.ApplicationDefault()
        FirebaseClient._app = firebase_admin.initialize_app(
            cred,
            {
                "projectId": settings.firebase_project_id,
            },
        )

        FirebaseClient._firestore_client = firestore.client()

        logger.info("Firebase initialized successfully")

    @property
    def db(self) -> firestore.Client:
        """
        Get Firestore client.
        """
        if not FirebaseClient._firestore_client:
            self.initialize()
        return FirebaseClient._firestore_client

    def verify_token(self, token: str) -> dict:
        """
        Verify Firebase ID token.
        """
        try:
            decoded = auth.verify_id_token(token)
            return decoded
        except Exception as exc:
            logger.warning(f"Token verification failed: {exc}")
            raise

    def create_user(self, email: str, password: str) -> dict:
        """
        Create a Firebase Auth user.
        """
        user = auth.create_user(email=email, password=password)
        return {
            "uid": user.uid,
            "email": user.email,
        }


# Global instance used across the app
firebase_client = FirebaseClient()
