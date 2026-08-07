from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class TicketCategory(str, Enum):
    BILLING = "Billing"
    TECH_SUPPORT = "Technical Support"
    BUG_REPORT = "Bug Report"
    FEATURE_REQUEST = "Feature Request"
    GENERAL = "General Inquiry"


class TicketUrgency(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"



class TicketInput(BaseModel):
    customer_id: str = Field(..., example="CUST-1049")
    subject: str = Field(..., example="Unauthorized charge on my account")
    description: str = Field(
        ...,
        example="I saw a charge for $49.99 on my credit card today, but I cancelled my subscription last month. Please refund this immediately."
    )


class ClassificationResult(BaseModel):
    category: TicketCategory = Field(
        ..., description="The predicted category of the customer support ticket."
    )
    urgency: TicketUrgency = Field(
        ..., description="Assessed urgency level based on context and tone."
    )
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence score of classification between 0.0 and 1.0."
    )
    reasoning: str = Field(
        ..., description="Brief one-sentence explanation of why this classification was made."
    )
    detected_keywords: List[str] = Field(
        default_factory=list,
        description="Key phrases from description driving the intent decision."
    )
    auto_reply_draft: str = Field(
        ...,
        description="A polite, empathetic, professional auto-response draft addressing the customer issue."
    )



class TicketResponse(BaseModel):
    ticket_id: Optional[str] = None
    customer_id: str
    subject: str
    classification: ClassificationResult
    processing_time_ms: float