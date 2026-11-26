"""
Shiksha Nigrani - Citizen Reporting & Issue Tracking Schemas
Guarantees privacy by separating public views from private reporter submissions.
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class IssueCategoryResponse(BaseModel):
    id: str
    code: str
    title_en: str
    title_hi: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


class IssueEvidencePublicResponse(BaseModel):
    id: str
    file_type: str
    public_derivative_path: Optional[str] = None
    exif_stripped: bool
    is_approved_for_public: bool

    class Config:
        from_attributes = True


class IssueStatusHistoryResponse(BaseModel):
    id: str
    previous_status: Optional[str] = None
    new_status: str
    reason: str
    timestamp: datetime

    class Config:
        from_attributes = True


class IssuePublicResponse(BaseModel):
    id: str
    tracking_number: str
    school_id: str
    school_name: str
    district_name: str
    block_name: str
    category_title_en: str
    category_title_hi: str
    title: str
    public_description: Optional[str] = None
    status: str
    incident_date: datetime
    published_at: Optional[datetime] = None
    created_at: datetime
    evidence_items: List[IssueEvidencePublicResponse] = []
    status_history: List[IssueStatusHistoryResponse] = []

    class Config:
        from_attributes = True


class IssuePrivateResponse(IssuePublicResponse):
    """Returned ONLY to authenticated citizen who submitted the report or authorized staff."""
    internal_description: str
    location_within_school: Optional[str] = None
    is_ongoing: bool


class IssueCreateRequest(BaseModel):
    school_id: str
    category_id: str
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=15)
    incident_date: datetime = Field(default_factory=datetime.utcnow)
    location_within_school: Optional[str] = None
    is_ongoing: bool = True
    reporter_declaration: bool = Field(..., description="Declaration that submission is truthful to best of knowledge")


class IssueStatusTransitionRequest(BaseModel):
    new_status: str
    reason: str = Field(..., min_length=5)
    supporting_doc_path: Optional[str] = None
