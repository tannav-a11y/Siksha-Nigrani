"""
Shiksha Nigrani - School Intelligence API Endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.core.database import get_db
from app.core.permissions import require_role, SystemRole, get_current_user
from app.models.school import School, SchoolFacility, DataImportJob
from app.models.auth import User
from app.schemas.school import (
    SchoolSummaryResponse,
    SchoolDetailResponse,
    CSVImportResultResponse,
)
from app.services.school_import_service import SchoolImportService

router = APIRouter(prefix="/schools", tags=["School Intelligence"])


@router.get("", response_model=List[SchoolSummaryResponse])
def list_and_search_schools(
    query: Optional[str] = Query(None, description="Search by School Name or 11-digit UDISE code"),
    district: Optional[str] = Query(None, description="Filter by District name"),
    block: Optional[str] = Query(None, description="Filter by Block name"),
    is_pilot: Optional[bool] = Query(None, description="Filter pilot schools"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Search and filter public government schools with multi-parameter criteria.
    """
    stmt = db.query(School).filter(School.is_active == True)

    if query:
        search_pattern = f"%{query}%"
        stmt = stmt.filter(
            or_(
                School.name.ilike(search_pattern),
                School.udise_code.ilike(search_pattern)
            )
        )
    if district:
        stmt = stmt.filter(School.district_name.ilike(f"%{district}%"))
    if block:
        stmt = stmt.filter(School.block_name.ilike(f"%{block}%"))
    if is_pilot is not None:
        stmt = stmt.filter(School.is_pilot == is_pilot)

    schools = stmt.offset(skip).limit(limit).all()
    return schools


@router.get("/{school_id}", response_model=SchoolDetailResponse)
def get_school_profile(school_id: str, db: Session = Depends(get_db)):
    """
    Detailed government school profile with UDISE+ infrastructure baseline,
    enrolment, drinking water, sanitation facilities, and provenance information.
    """
    school = db.query(School).filter(School.id == school_id).first()
    if not school:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"School with ID {school_id} not found."
        )

    # Count issues
    from app.models.report import Issue, IssueStatusEnum
    active_count = db.query(Issue).filter(
        Issue.school_id == school.id,
        Issue.status.notin_([IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED, IssueStatusEnum.CLOSED_WITH_EXPLANATION])
    ).count()

    resolved_count = db.query(Issue).filter(
        Issue.school_id == school.id,
        Issue.status == IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED
    ).count()

    res = SchoolDetailResponse.model_validate(school)
    res.active_issues_count = active_count
    res.resolved_issues_count = resolved_count
    return res


@router.post("/import-csv", response_model=CSVImportResultResponse)
async def import_schools_csv(
    file: UploadFile = File(...),
    dataset_name: str = Query("UDISE+ Official Bihar Dataset"),
    source_url: Optional[str] = Query(None),
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.CONTENT_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Protected CSV import endpoint for authorised administrators.
    Parses and ingests UDISE+ public datasets with duplicate detection.
    """
    content = await file.read()
    try:
        csv_text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        csv_text = content.decode("latin-1")

    job = SchoolImportService.execute_import(
        db=db,
        csv_content=csv_text,
        dataset_name=dataset_name,
        user_id=current_user.id,
        source_url=source_url
    )

    return CSVImportResultResponse(
        job_id=job.id,
        dataset_name=job.dataset_name,
        total_rows=job.total_rows,
        imported_rows=job.imported_rows,
        duplicate_rows=job.duplicate_rows,
        failed_rows=job.failed_rows,
        error_summary=job.error_summary
    )
