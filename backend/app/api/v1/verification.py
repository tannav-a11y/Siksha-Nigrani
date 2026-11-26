"""
Shiksha Nigrani - Evidence Verification & Redaction Moderation Endpoints
Enforces reviewer independence, conflict-of-interest declarations, and checklist gates.
"""
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.database import get_db
from app.core.permissions import require_role, check_no_self_verification, SystemRole
from app.models.auth import User
from app.models.report import Issue, IssueEvidence, IssueStatusHistory, IssueStatusEnum
from app.models.verification import VerificationReview, VerificationChecklist, VerificationOutcomeEnum
from app.schemas.verification import (
    VerificationReviewCreateRequest,
    VerificationReviewResponse,
    VerificationChecklistSchema,
    RedactionApprovalRequest,
)
from app.schemas.report import IssuePrivateResponse, IssueEvidencePublicResponse, IssueStatusHistoryResponse
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/verification", tags=["Evidence Verification & Moderation"])


@router.get("/queue", response_model=List[IssuePrivateResponse])
def get_verification_queue(
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.EVIDENCE_REVIEWER])),
    db: Session = Depends(get_db)
):
    """
    Returns pending issues requiring evidence review and classification.
    """
    pending_issues = db.query(Issue).filter(
        Issue.status.in_([IssueStatusEnum.RECEIVED, IssueStatusEnum.UNDER_INITIAL_REVIEW, IssueStatusEnum.UNDER_VERIFICATION])
    ).order_by(Issue.created_at.asc()).all()

    result = []
    for issue in pending_issues:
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


@router.post("/{issue_id}/review", response_model=VerificationReviewResponse)
def submit_verification_review(
    issue_id: str,
    req: VerificationReviewCreateRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.EVIDENCE_REVIEWER])),
    db: Session = Depends(get_db)
):
    """
    Records a structured human-led verification decision.
    Strictly forbids self-verification by the submitting reporter or volunteer.
    """
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found.")

    # Enforce Reviewer Independence
    check_no_self_verification(reviewer_id=current_user.id, reporter_id=issue.reporter_id)

    if not req.conflict_of_interest_declared:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reviewer must declare that they have no conflict of interest regarding this school or issue."
        )

    # Record Verification Review
    review = VerificationReview(
        issue_id=issue.id,
        reviewer_id=current_user.id,
        outcome=req.outcome,
        notes=req.notes,
        conflict_of_interest_declared=req.conflict_of_interest_declared
    )
    db.add(review)
    db.flush()

    # Record Checklist
    chk = req.checklist
    checklist_record = VerificationChecklist(
        review_id=review.id,
        school_correctly_identified=chk.school_correctly_identified,
        evidence_is_relevant=chk.evidence_is_relevant,
        incident_date_known=chk.incident_date_known,
        claimed_condition_visible=chk.claimed_condition_visible,
        corroborating_info_available=chk.corroborating_info_available,
        misleading_context_checked=chk.misleading_context_checked,
        no_child_identifying_details=chk.no_child_identifying_details,
        field_verification_required=chk.field_verification_required
    )
    db.add(checklist_record)

    # Determine next status
    previous_status = issue.status
    if req.outcome == VerificationOutcomeEnum.CONFIRMED:
        new_status = IssueStatusEnum.VERIFIED
        issue.published_at = datetime.utcnow()
        issue.public_description = issue.description
    elif req.outcome == VerificationOutcomeEnum.PARTIALLY_CONFIRMED:
        new_status = IssueStatusEnum.VERIFIED
        issue.published_at = datetime.utcnow()
        issue.public_description = issue.description
    elif req.outcome == VerificationOutcomeEnum.REQUIRES_FURTHER_EVIDENCE:
        new_status = IssueStatusEnum.NEEDS_ADDITIONAL_INFO
    elif req.outcome == VerificationOutcomeEnum.NOT_SUBSTANTIATED:
        new_status = IssueStatusEnum.NOT_SUBSTANTIATED
    elif req.outcome == VerificationOutcomeEnum.DUPLICATE_REPORT:
        new_status = IssueStatusEnum.DUPLICATE
    else:
        new_status = IssueStatusEnum.UNDER_VERIFICATION

    issue.status = new_status

    # Record Status Transition
    history = IssueStatusHistory(
        issue_id=issue.id,
        previous_status=previous_status,
        new_status=new_status,
        changed_by_user_id=current_user.id,
        reason=f"Verification Review by {current_user.profile.full_name if current_user.profile else 'Reviewer'}: Outcome - {req.outcome}. Notes: {req.notes}"
    )
    db.add(history)

    # Notify Citizen
    if issue.reporter_id:
        NotificationService.send_notification(
            db=db,
            user_id=issue.reporter_id,
            title=f"Report Status Updated: {new_status}",
            message=f"Your report '{issue.title}' is now '{new_status}'. Verification outcome: {req.outcome}.",
            link_url=f"/track-issue?id={issue.tracking_number}"
        )

    db.commit()
    db.refresh(review)

    return VerificationReviewResponse(
        id=review.id,
        issue_id=review.issue_id,
        reviewer_id=review.reviewer_id,
        outcome=review.outcome,
        notes=review.notes,
        conflict_of_interest_declared=review.conflict_of_interest_declared,
        created_at=review.created_at,
        checklist=VerificationChecklistSchema.model_validate(checklist_record)
    )


@router.post("/redact-approval")
def approve_media_redaction(
    req: RedactionApprovalRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.EVIDENCE_REVIEWER])),
    db: Session = Depends(get_db)
):
    """
    Confirms an uploaded evidence derivative has been scrubbed of EXIF and contains no child faces or PII.
    Approves the derivative for public visibility.
    """
    evidence = db.query(IssueEvidence).filter(IssueEvidence.id == req.evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence item not found.")

    if req.contains_children_imagery:
        evidence.contains_children_imagery = True
        evidence.is_approved_for_public = False
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Safeguarding Alert: Child imagery cannot be published publicly. Derivative remains private."
        )

    evidence.redaction_verified = req.redaction_verified
    evidence.is_approved_for_public = req.is_approved_for_public
    db.commit()
    db.refresh(evidence)

    return {
        "message": "Evidence derivative redaction confirmed and approved for public display.",
        "evidence_id": evidence.id,
        "is_approved_for_public": evidence.is_approved_for_public
    }
