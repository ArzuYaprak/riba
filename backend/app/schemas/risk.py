"""
Risk assessment schemas.

This module defines models related to risk scoring,
risk levels, categories, and explanations produced
by NLP / LLM analysis.
"""

from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from datetime import datetime


# -------------------------
# Common Types
# -------------------------

RiskLevelType = Literal["low", "medium", "high"]


# -------------------------
# Core Risk Models
# -------------------------

class RiskAssessment(BaseModel):
    """
    Core risk assessment result.
    """
    risk_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Normalized risk score between 0 and 1"
    )
    risk_level: RiskLevelType = Field(
        ...,
        description="Risk level label"
    )
    categories: List[str] = Field(
        default_factory=list,
        description="Detected risk categories"
    )
    explanations: List[str] = Field(
        default_factory=list,
        description="Human-readable explanations for the risk assessment"
    )


# -------------------------
# Responses
# -------------------------

class RiskAssessmentResponse(BaseModel):
    """
    Risk assessment response bound to a specific event.
    """
    event_id: str = Field(..., description="Related event ID")
    student_id: str = Field(..., description="Student ID")
    assessment: RiskAssessment
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Risk assessment timestamp"
    )


# -------------------------
# Aggregation / Dashboard
# -------------------------

class RiskTrendPoint(BaseModel):
    """
    Single data point for risk trend visualization.
    """
    timestamp: datetime
    risk_score: float = Field(..., ge=0.0, le=1.0)


class RiskTrend(BaseModel):
    """
    Risk trend over time for a student.
    """
    student_id: str
    points: List[RiskTrendPoint]
    current_risk_level: RiskLevelType


class HighRiskAlert(BaseModel):
    """
    High risk alert model.
    """
    alert_id: str
    student_id: str
    risk_score: float
    risk_level: RiskLevelType
    triggered_at: datetime
    source_event_id: Optional[str] = None
    is_resolved: bool = Field(
        default=False,
        description="Whether the alert has been resolved by a teacher"
    )
