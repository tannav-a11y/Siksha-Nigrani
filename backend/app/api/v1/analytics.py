"""
Shiksha Nigrani - Public Analytics & Transparency Metrics Endpoints
Derives all metrics directly from the live database without fabrication.
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.core.database import get_db
from app.models.school import School
from app.models.report import Issue, IssueCategory, IssueStatusEnum, IssueStatusHistory
from app.models.authority import AuthoritySubmission, AuthorityResponse
from app.models.volunteer import VolunteerProfile
from app.models.finance import Donation
from app.schemas.analytics import (
    PublicDashboardMetricsResponse,
    RecentActivityItem,
    CategoryBreakdownItem,
)

router = APIRouter(prefix="/analytics", tags=["Public Intelligence & Analytics"])


@router.get("/metrics", response_model=PublicDashboardMetricsResponse)
def get_public_dashboard_metrics(db: Session = Depends(get_db)):
    """
    Computes real-time statistics derived strictly from live relational database records.
    Never invents or fabricates metrics.
    """
    schools_count = db.query(School).filter(School.is_active == True).count()
    reports_total = db.query(Issue).count()
    
    verified_issues = db.query(Issue).filter(
        Issue.status.in_([
            IssueStatusEnum.VERIFIED,
            IssueStatusEnum.SENT_TO_AUTHORITY,
            IssueStatusEnum.ACKNOWLEDGED_BY_AUTHORITY,
            IssueStatusEnum.AWAITING_AUTHORITY_RESPONSE,
            IssueStatusEnum.ACTION_REPORTED_BY_AUTHORITY,
            IssueStatusEnum.RESOLUTION_UNDER_INDEPENDENT_VERIFICATION,
            IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED
        ])
    ).count()

    representations_count = db.query(AuthoritySubmission).count()
    responses_count = db.query(AuthorityResponse).count()

    resolved_count = db.query(Issue).filter(
        Issue.status == IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED
    ).count()

    volunteers_count = db.query(VolunteerProfile).filter(
        VolunteerProfile.status == "ACTIVE"
    ).count()

    total_donations = db.query(func.coalesce(func.sum(Donation.amount), 0.0)).filter(
        Donation.status == "SUCCESS"
    ).scalar()

    return PublicDashboardMetricsResponse(
        schools_listed=schools_count,
        reports_received=reports_total,
        reports_independently_verified=verified_issues,
        official_representations_submitted=representations_count,
        authority_responses_received=responses_count,
        issues_independently_resolved=resolved_count,
        active_volunteers=volunteers_count,
        total_public_donations_received=float(total_donations)
    )


@router.get("/recent-activity", response_model=List[RecentActivityItem])
def get_recent_public_activity(db: Session = Depends(get_db)):
    """
    Returns verified, public-interest events:
    - New verified issue
    - Official response received
    - Escalation recorded
    - Resolution independently verified
    """
    recent_history = db.query(IssueStatusHistory).order_by(
        desc(IssueStatusHistory.timestamp)
    ).limit(8).all()

    result = []
    for h in recent_history:
        issue = h.issue
        badge_variant = "info"
        act_type = "STATUS_UPDATE"

        if h.new_status == IssueStatusEnum.VERIFIED:
            act_type = "NEW_VERIFIED_ISSUE"
            badge_variant = "warning"
        elif h.new_status == IssueStatusEnum.SENT_TO_AUTHORITY:
            act_type = "REPRESENTATION_SUBMITTED"
            badge_variant = "info"
        elif h.new_status in [IssueStatusEnum.ACKNOWLEDGED_BY_AUTHORITY, IssueStatusEnum.ACTION_REPORTED_BY_AUTHORITY]:
            act_type = "OFFICIAL_RESPONSE_RECEIVED"
            badge_variant = "info"
        elif h.new_status == IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED:
            act_type = "RESOLUTION_VERIFIED"
            badge_variant = "success"

        result.append(
            RecentActivityItem(
                id=h.id,
                activity_type=act_type,
                title=f"{issue.category.title_en}: {issue.title}",
                school_name=f"{issue.school.name} ({issue.school.block_name})",
                timestamp=h.timestamp.strftime("%d %b %Y, %H:%M"),
                badge_variant=badge_variant
            )
        )
    return result


@router.get("/categories-breakdown", response_model=List[CategoryBreakdownItem])
def get_issue_category_breakdown(db: Session = Depends(get_db)):
    """Returns count of reported issues per category."""
    categories = db.query(IssueCategory).all()
    result = []
    for c in categories:
        cnt = db.query(Issue).filter(Issue.category_id == c.id).count()
        result.append(
            CategoryBreakdownItem(
                category_code=c.code,
                title_en=c.title_en,
                title_hi=c.title_hi,
                count=cnt
            )
        )
    return result
