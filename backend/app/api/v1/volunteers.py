"""
Shiksha Nigrani - Jan Sahayak Volunteer Management & Stipend Endpoints
Handles recruitment, onboarding, field activities, and fixed ₹1,000 monthly stipends.
"""
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, require_role, SystemRole
from app.models.auth import User, Role
from app.models.volunteer import (
    VolunteerApplication,
    VolunteerProfile,
    VolunteerTask,
    VolunteerActivityLog,
    VolunteerStipend,
    VolunteerReimbursement,
)
from app.schemas.volunteer import (
    VolunteerApplicationCreateRequest,
    VolunteerApplicationResponse,
    VolunteerProfileResponse,
    VolunteerTaskResponse,
    VolunteerStipendResponse,
    VolunteerActivityLogCreateRequest,
    StipendApproveRequest,
)

router = APIRouter(prefix="/volunteers", tags=["Jan Sahayak Volunteer Programme"])


@router.post("/apply", response_model=VolunteerApplicationResponse, status_code=status.HTTP_201_CREATED)
def apply_for_volunteer_programme(
    req: VolunteerApplicationCreateRequest,
    db: Session = Depends(get_db)
):
    """
    Submits application for the Shiksha Nigrani Jan Sahayak Programme.
    Enforces minimum age (18+) and commitment to nonpartisan code of conduct.
    """
    if req.age < 18:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Volunteer eligibility requirement: Must be at least 18 years of age."
        )

    if not req.consent_to_policy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must agree to the Nonpartisan Volunteer Code of Conduct and Safeguarding Policy."
        )

    app = VolunteerApplication(
        full_name=req.full_name,
        age=req.age,
        phone=req.phone,
        email=req.email,
        district_name=req.district_name,
        locality=req.locality,
        education=req.education,
        weekly_hours_available=req.weekly_hours_available,
        motivation=req.motivation,
        consent_to_policy=req.consent_to_policy,
        status="APPLICATION_RECEIVED"
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return VolunteerApplicationResponse.model_validate(app)


@router.get("/applications", response_model=List[VolunteerApplicationResponse])
def list_volunteer_applications(
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.DISTRICT_COORDINATOR])),
    db: Session = Depends(get_db)
):
    """Lists volunteer applications for administrative screening."""
    apps = db.query(VolunteerApplication).order_by(VolunteerApplication.created_at.desc()).all()
    return apps


@router.post("/applications/{app_id}/activate")
def activate_volunteer(
    app_id: str,
    assigned_area: str,
    user_id: str,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.DISTRICT_COORDINATOR])),
    db: Session = Depends(get_db)
):
    """
    Onboards a selected applicant as an active Jan Sahayak area volunteer.
    Assigns volunteer role and creates profile.
    """
    app = db.query(VolunteerApplication).filter(VolunteerApplication.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User account not found.")

    vol_role = db.query(Role).filter(Role.name == SystemRole.ACTIVE_VOLUNTEER).first()
    if not vol_role:
        vol_role = Role(name=SystemRole.ACTIVE_VOLUNTEER, description="Active field volunteer")
        db.add(vol_role)
        db.flush()

    if vol_role not in user.roles:
        user.roles.append(vol_role)

    badge_count = db.query(VolunteerProfile).count() + 1
    badge_no = f"SN-VOL-PAT-{badge_count:03d}"

    profile = VolunteerProfile(
        user_id=user.id,
        application_id=app.id,
        badge_number=badge_no,
        assigned_district=app.district_name,
        assigned_area=assigned_area,
        policy_acknowledged_at=datetime.utcnow(),
        safeguarding_trained_at=datetime.utcnow(),
        status="ACTIVE"
    )
    db.add(profile)
    app.status = "ACTIVE"

    db.commit()
    return {
        "message": f"Volunteer activated successfully with badge {badge_no}.",
        "badge_number": badge_no,
        "user_id": user.id
    }


@router.get("/me", response_model=VolunteerProfileResponse)
def get_my_volunteer_workspace(
    current_user: User = Depends(require_role([SystemRole.ACTIVE_VOLUNTEER, SystemRole.SUPER_ADMIN])),
    db: Session = Depends(get_db)
):
    """Returns assigned area, current tasks, and stipend history for active volunteer."""
    profile = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Volunteer profile not registered.")

    return VolunteerProfileResponse(
        id=profile.id,
        badge_number=profile.badge_number,
        assigned_district=profile.assigned_district,
        assigned_area=profile.assigned_area,
        status=profile.status,
        policy_acknowledged_at=profile.policy_acknowledged_at,
        safeguarding_trained_at=profile.safeguarding_trained_at,
        tasks=[VolunteerTaskResponse.model_validate(t) for t in profile.tasks],
        stipends=[VolunteerStipendResponse.model_validate(s) for s in profile.stipends]
    )


@router.post("/stipend/approve", response_model=VolunteerStipendResponse)
def approve_volunteer_stipend(
    req: StipendApproveRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.FINANCE_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Approves the fixed ₹1,000 monthly stipend for an active Jan Sahayak volunteer.
    Strict non-contingency rule: Stipend is unconditional on complaint volume or outcomes.
    """
    profile = db.query(VolunteerProfile).filter(VolunteerProfile.id == req.volunteer_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Volunteer not found.")

    # Check if stipend for this month already exists
    existing = db.query(VolunteerStipend).filter(
        VolunteerStipend.volunteer_id == profile.id,
        VolunteerStipend.month_year == req.month_year
    ).first()

    if existing:
        existing.status = "APPROVED"
        existing.approved_amount = req.approved_amount
        existing.approved_by_user_id = current_user.id
        if req.transaction_reference:
            existing.transaction_reference = req.transaction_reference
            existing.status = "PAID"
            existing.payment_date = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return VolunteerStipendResponse.model_validate(existing)

    stipend = VolunteerStipend(
        volunteer_id=profile.id,
        month_year=req.month_year,
        approved_amount=req.approved_amount,
        status="PAID" if req.transaction_reference else "APPROVED",
        approved_by_user_id=current_user.id,
        transaction_reference=req.transaction_reference,
        payment_date=datetime.utcnow() if req.transaction_reference else None
    )
    db.add(stipend)
    db.commit()
    db.refresh(stipend)
    return VolunteerStipendResponse.model_validate(stipend)
