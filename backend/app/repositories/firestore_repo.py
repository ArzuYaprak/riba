"""
Firestore repository for database operations.
"""

import logging
from typing import Any, Dict, List, Optional

from app.integrations.firebase_client import firebase_client

logger = logging.getLogger(__name__)


class FirestoreRepository:
    """
    Generic Firestore repository for CRUD operations.
    """

    def __init__(self):
        logger.info("Initializing Firestore repository")
        self.db = firebase_client.db

    async def create(self, collection: str, data: Dict[str, Any]) -> str:
        """
        Create a new document in a collection.
        Returns the generated document ID.
        """
        try:
            doc_ref = self.db.collection(collection).document()
            doc_ref.set(data)
            logger.info(f"Document created in {collection} with ID {doc_ref.id}")
            return doc_ref.id
        except Exception as exc:
            logger.error(f"Failed to create document in {collection}: {exc}")
            raise

    async def read(self, collection: str, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Read a document by ID.
        Returns None if document does not exist.
        """
        try:
            doc_ref = self.db.collection(collection).document(doc_id)
            snapshot = doc_ref.get()
            if not snapshot.exists:
                return None
            return snapshot.to_dict()
        except Exception as exc:
            logger.error(f"Failed to read document {doc_id} from {collection}: {exc}")
            raise

    async def update(
        self,
        collection: str,
        doc_id: str,
        data: Dict[str, Any],
    ) -> bool:
        """
        Update an existing document.
        """
        try:
            doc_ref = self.db.collection(collection).document(doc_id)
            doc_ref.update(data)
            logger.info(f"Document {doc_id} updated in {collection}")
            return True
        except Exception as exc:
            logger.error(f"Failed to update document {doc_id} in {collection}: {exc}")
            raise

    async def delete(self, collection: str, doc_id: str) -> bool:
        """
        Delete a document by ID.
        """
        try:
            doc_ref = self.db.collection(collection).document(doc_id)
            doc_ref.delete()
            logger.info(f"Document {doc_id} deleted from {collection}")
            return True
        except Exception as exc:
            logger.error(f"Failed to delete document {doc_id} from {collection}: {exc}")
            raise

    async def list(self, collection: str) -> List[Dict[str, Any]]:
        """
        List all documents in a collection.
        """
        try:
            docs = self.db.collection(collection).stream()
            results: List[Dict[str, Any]] = []
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                results.append(data)
            return results
        except Exception as exc:
            logger.error(f"Failed to list documents from {collection}: {exc}")
            raise
