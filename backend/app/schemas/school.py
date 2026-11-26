"""
Shiksha Nigrani - School Intelligence Pydantic Schemas
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class FacilityResponse(BaseModel):
    total_enrolment: int
    boys_enrolment: int
    girls_enrolment: int
    total_teachers: int
    student_teacher_ratio: Optional[float] = None
    
    drinking_water_available: bool
    drinking_water_functional: bool
    drinking_water_source: Optional[str] = None
    
    boys_toilet_count: int
    boys_toilet_functional: int
    girls_toilet_count: int
    girls_toilet_functional: int
    
    electricity_available: bool
    electricity_functional: bool
    
    library_available: bool
    playground_available: bool
    boundary_wall_status: str
    ramps_available: bool
    data_confidence: str

    class Config:
        from_attributes = True


class SchoolSummaryResponse(BaseModel):
    id: str
    udise_code: str
    name: str
    district_name: str
    block_name: str
    locality_or_village: Optional[str] = None
    category: str
    management_type: str
    is_pilot: bool
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    class Config:
        from_attributes = True


class SchoolDetailResponse(SchoolSummaryResponse):
    classes_offered: Optional[str] = None
    pincode: Optional[str] = None
    facilities: Optional[FacilityResponse] = None
    active_issues_count: int = 0
    resolved_issues_count: int = 0

    class Config:
        from_attributes = True


class SchoolCreateRequest(BaseModel):
    udise_code: str = Field(..., min_length=11, max_length=11, description="Official 11-digit UDISE+ code")
    name: str = Field(..., min_length=3, max_length=200)
    district_name: str = "Patna"
    block_name: str
    locality_or_village: Optional[str] = None
    category: str = "Primary with Upper Primary"
    management_type: str = "Department of Education"
    classes_offered: str = "Class 1 to 8"
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_pilot: bool = False


class CSVImportResultResponse(BaseModel):
    job_id: str
    dataset_name: str
    total_rows: int
    imported_rows: int
    duplicate_rows: int
    failed_rows: int
    error_summary: Optional[str] = None
