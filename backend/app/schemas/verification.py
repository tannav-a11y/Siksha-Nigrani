"""
Shiksha Nigrani - Evidence Verification Schemas
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class VerificationChecklistSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    school_correctly_identified: bool
    evidence_is_relevant: bool
    incident_date_known: bool
    claimed_condition_visible: bool
    corroborating_info_available: bool
    misleading_context_checked: bool
    no_child_identifying_details: bool
    field_verification_required: bool


class VerificationReviewCreateRequest(BaseModel):
    outcome: str = Field(..., description="CONFIRMED, PARTIALLY_CONFIRMED, REQUIRES_FURTHER_EVIDENCE, NOT_SUBSTANTIATED, CONFLICTING_EVIDENCE, DUPLICATE_REPORT")
    notes: str = Field(..., min_length=10)
    conflict_of_interest_declared: bool = Field(..., description="Must declare absence of personal conflict of interest")
    checklist: VerificationChecklistSchema


class VerificationReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    issue_id: str
    reviewer_id: str
    outcome: str
    notes: str
    conflict_of_interest_declared: bool
    created_at: datetime
    checklist: Optional[VerificationChecklistSchema] = None


class RedactionApprovalRequest(BaseModel):
    evidence_id: str
    redaction_verified: bool = True
    contains_children_imagery: bool = False
    is_approved_for_public: bool = True
