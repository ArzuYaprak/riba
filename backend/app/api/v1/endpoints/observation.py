"""
Observation endpoints.
"""

from fastapi import APIRouter, status

from app.schemas.observation import (
    ObservationCreate,
    ObservationResponse,
)

from app.services.risk_scoring_service import RiskScoringService
from app.repositories.observation_repo import ObservationRepository

router = APIRouter()

risk_service = RiskScoringService()
observation_repo = ObservationRepository()


@router.post(
    "/",
    response_model=ObservationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_observation(payload: ObservationCreate):
    """
    Create a new teacher observation, calculate risk score
    and store it in Firestore.
    """

    # 1️⃣ Normalize observation score (0–1)
    raw_score = (
        payload.attendance +
        payload.participation +
        payload.social_interaction +
        payload.academic_performance
    ) / 40

    # 2️⃣ Convert to risk score (low score = high risk)
    risk_score = 1 - raw_score
    risk_level = risk_service.get_risk_level(risk_score)

    # 3️⃣ Save observation to Firestore
    observation_id = await observation_repo.create_observation(
        {
            "student_id": payload.student_id,
            "teacher_id": payload.teacher_id,
            "attendance": payload.attendance,
            "participation": payload.participation,
            "social_interaction": payload.social_interaction,
            "academic_performance": payload.academic_performance,
            "note": payload.note,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "created_at": payload.created_at,
        }
    )

    # 4️⃣ Return response
    return ObservationResponse(
        observation_id=observation_id,
        student_id=payload.student_id,
        risk_score=risk_score,
        risk_level=risk_level,
        created_at=payload.created_at,
    )
