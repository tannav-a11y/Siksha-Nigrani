"""
Shiksha Nigrani - Official Representation Management & Escalation Endpoints
Tracks formal submissions, Bihar Sahyog integration, and independent ground resolution.
"""
from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.database import get_db
from app.core.permissions import require_role, SystemRole
from app.models.auth import User
from app.models.report import Issue, IssueStatusEnum, IssueStatusHistory
from app.models.authority import (
    AuthoritySubmission,
    AuthorityResponse,
    AuthorityDesignation,
    GrievanceReference,
    Escalation,
)
from app.schemas.authority import (
    AuthoritySubmissionResponse,
    RepresentationCreateRequest,
    ResponseRecordRequest,
    GrievanceRecordRequest,
    EscalationCreateRequest,
    AuthorityResponseSchema,
    GrievanceReferenceSchema,
    EscalationSchema,
)
from app.services.representation_pdf_service import RepresentationPDFService
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/representations", tags=["Authority Representations & Escalation"])


def generate_representation_ref(db: Session, district: str = "PAT") -> str:
    year = datetime.utcnow().year
    count = db.query(AuthoritySubmission).count() + 1
    return f"SN/{district}/{year}/{count:04d}"


@router.post("", response_model=AuthoritySubmissionResponse, status_code=status.HTTP_201_CREATED)
def create_official_representation(
    req: RepresentationCreateRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.AUTHORITY_LIAISON])),
    db: Session = Depends(get_db)
):
    """
    Generates a formal, printable representation document for a verified school issue
    and updates the issue lifecycle to SENT_TO_AUTHORITY.
    """
    issue = db.query(Issue).filter(Issue.id == req.issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found.")

    designation = db.query(AuthorityDesignation).filter(AuthorityDesignation.id == req.designation_id).first()
    if not designation:
        raise HTTPException(status_code=404, detail="Designation not found.")

    rep_ref = generate_representation_ref(db, district="PAT")
    target_date = datetime.utcnow() + timedelta(days=req.target_response_days)

    # Generate Official PDF Document
    pdf_path = RepresentationPDFService.generate_representation_pdf(
        representation_ref=rep_ref,
        issue_tracking_no=issue.tracking_number,
        school_name=issue.school.name,
        udise_code=issue.school.udise_code,
        district_name=issue.school.district_name,
        block_name=issue.school.block_name,
        office_name=designation.office.office_name,
        designation_title=designation.title,
        category_title=issue.category.title_en,
        factual_description=issue.description,
        requested_action=req.requested_action
    )

    submission = AuthoritySubmission(
        issue_id=issue.id,
        designation_id=designation.id,
        representation_reference=rep_ref,
        submission_method=req.submission_method,
        submission_date=datetime.utcnow(),
        requested_action=req.requested_action,
        pdf_document_path=pdf_path,
        target_response_date=target_date,
        status="SUBMITTED"
    )
    db.add(submission)

    # Transition issue status
    previous_status = issue.status
    issue.status = IssueStatusEnum.SENT_TO_AUTHORITY
    history = IssueStatusHistory(
        issue_id=issue.id,
        previous_status=previous_status,
        new_status=IssueStatusEnum.SENT_TO_AUTHORITY,
        changed_by_user_id=current_user.id,
        reason=f"Official Representation {rep_ref} generated and submitted to {designation.title}, {designation.office.office_name}.",
        supporting_doc_path=pdf_path
    )
    db.add(history)

    # Notify Citizen
    if issue.reporter_id:
        NotificationService.send_notification(
            db=db,
            user_id=issue.reporter_id,
            title="Official Representation Submitted",
            message=f"Official representation {rep_ref} has been submitted to the {designation.title} regarding your report '{issue.title}'.",
            link_url=f"/track-issue?id={issue.tracking_number}"
        )

    db.commit()
    db.refresh(submission)

    return AuthoritySubmissionResponse(
        id=submission.id,
        issue_id=issue.id,
        designation_title=designation.title,
        office_name=designation.office.office_name,
        representation_reference=submission.representation_reference,
        submission_method=submission.submission_method,
        submission_date=submission.submission_date,
        requested_action=submission.requested_action,
        target_response_date=submission.target_response_date,
        status=submission.status,
        pdf_document_path=submission.pdf_document_path,
        responses=[],
        grievances=[],
        escalations=[]
    )


@router.post("/{submission_id}/response", response_model=AuthorityResponseSchema)
def record_authority_response(
    submission_id: str,
    req: ResponseRecordRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.AUTHORITY_LIAISON])),
    db: Session = Depends(get_db)
):
    """
    Logs an official communication or response received from the public authority.
    Does NOT mark issue resolved automatically (resolution requires independent verification).
    """
    submission = db.query(AuthoritySubmission).filter(AuthoritySubmission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Representation not found.")

    resp = AuthorityResponse(
        submission_id=submission.id,
        response_date=datetime.utcnow(),
        response_summary=req.response_summary,
        action_promised_or_taken=req.action_promised_or_taken,
        official_document_path=req.official_document_path,
        is_resolution_claimed=req.is_resolution_claimed
    )
    db.add(resp)

    # Update Submission & Issue status
    submission.status = "RESPONDED"
    issue = submission.issue

    if req.is_resolution_claimed:
        new_status = IssueStatusEnum.RESOLUTION_UNDER_INDEPENDENT_VERIFICATION
        reason_text = "Authority reported corrective action. Resolution placed under independent ground verification."
    else:
        new_status = IssueStatusEnum.ACKNOWLEDGED_BY_AUTHORITY
        reason_text = f"Official response recorded: {req.response_summary[:100]}"

    history = IssueStatusHistory(
        issue_id=issue.id,
        previous_status=issue.status,
        new_status=new_status,
        changed_by_user_id=current_user.id,
        reason=reason_text,
        supporting_doc_path=req.official_document_path
    )
    issue.status = new_status
    db.add(history)

    db.commit()
    db.refresh(resp)

    return AuthorityResponseSchema.model_validate(resp)


@router.post("/{submission_id}/grievance", response_model=GrievanceReferenceSchema)
def link_official_grievance_reference(
    submission_id: str,
    req: GrievanceRecordRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.AUTHORITY_LIAISON])),
    db: Session = Depends(get_db)
):
    """
    Records official grievance docket number from Bihar Sahyog or other state portals.
    """
    submission = db.query(AuthoritySubmission).filter(AuthoritySubmission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Representation not found.")

    grievance = GrievanceReference(
        submission_id=submission.id,
        portal_name=req.portal_name,
        grievance_number=req.grievance_number,
        submission_date=datetime.utcnow(),
        portal_status="Registered",
        source_url=req.source_url or "https://sahyog.bihar.gov.in/Sahyog/Default.aspx"
    )
    db.add(grievance)

    history = IssueStatusHistory(
        issue_id=submission.issue_id,
        previous_status=submission.issue.status,
        new_status=submission.issue.status,
        changed_by_user_id=current_user.id,
        reason=f"Official {req.portal_name} Grievance Reference Linked: {req.grievance_number}"
    )
    db.add(history)

    db.commit()
    db.refresh(grievance)
    return GrievanceReferenceSchema.model_validate(grievance)


@router.post("/{submission_id}/escalate", response_model=EscalationSchema)
def escalate_representation(
    submission_id: str,
    req: EscalationCreateRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.AUTHORITY_LIAISON])),
    db: Session = Depends(get_db)
):
    """
    Records formal lawful escalation (Reminder, Higher Authority, RTI Request, Statutory Appeal).
    """
    submission = db.query(AuthoritySubmission).filter(AuthoritySubmission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Representation not found.")

    esc = Escalation(
        submission_id=submission.id,
        escalation_level=req.escalation_level,
        reason=req.reason,
        initiated_date=datetime.utcnow(),
        escalation_document_path=req.escalation_document_path
    )
    db.add(esc)

    history = IssueStatusHistory(
        issue_id=submission.issue_id,
        previous_status=submission.issue.status,
        new_status=submission.issue.status,
        changed_by_user_id=current_user.id,
        reason=f"Escalation Level [{req.escalation_level}] Initiated: {req.reason}",
        supporting_doc_path=req.escalation_document_path
    )
    db.add(history)

    db.commit()
    db.refresh(esc)
    return EscalationSchema.model_validate(esc)


@router.post("/{issue_id}/verify-resolution")
def verify_issue_resolution(
    issue_id: str,
    ground_evidence_notes: str,
    is_confirmed_resolved: bool,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.INDEPENDENT_AUDITOR, SystemRole.EVIDENCE_REVIEWER])),
    db: Session = Depends(get_db)
):
    """
    Independent ground resolution verification.
    Guarantees that an issue is marked resolved ONLY when verified independently,
    not merely because an official asserted that it is fixed.
    """
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found.")

    if is_confirmed_resolved:
        new_status = IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED
        reason_msg = f"Independent Resolution Verified: {ground_evidence_notes}"
    else:
        new_status = IssueStatusEnum.REOPENED
        reason_msg = f"Resolution Audit Failed - Ground inspection revealed defect persists: {ground_evidence_notes}"

    history = IssueStatusHistory(
        issue_id=issue.id,
        previous_status=issue.status,
        new_status=new_status,
        changed_by_user_id=current_user.id,
        reason=reason_msg
    )
    issue.status = new_status
    db.add(history)

    if issue.reporter_id:
        NotificationService.send_notification(
            db=db,
            user_id=issue.reporter_id,
            title=f"Issue Resolution Update: {new_status}",
            message=reason_msg,
            link_url=f"/track-issue?id={issue.tracking_number}"
        )

    db.commit()
    return {
        "issue_id": issue.id,
        "tracking_number": issue.tracking_number,
        "new_status": issue.status,
        "audit_note": reason_msg
    }
