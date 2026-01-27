"""
Chat endpoints.
"""

from fastapi import APIRouter, status

from app.schemas.chat import (
    ChatMessageCreate,
    ChatMessageResponse,
    DailyCheckInCreate,
    CheckInResponse,
)

from app.services.anonymizer_service import AnonymizerService
from app.services.nlp_service import NLPService
from app.services.risk_scoring_service import RiskScoringService

from app.repositories.chat_repo import ChatRepository

router = APIRouter()

anonymizer_service = AnonymizerService()
nlp_service = NLPService()
risk_service = RiskScoringService()
chat_repo = ChatRepository()


@router.post(
    "/message",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def send_message(payload: ChatMessageCreate):
    """
    Receive a chat message (text event), analyze it,
    calculate risk score and store it in Firestore.
    """

    # 1️⃣ Anonymize text
    masked_text = anonymizer_service.anonymize_text(payload.text)

    # 2️⃣ NLP analysis (stub)
    nlp_result = nlp_service.classify_text(masked_text)

    # 3️⃣ Risk scoring
    risk_score = risk_service.calculate_risk_score(nlp_result)
    risk_level = risk_service.get_risk_level(risk_score)

    # 4️⃣ Save text event to Firestore
    event_id = await chat_repo.create_text_event(
        {
            "student_id": payload.student_id,
            "source": payload.source,
            "masked_text": masked_text,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "session_id": payload.session_id,
            "created_at": payload.created_at,
        }
    )

    # 5️⃣ Return response
    return ChatMessageResponse(
        event_id=event_id,
        student_id=payload.student_id,
        masked_text=masked_text,
        risk_score=risk_score,
        risk_level=risk_level,
        created_at=payload.created_at,
    )


@router.post(
    "/check-in",
    response_model=CheckInResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_daily_check_in(payload: DailyCheckInCreate):
    """
    Create a daily check-in entry for a student
    and store it as a text event.
    """

    # Basit normalize risk hesabı
    average_score = (payload.mood + payload.energy + payload.focus) / 15
    risk_score = 1 - average_score
    risk_level = risk_service.get_risk_level(risk_score)

    # Firestore'a kaydet
    checkin_id = await chat_repo.create_text_event(
        {
            "student_id": payload.student_id,
            "source": "student",
            "masked_text": payload.note or "",
            "risk_score": risk_score,
            "risk_level": risk_level,
            "created_at": payload.created_at,
        }
    )

    return CheckInResponse(
        checkin_id=checkin_id,
        student_id=payload.student_id,
        risk_score=risk_score,
        risk_level=risk_level,
        created_at=payload.created_at,
    )
