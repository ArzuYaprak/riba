"""
Chat (Text Event) repository for Firestore operations.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from app.repositories.firestore_repo import FirestoreRepository

logger = logging.getLogger(__name__)


class ChatRepository:
    """
    Repository responsible for chat / text event operations.
    """

    COLLECTION_NAME = "text_events"

    def __init__(self):
        logger.info("Initializing Chat repository")
        self.firestore_repo = FirestoreRepository()

    async def create_text_event(self, data: Dict) -> str:
        """
        Create a new text event record.
        """
        payload = {
            **data,
            "created_at": data.get("created_at", datetime.utcnow()),
        }

        logger.info("Creating text event")
        return await self.firestore_repo.create(self.COLLECTION_NAME, payload)

    async def get_text_event(self, event_id: str) -> Optional[Dict]:
        """
        Get a single text event by ID.
        """
        logger.info(f"Getting text event {event_id}")
        event = await self.firestore_repo.read(self.COLLECTION_NAME, event_id)
        if event:
            event["id"] = event_id
        return event

    async def list_by_student(self, student_id: str) -> List[Dict]:
        """
        List all text events for a given student.
        """
        logger.info(f"Listing text events for student {student_id}")

        events = await self.firestore_repo.list(self.COLLECTION_NAME)
        return [
            event
            for event in events
            if event.get("student_id") == student_id
        ]

    async def get_latest_by_student(self, student_id: str) -> Optional[Dict]:
        """
        Get the latest text event for a student.
        """
        logger.info(f"Getting latest text event for student {student_id}")

        events = await self.list_by_student(student_id)
        if not events:
            return None

        events.sort(
            key=lambda e: e.get("created_at", datetime.min),
            reverse=True,
        )
        return events[0]

    async def delete_text_event(self, event_id: str) -> bool:
        """
        Delete a text event by ID.
        """
        logger.info(f"Deleting text event {event_id}")
        return await self.firestore_repo.delete(
            self.COLLECTION_NAME,
            event_id,
        )
