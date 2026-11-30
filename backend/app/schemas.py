
from typing import Literal

from pydantic import BaseModel, Field


class CustomerEnquiry(BaseModel):
    customer_name: str = "Unknown"
    customer_email: str = ""
    subject: str
    message: str
    source: Literal["gmail", "website_form"]


class CustomerAnalysis(BaseModel):
    category: str
    severity: Literal["low", "medium", "high", "critical"]
    sentiment: Literal[
        "positive", "neutral", "negative", "frustrated"
    ]
    summary: str
    issue_description: str
    affected_service: str
    missing_information: list[str] = Field(default_factory=list)
    recommended_priority: Literal[
        "low", "medium", "high", "critical"
    ]
    confidence: float = Field(ge=0, le=1)


class ResolutionResult(BaseModel):
    recommended_action: str
    response_draft: str
    escalation_required: bool
    escalation_reason: str
    missing_information: list[str] = Field(default_factory=list)

class BusinessDecision(BaseModel):
    final_priority: Literal[
        "low", "medium", "high", "critical"
    ]

    human_approval_required: bool

    approval_reasons: list[str] = Field(
        default_factory=list
    )

    automation_allowed: bool

    decision_source: str = "python_business_rules"
