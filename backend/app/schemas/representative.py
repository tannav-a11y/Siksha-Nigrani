"""
Shiksha Nigrani - Representative Accountability Schemas
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class CommitmentResponse(BaseModel):
    id: str
    title: str
    original_statement: str
    statement_date: datetime
    source_url: str
    intended_outcome: str
    relevant_department: Optional[str] = None
    estimated_timeline: Optional[str] = None
    progress_evidence: Optional[str] = None
    status: str
    last_reviewed_date: datetime

    class Config:
        from_attributes = True


class LegislativeActivityResponse(BaseModel):
    id: str
    activity_type: str
    date: datetime
    description: str
    source_url: Optional[str] = None

    class Config:
        from_attributes = True


class RepresentativeResponse(BaseModel):
    id: str
    name: str
    position: str
    constituency_name: str
    district_name: str
    party_affiliation: Optional[str] = None
    official_contact_channel: Optional[str] = None
    official_profile_url: Optional[str] = None
    data_source: str
    last_verified_date: datetime
    commitments_count: int = 0
    activities_count: int = 0
    commitments: List[CommitmentResponse] = []
    activities: List[LegislativeActivityResponse] = []

    class Config:
        from_attributes = True


class CommitmentCreateRequest(BaseModel):
    representative_id: str
    title: str = Field(..., min_length=5, max_length=200)
    original_statement: str = Field(..., min_length=10)
    statement_date: datetime
    source_url: str = Field(..., min_length=5)
    intended_outcome: str = Field(..., min_length=10)
    relevant_department: Optional[str] = None
    estimated_timeline: Optional[str] = None
