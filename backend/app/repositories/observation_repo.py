"""
Observation repository for Firestore operations.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from app.repositories.firestore_repo import FirestoreRepository

logger = logging.getLogger(__name__)


class ObservationRepository:
    """
    Repository responsible for teacher observation operations.
    """

    COLLECTION_NAME = "observations"

    def __init__(self):
        logger.info("Initializing Observation repository")
        self.firestore_repo = FirestoreRepository()

    async def create_observation(self, data: Dict) -> str:
        """
        Create a new observation record.
        """
        payload = {
            **data,
            "created_at": data.get("created_at", datetime.utcnow()),
        }

        logger.info("Creating observation")
        return await self.firestore_repo.create(self.COLLECTION_NAME, payload)

    async def get_observation(self, observation_id: str) -> Optional[Dict]:
        """
        Get observation by ID.
        """
        logger.info(f"Getting observation {observation_id}")
        observation = await self.firestore_repo.read(
            self.COLLECTION_NAME,
            observation_id,
        )
        if observation:
            observation["id"] = observation_id
        return observation

    async def list_by_student(self, student_id: str) -> List[Dict]:
        """
        List all observations for a given student.
        """
        logger.info(f"Listing observations for student {student_id}")

        observations = await self.firestore_repo.list(self.COLLECTION_NAME)
        return [
            obs
            for obs in observations
            if obs.get("student_id") == student_id
        ]

    async def get_latest_by_student(self, student_id: str) -> Optional[Dict]:
        """
        Get the latest observation for a student.
        """
        logger.info(f"Getting latest observation for student {student_id}")

        observations = await self.list_by_student(student_id)
        if not observations:
            return None

        observations.sort(
            key=lambda o: o.get("created_at", datetime.min),
            reverse=True,
        )
        return observations[0]

    async def delete_observation(self, observation_id: str) -> bool:
        """
        Delete an observation by ID.
        """
        logger.info(f"Deleting observation {observation_id}")
        return await self.firestore_repo.delete(
            self.COLLECTION_NAME,
            observation_id,
        )
