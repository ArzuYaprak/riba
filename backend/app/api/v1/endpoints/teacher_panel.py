"""
Teacher panel endpoints.
"""

from fastapi import APIRouter, status
from datetime import datetime
from typing import Dict, List

from app.repositories.user_repo import UserRepository
from app.repositories.chat_repo import ChatRepository
from app.repositories.observation_repo import ObservationRepository
from app.services.risk_scoring_service import RiskScoringService

router = APIRouter()

user_repo = UserRepository()
chat_repo = ChatRepository()
observation_repo = ObservationRepository()
risk_service = RiskScoringService()


def _select_latest_event(chat_event: Dict, obs_event: Dict) -> Dict:
    """
    Select the latest event between chat and observation.
    """
    if not chat_event:
        return obs_event
    if not obs_event:
        return chat_event

    chat_time = chat_event.get("created_at", datetime.min)
    obs_time = obs_event.get("created_at", datetime.min)

    return chat_event if chat_time >= obs_time else obs_event


@router.get(
    "/dashboard",
    status_code=status.HTTP_200_OK,
)
async def get_dashboard():
    """
    Get teacher dashboard summary from Firestore data.
    """

    users = await user_repo.list_users()

    high_risk = 0
    medium_risk = 0

    for user in users:
        if user.get("role") != "student":
            continue

        student_id = user.get("id")
        chat_event = await chat_repo.get_latest_by_student(student_id)
        obs_event = await observation_repo.get_latest_by_student(student_id)

        latest = _select_latest_event(chat_event, obs_event)
        if not latest:
            continue

        if latest.get("risk_level") == "high":
            high_risk += 1
        elif latest.get("risk_level") == "medium":
            medium_risk += 1

    return {
        "total_students": len([u for u in users if u.get("role") == "student"]),
        "high_risk_count": high_risk,
        "medium_risk_count": medium_risk,
        "active_alerts": high_risk,
    }


@router.get(
    "/students",
    status_code=status.HTTP_200_OK,
)
async def get_students():
    """
    Get students list with latest risk information.
    """

    users = await user_repo.list_users()
    result: List[Dict] = []

    for user in users:
        if user.get("role") != "student":
            continue

        student_id = user.get("id")

        chat_event = await chat_repo.get_latest_by_student(student_id)
        obs_event = await observation_repo.get_latest_by_student(student_id)

        latest = _select_latest_event(chat_event, obs_event)
        if not latest:
            continue

        result.append(
            {
                "student_id": student_id,
                "risk_score": latest.get("risk_score"),
                "risk_level": latest.get("risk_level"),
                "last_updated": latest.get("created_at"),
            }
        )

    return result


@router.get(
    "/students/{student_id}",
    status_code=status.HTTP_200_OK,
)
async def get_student_detail(student_id: str):
    """
    Get detailed risk information for a student.
    """

    chat_event = await chat_repo.get_latest_by_student(student_id)
    obs_event = await observation_repo.get_latest_by_student(student_id)

    latest = _select_latest_event(chat_event, obs_event)

    return {
        "student_id": student_id,
        "latest_risk": latest,
        "has_chat_data": chat_event is not None,
        "has_observation_data": obs_event is not None,
    }


@router.post(
    "/alerts",
    status_code=status.HTTP_201_CREATED,
)
async def create_manual_alert(student_id: str, reason: str):
    """
    Create a manual alert for a student (teacher initiated).
    """

    # Manuel alert, risk seviyesi zorla high olarak işaretlenir
    return {
        "alert_id": "manual_alert_123",
        "student_id": student_id,
        "risk_level": "high",
        "reason": reason,
        "created_at": datetime.utcnow(),
    }
