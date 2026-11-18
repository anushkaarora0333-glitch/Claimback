"""
SHARED CONTRACTS - the single source of truth for data shapes.

Rules:
- Every agent returns one of these models. The backend stores them. The frontend mirrors them.
- Changing this file affects all three people. Open a PR and tell the group chat first.
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class DisputeType(str, Enum):
    ECOMMERCE_REFUND = "ecommerce_refund"
    FAILED_UPI = "failed_upi"
    FLIGHT_CANCELLATION = "flight_cancellation"
    INSURANCE_REJECTION = "insurance_rejection"
    TELECOM_OVERCHARGE = "telecom_overcharge"
    SUBSCRIPTION = "subscription"
    OTHER = "other"


class CaseStatus(str, Enum):
    INTAKE = "intake"                  # still collecting details
    NEEDS_EVIDENCE = "needs_evidence"
    READY = "ready"                    # analysis done, claim drafted, awaiting user to file
    FILED = "filed"
    UNDER_REVIEW = "under_review"
    REJECTED = "rejected"              # merchant said no, escalation proposed
    ESCALATED = "escalated"
    RESOLVED = "resolved"              # money verified received
    CLOSED_UNRESOLVED = "closed_unresolved"


# ---------- Intake ----------
class IntakeResult(BaseModel):
    dispute_type: DisputeType
    merchant: Optional[str] = None
    amount: Optional[float] = None          # INR; None means "ask the user"
    summary: str
    missing_info: list[str] = []            # questions to ask the user


# ---------- Evidence ----------
class EvidenceItem(BaseModel):
    id: str
    filename: str
    kind: str = "unknown"                   # invoice | payment_receipt | screenshot | email | other
    extracted: dict = {}                    # e.g. {"order_id": "...", "amount": 1299.0}
    confidence: float = 0.0


class EvidenceResult(BaseModel):
    items: list[EvidenceItem] = []
    missing: list[str] = []                 # e.g. ["cancellation confirmation"]
    readiness: str = "weak"                 # weak | moderate | strong
    derived_amount: Optional[float] = None
    amount_source: Optional[str] = None     # explain where the number came from


# ---------- Policy / Legal ----------
class PolicyCitation(BaseModel):
    source: str                             # e.g. "Consumer Protection (E-Commerce) Rules, 2020"
    section: Optional[str] = None
    summary: str
    url: Optional[str] = None


class PolicyResult(BaseModel):
    citations: list[PolicyCitation] = []
    responsible_party: str = ""             # Liability: who owes the money
    reasoning: str = ""


# ---------- Claim ----------
class ClaimDraft(BaseModel):
    subject: str
    body: str                               # the complaint text
    amount: float
    submit_to: str                          # e.g. "Amazon Grievance Officer"
    attachments: list[str] = []             # evidence item ids


# ---------- Escalation ----------
class EscalationStep(BaseModel):
    level: int
    channel: str                            # e.g. "National Consumer Helpline (1915)"
    why: str
    estimated_timeline: str                 # an estimate, label it as such in the UI


class EscalationPlan(BaseModel):
    recommended: EscalationStep
    ladder: list[EscalationStep] = []


# ---------- Case ----------
class TimelineEvent(BaseModel):
    at: datetime = Field(default_factory=utcnow)
    agent: str                              # "intake" | "evidence" | "policy" | ... | "user" | "system"
    message: str


class Case(BaseModel):
    id: str
    description: str
    status: CaseStatus = CaseStatus.INTAKE
    created_at: datetime = Field(default_factory=utcnow)
    intake: Optional[IntakeResult] = None
    evidence: Optional[EvidenceResult] = None
    policy: Optional[PolicyResult] = None
    claim: Optional[ClaimDraft] = None
    escalation: Optional[EscalationPlan] = None
    amount_claimed: float = 0.0
    amount_recovered: float = 0.0
    timeline: list[TimelineEvent] = []


# ---------- API request bodies ----------
class CreateCaseRequest(BaseModel):
    description: str


class AddEvidenceRequest(BaseModel):
    filename: str
    text_content: Optional[str] = None      # OCR/pasted text for now; real uploads come later


class UpdateCaseRequest(BaseModel):
    amount: Optional[float] = None          # user confirms or corrects the claim amount (INR)
    merchant: Optional[str] = None


class MerchantResponseRequest(BaseModel):
    accepted: bool
    message: str = ""


class VerifyRefundRequest(BaseModel):
    amount_received: float
