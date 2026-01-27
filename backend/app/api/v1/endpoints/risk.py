"""
Risk assessment endpoints.
"""

from fastapi import APIRouter, status
from datetime import datetime
from typing import List

from app.schemas.risk import (
    RiskAssessment,
    RiskAssessmentResponse,
    RiskTrend,
    RiskTrendPoint,
    HighRiskAlert,
)

from app.repositories.chat_repo import ChatRepository
from app.repositories.observation_repo import ObservationRepository

router = APIRouter()

chat_repo = ChatRepository()
observation_repo = ObservationRepository()


def _select_latest_event(chat_event: dict, obs_event: dict) -> dict:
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
    "/latest/{student_id}",
    response_model=RiskAssessmentResponse,
    status_code=status.HTTP_200_OK,
)
async def get_latest_risk(student_id: str):
    """
    Get latest risk assessment for a student from Firestore.
    """

    chat_event = await chat_repo.get_latest_by_student(student_id)
    obs_event = await observation_repo.get_latest_by_student(student_id)

    latest = _select_latest_event(chat_event, obs_event)
    if not latest:
        return RiskAssessmentResponse(
            event_id="none",
            student_id=student_id,
            assessment=RiskAssessment(
                risk_score=0.0,
                risk_level="low",
                categories=[],
                explanations=[],
            ),
            created_at=datetime.utcnow(),
        )

    assessment = RiskAssessment(
        risk_score=latest.get("risk_score"),
        risk_level=latest.get("risk_level"),
        categories=[],
        explanations=[],
    )

    return RiskAssessmentResponse(
        event_id=latest.get("id", "unknown"),
        student_id=student_id,
        assessment=assessment,
        created_at=latest.get("created_at"),
    )


@router.get(
    "/trend/{student_id}",
    response_model=RiskTrend,
    status_code=status.HTTP_200_OK,
)
async def get_risk_trend(student_id: str):
    """
    Get risk trend over time for a student from Firestore.
    """

    chat_events = await chat_repo.list_by_student(student_id)
    obs_events = await observation_repo.list_by_student(student_id)

    all_events = chat_events + obs_events
    all_events.sort(key=lambda e: e.get("created_at", datetime.min))

    points: List[RiskTrendPoint] = [
        RiskTrendPoint(
            timestamp=event.get("created_at"),
            risk_score=event.get("risk_score"),
        )
        for event in all_events
        if event.get("risk_score") is not None
    ]

    current_level = "low"
    if points:
        last_score = points[-1].risk_score
        if last_score >= 0.66:
            current_level = "high"
        elif last_score >= 0.33:
            current_level = "medium"

    return RiskTrend(
        student_id=student_id,
        points=points,
        current_risk_level=current_level,
    )


@router.get(
    "/alerts",
    response_model=List[HighRiskAlert],
    status_code=status.HTTP_200_OK,
)
async def list_high_risk_alerts():
    """
    List all active high-risk alerts from Firestore data.
    """

    alerts: List[HighRiskAlert] = []

    # Chat kaynaklı high risk
    chat_events = await chat_repo.firestore_repo.list(chat_repo.COLLECTION_NAME)
    for event in chat_events:
        if event.get("risk_level") == "high":
            alerts.append(
                HighRiskAlert(
                    alert_id=event.get("id"),
                    student_id=event.get("student_id"),
                    risk_score=event.get("risk_score"),
                    risk_level="high",
                    triggered_at=event.get("created_at"),
                    source_event_id=event.get("id"),
                    is_resolved=False,
                )
            )

    # Observation kaynaklı high risk
    obs_events = await observation_repo.firestore_repo.list(
        observation_repo.COLLECTION_NAME
    )
    for event in obs_events:
        if event.get("risk_level") == "high":
            alerts.append(
                HighRiskAlert(
                    alert_id=event.get("id"),
                    student_id=event.get("student_id"),
                    risk_score=event.get("risk_score"),
                    risk_level="high",
                    triggered_at=event.get("created_at"),
                    source_event_id=event.get("id"),
                    is_resolved=False,
                )
            )

    return alerts
