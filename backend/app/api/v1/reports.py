"""
Shiksha Nigrani - Citizen Issue Reporting & Public Tracking Endpoints
"""
import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.database import get_db
from app.core.permissions import get_current_user, get_current_user_optional, SystemRole
from app.core.storage import StorageService
from app.models.report import Issue, IssueCategory, IssueEvidence, IssueStatusHistory, IssueStatusEnum
from app.models.school import School
from app.models.auth import User
from app.schemas.report import (
    IssuePublicResponse,
    IssuePrivateResponse,
    IssueCreateRequest,
    IssueCategoryResponse,
    IssueEvidencePublicResponse,
    IssueStatusHistoryResponse,
)
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/reports", tags=["Citizen Reporting & Tracking"])


def generate_tracking_number(db: Session, district_prefix: str = "PAT") -> str:
    """Generates unique sequential tracking ID: SN-PAT-2026-0001"""
    year = datetime.utcnow().year
    count = db.query(Issue).count() + 1
    return f"SN-{district_prefix}-{year}-{count:04d}"


@router.get("/categories", response_model=List[IssueCategoryResponse])
def list_issue_categories(db: Session = Depends(get_db)):
    """Returns official issue classification categories."""
    categories = db.query(IssueCategory).all()
    return categories


@router.post("", response_model=IssuePrivateResponse, status_code=status.HTTP_201_CREATED)
def submit_citizen_report(
    req: IssueCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submits a new citizen report for a specific government school.
    Reporter identity is stored securely and never exposed on public pages.
    """
    if not req.reporter_declaration:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Declaration required: You must confirm the truthfulness of the observation.",
        )

    school = db.query(School).filter(School.id == req.school_id).first()
    if not school:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Selected school does not exist.",
        )

    category = db.query(IssueCategory).filter(IssueCategory.id == req.category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Selected category does not exist.",
        )

    tracking_no = generate_tracking_number(db, district_prefix="PAT")

    issue = Issue(
        tracking_number=tracking_no,
        school_id=school.id,
        category_id=category.id,
        reporter_id=current_user.id,
        title=req.title,
        description=req.description,
        incident_date=req.incident_date,
        location_within_school=req.location_within_school,
        is_ongoing=req.is_ongoing,
        status=IssueStatusEnum.RECEIVED
    )
    db.add(issue)
    db.flush()

    # Initial status transition history
    history = IssueStatusHistory(
        issue_id=issue.id,
        previous_status=None,
        new_status=IssueStatusEnum.RECEIVED,
        changed_by_user_id=current_user.id,
        reason="Report submitted by citizen via guided reporting form."
    )
    db.add(history)

    # In-app citizen notification
    NotificationService.send_notification(
        db=db,
        user_id=current_user.id,
        title="Report Received",
        message=f"Your report '{issue.title}' has been received with Tracking ID {issue.tracking_number}. Our verification team will review the evidence.",
        link_url=f"/track-issue?id={issue.tracking_number}"
    )

    db.commit()
    db.refresh(issue)

    return IssuePrivateResponse(
        id=issue.id,
        tracking_number=issue.tracking_number,
        school_id=school.id,
        school_name=school.name,
        district_name=school.district_name,
        block_name=school.block_name,
        category_title_en=category.title_en,
        category_title_hi=category.title_hi,
        title=issue.title,
        public_description=issue.public_description or issue.description,
        internal_description=issue.description,
        status=issue.status,
        incident_date=issue.incident_date,
        published_at=issue.published_at,
        created_at=issue.created_at,
        location_within_school=issue.location_within_school,
        is_ongoing=issue.is_ongoing,
        evidence_items=[],
        status_history=[IssueStatusHistoryResponse.model_validate(history)]
    )


@router.post("/{issue_id}/upload-evidence")
async def upload_issue_evidence(
    issue_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Secure evidence upload endpoint.
    Raw evidence is saved strictly into the private evidence vault.
    Generates an EXIF-stripped derivative file.
    """
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found.")

    # Only reporter or authorized staff can attach evidence
    user_roles_list = [r.name for r in current_user.roles]
    is_staff = any(r in [SystemRole.SUPER_ADMIN, SystemRole.EVIDENCE_REVIEWER, SystemRole.ACTIVE_VOLUNTEER] for r in user_roles_list)
    if issue.reporter_id != current_user.id and not is_staff:
        raise HTTPException(status_code=403, detail="Not authorized to attach evidence to this report.")

    StorageService.validate_file(file)
    file_bytes = await file.read()

    # Save private evidence
    private_path, checksum, file_size = StorageService.save_private_evidence(
        file_bytes=file_bytes,
        filename=file.filename or "evidence.jpg",
        content_type=file.content_type
    )

    # Generate EXIF-stripped public derivative
    public_derivative = StorageService.create_redacted_derivative(private_path, strip_exif=True)

    evidence = IssueEvidence(
        issue_id=issue.id,
        file_type="image" if file.content_type.startswith("image") else "document",
        original_filename=file.filename or "evidence.jpg",
        raw_storage_path=private_path,
        public_derivative_path=public_derivative,
        checksum_sha256=checksum,
        file_size_bytes=file_size,
        exif_stripped=True,
        is_approved_for_public=False  # Requires human review before public display
    )
    db.add(evidence)
    db.commit()
    db.refresh(evidence)

    return {
        "message": "Evidence uploaded securely to private vault.",
        "evidence_id": evidence.id,
        "checksum_sha256": checksum,
        "exif_stripped": True,
        "public_approval_status": "PENDING_MODERATION"
    }


@router.get("/public", response_model=List[IssuePublicResponse])
def list_public_issues(
    category_id: Optional[str] = Query(None),
    school_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Public listing of reviewed and verified school issues.
    Reporter identities and unverified private evidence are completely stripped.
    """
    stmt = db.query(Issue).filter(
        Issue.status.notin_([IssueStatusEnum.RECEIVED, IssueStatusEnum.UNDER_INITIAL_REVIEW])
    )

    if category_id:
        stmt = stmt.filter(Issue.category_id == category_id)
    if school_id:
        stmt = stmt.filter(Issue.school_id == school_id)
    if status_filter:
        stmt = stmt.filter(Issue.status == status_filter)

    issues = stmt.order_by(desc(Issue.created_at)).offset(skip).limit(limit).all()

    result = []
    for issue in issues:
        result.append(
            IssuePublicResponse(
                id=issue.id,
                tracking_number=issue.tracking_number,
                school_id=issue.school.id,
                school_name=issue.school.name,
                district_name=issue.school.district_name,
                block_name=issue.school.block_name,
                category_title_en=issue.category.title_en,
                category_title_hi=issue.category.title_hi,
                title=issue.title,
                public_description=issue.public_description or issue.description,
                status=issue.status,
                incident_date=issue.incident_date,
                published_at=issue.published_at,
                created_at=issue.created_at,
                evidence_items=[
                    IssueEvidencePublicResponse.model_validate(e)
                    for e in issue.evidence_items
                    if e.is_approved_for_public
                ],
                status_history=[
                    IssueStatusHistoryResponse.model_validate(h)
                    for h in issue.status_history
                ]
            )
        )
    return result


@router.get("/mine", response_model=List[IssuePrivateResponse])
def list_citizen_own_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns reports submitted by the logged-in citizen with complete internal tracking states.
    """
    issues = db.query(Issue).filter(
        Issue.reporter_id == current_user.id
    ).order_by(desc(Issue.created_at)).all()

    result = []
    for issue in issues:
        result.append(
            IssuePrivateResponse(
                id=issue.id,
                tracking_number=issue.tracking_number,
                school_id=issue.school.id,
                school_name=issue.school.name,
                district_name=issue.school.district_name,
                block_name=issue.school.block_name,
                category_title_en=issue.category.title_en,
                category_title_hi=issue.category.title_hi,
                title=issue.title,
                public_description=issue.public_description,
                internal_description=issue.description,
                status=issue.status,
                incident_date=issue.incident_date,
                published_at=issue.published_at,
                created_at=issue.created_at,
                location_within_school=issue.location_within_school,
                is_ongoing=issue.is_ongoing,
                evidence_items=[
                    IssueEvidencePublicResponse.model_validate(e)
                    for e in issue.evidence_items
                ],
                status_history=[
                    IssueStatusHistoryResponse.model_validate(h)
                    for h in issue.status_history
                ]
            )
        )
    return result


@router.get("/{issue_tracking_or_id}", response_model=IssuePublicResponse)
def get_issue_by_tracking_or_id(
    issue_tracking_or_id: str,
    db: Session = Depends(get_db)
):
    """
    Retrieves full public issue profile by Tracking Number (e.g., SN-PAT-2026-0001) or UUID.
    """
    issue = db.query(Issue).filter(
        (Issue.tracking_number == issue_tracking_or_id) | (Issue.id == issue_tracking_or_id)
    ).first()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Issue with reference {issue_tracking_or_id} not found."
        )

    return IssuePublicResponse(
        id=issue.id,
        tracking_number=issue.tracking_number,
        school_id=issue.school.id,
        school_name=issue.school.name,
        district_name=issue.school.district_name,
        block_name=issue.school.block_name,
        category_title_en=issue.category.title_en,
        category_title_hi=issue.category.title_hi,
        title=issue.title,
        public_description=issue.public_description or issue.description,
        status=issue.status,
        incident_date=issue.incident_date,
        published_at=issue.published_at,
        created_at=issue.created_at,
        evidence_items=[
            IssueEvidencePublicResponse.model_validate(e)
            for e in issue.evidence_items
            if e.is_approved_for_public
        ],
        status_history=[
            IssueStatusHistoryResponse.model_validate(h)
            for h in issue.status_history
        ]
    )
