"""
Observation schemas.

This module defines request and response models for
teacher observations related to student behavior,
academic performance, and social indicators.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


# -------------------------
# Requests
# -------------------------

class ObservationCreate(BaseModel):
    """
    Teacher observation input payload.
    """
    student_id: str = Field(..., description="Observed student ID")
    teacher_id: str = Field(..., description="Teacher (observer) ID")

    attendance: int = Field(
        ...,
        ge=0,
        le=10,
        description="Attendance level (0-10)"
    )
    participation: int = Field(
        ...,
        ge=0,
        le=10,
        description="Class participation level (0-10)"
    )
    social_interaction: int = Field(
        ...,
        ge=0,
        le=10,
        description="Social interaction level (0-10)"
    )
    academic_performance: int = Field(
        ...,
        ge=0,
        le=10,
        description="Academic performance level (0-10)"
    )

    note: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Optional teacher note"
    )

    created_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow,
        description="Observation creation time"
    )


# -------------------------
# Responses
# -------------------------

class ObservationResponse(BaseModel):
    """
    Observation response after processing.
    """
    observation_id: str = Field(..., description="Observation record ID")
    student_id: str = Field(..., description="Student ID")

    risk_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Calculated risk score"
    )
    risk_level: Literal["low", "medium", "high"] = Field(
        ...,
        description="Risk level label"
    )

    created_at: datetime = Field(
        ..., description="Observation timestamp"
    )


# -------------------------
# Internal / Aggregation Models
# -------------------------

class ObservationSummary(BaseModel):
    """
    Aggregated observation summary for dashboards.
    """
    student_id: str
    average_risk_score: float = Field(
        ...,
        ge=0.0,
        le=1.0
    )
    risk_level: Literal["low", "medium", "high"]
    total_observations: int
    last_observation_at: Optional[datetime] = None
