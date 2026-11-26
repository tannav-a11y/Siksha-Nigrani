"""
Shiksha Nigrani - Public Analytics & Dashboard Metrics Schemas
"""
from typing import Dict, List, Optional
from pydantic import BaseModel


class PublicDashboardMetricsResponse(BaseModel):
    schools_listed: int
    reports_received: int
    reports_independently_verified: int
    official_representations_submitted: int
    authority_responses_received: int
    issues_independently_resolved: int
    active_volunteers: int
    total_public_donations_received: float


class RecentActivityItem(BaseModel):
    id: str
    activity_type: str  # NEW_VERIFIED_ISSUE, OFFICIAL_RESPONSE_RECEIVED, ESCALATION_RECORDED, RESOLUTION_VERIFIED
    title: str
    school_name: str
    timestamp: str
    badge_variant: str  # info, warning, success, alert


class DistrictBreakdownItem(BaseModel):
    district_name: str
    schools_count: int
    issues_reported: int
    issues_verified: int
    issues_resolved: int


class CategoryBreakdownItem(BaseModel):
    category_code: str
    title_en: str
    title_hi: str
    count: int
