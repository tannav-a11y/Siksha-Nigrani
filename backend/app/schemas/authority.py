"""
Shiksha Nigrani - Authority Directory & Representation Schemas
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class AuthorityDesignationResponse(BaseModel):
    id: str
    office_id: str
    title: str
    is_current: bool

    class Config:
        from_attributes = True


class AuthorityOfficeResponse(BaseModel):
    id: str
    office_name: str
    jurisdiction_level: str
    district_name: str
    official_address: Optional[str] = None
    official_email: Optional[str] = None
    official_phone: Optional[str] = None
    portal_url: Optional[str] = None
    responsibility_notes: Optional[str] = None
    designations: List[AuthorityDesignationResponse] = []

    class Config:
        from_attributes = True


class AuthorityResponseSchema(BaseModel):
    id: str
    response_date: datetime
    response_summary: str
    action_promised_or_taken: Optional[str] = None
    official_document_path: Optional[str] = None
    is_resolution_claimed: bool

    class Config:
        from_attributes = True


class GrievanceReferenceSchema(BaseModel):
    id: str
    portal_name: str
    grievance_number: str
    submission_date: datetime
    portal_status: str
    source_url: Optional[str] = None

    class Config:
        from_attributes = True


class EscalationSchema(BaseModel):
    id: str
    escalation_level: str
    reason: str
    initiated_date: datetime
    escalation_document_path: Optional[str] = None

    class Config:
        from_attributes = True


class AuthoritySubmissionResponse(BaseModel):
    id: str
    issue_id: str
    designation_title: str
    office_name: str
    representation_reference: str
    submission_method: str
    submission_date: datetime
    requested_action: str
    target_response_date: Optional[datetime] = None
    status: str
    pdf_document_path: Optional[str] = None
    responses: List[AuthorityResponseSchema] = []
    grievances: List[GrievanceReferenceSchema] = []
    escalations: List[EscalationSchema] = []

    class Config:
        from_attributes = True


class RepresentationCreateRequest(BaseModel):
    issue_id: str
    designation_id: str
    requested_action: str = Field(..., min_length=15)
    submission_method: str = "Official Representation"
    target_response_days: int = 30


class ResponseRecordRequest(BaseModel):
    response_summary: str = Field(..., min_length=10)
    action_promised_or_taken: Optional[str] = None
    is_resolution_claimed: bool = False
    official_document_path: Optional[str] = None


class GrievanceRecordRequest(BaseModel):
    portal_name: str = "Bihar Sahyog"
    grievance_number: str = Field(..., min_length=3)
    source_url: Optional[str] = None


class EscalationCreateRequest(BaseModel):
    escalation_level: str = Field(..., description="REMINDER, HIGHER_AUTHORITY, GRIEVANCE_PORTAL, RTI_REQUEST, STATUTORY_APPEAL")
    reason: str = Field(..., min_length=10)
    escalation_document_path: Optional[str] = None
