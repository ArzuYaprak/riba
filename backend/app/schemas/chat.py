"""
Chat and text event schemas.

This module defines request and response models for
student chat messages, check-ins, and text-based inputs
used in risk analysis.
"""

from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime


# -------------------------
# Common Types
# -------------------------

TextSourceType = Literal["student", "teacher", "parent"]


# -------------------------
# Requests
# -------------------------

class ChatMessageCreate(BaseModel):
    """
    Incoming chat / text message payload.
    """
    student_id: str = Field(..., description="Related student ID")
    text: str = Field(..., min_length=1, description="Raw text content")
    source: TextSourceType = Field(
        default="student",
        description="Source of the message (student, teacher, parent)",
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Optional chat session ID"
    )
    created_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow,
        description="Message creation time"
    )


class DailyCheckInCreate(BaseModel):
    """
    Daily check-in payload for students.
    """
    student_id: str = Field(..., description="Student ID")
    mood: int = Field(..., ge=1, le=5, description="Mood level (1-5)")
    energy: int = Field(..., ge=1, le=5, description="Energy level (1-5)")
    focus: int = Field(..., ge=1, le=5, description="Focus level (1-5)")
    note: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional short text note"
    )
    created_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow
    )


# -------------------------
# Responses
# -------------------------

class ChatMessageResponse(BaseModel):
    """
    Chat message response after processing.
    """
    event_id: str = Field(..., description="Text event ID")
    student_id: str = Field(..., description="Student ID")
    masked_text: str = Field(..., description="Anonymized text")
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Calculated risk score")
    risk_level: Literal["low", "medium", "high"] = Field(
        ..., description="Risk level label"
    )
    created_at: datetime = Field(..., description="Processing timestamp")


class CheckInResponse(BaseModel):
    """
    Daily check-in response.
    """
    checkin_id: str = Field(..., description="Check-in record ID")
    student_id: str = Field(..., description="Student ID")
    risk_score: float = Field(..., ge=0.0, le=1.0)
    risk_level: Literal["low", "medium", "high"]
    created_at: datetime


# -------------------------
# Internal / Shared Models
# -------------------------

class TextEvent(BaseModel):
    """
    Internal representation of a text event.
    """
    event_id: str
    student_id: str
    source: TextSourceType
    masked_text: str
    risk_score: float
    risk_level: str
    created_at: datetime
