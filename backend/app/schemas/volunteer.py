"""
Shiksha Nigrani - Jan Sahayak Volunteer Management Schemas
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class VolunteerApplicationCreateRequest(BaseModel):
    full_name: str = Field(..., min_length=3, max_length=150)
    age: int = Field(..., ge=18, description="Minimum age is 18 years")
    phone: str = Field(..., min_length=10, max_length=15)
    email: EmailStr
    district_name: str = "Patna"
    locality: str = Field(..., min_length=3)
    education: str = Field(..., min_length=3)
    weekly_hours_available: int = Field(default=4, ge=3, le=40)
    motivation: str = Field(..., min_length=20)
    consent_to_policy: bool = Field(..., description="Consent to nonpartisan code of conduct")


class VolunteerApplicationResponse(BaseModel):
    id: str
    full_name: str
    age: int
    phone: str
    email: str
    district_name: str
    locality: str
    education: str
    weekly_hours_available: int
    motivation: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class VolunteerTaskResponse(BaseModel):
    id: str
    title: str
    description: str
    task_type: str
    due_date: datetime
    status: str

    class Config:
        from_attributes = True


class VolunteerStipendResponse(BaseModel):
    id: str
    month_year: str
    approved_amount: float
    status: str
    payment_date: Optional[datetime] = None
    transaction_reference: Optional[str] = None
    payment_method: str

    class Config:
        from_attributes = True


class VolunteerProfileResponse(BaseModel):
    id: str
    badge_number: str
    assigned_district: str
    assigned_area: str
    status: str
    policy_acknowledged_at: Optional[datetime] = None
    safeguarding_trained_at: Optional[datetime] = None
    tasks: List[VolunteerTaskResponse] = []
    stipends: List[VolunteerStipendResponse] = []

    class Config:
        from_attributes = True


class VolunteerActivityLogCreateRequest(BaseModel):
    activity_date: datetime = Field(default_factory=datetime.utcnow)
    hours_spent: float = Field(default=2.0, ge=0.5, le=12.0)
    summary: str = Field(..., min_length=5, max_length=255)
    field_notes: str = Field(..., min_length=15)


class StipendApproveRequest(BaseModel):
    volunteer_id: str
    month_year: str = Field(..., description="YYYY-MM e.g. 2026-11")
    approved_amount: float = 1000.00
    transaction_reference: Optional[str] = None
