"""
Shiksha Nigrani - Unified Models Package
Exposes all relational and spatial models for SQLAlchemy Base.metadata.
"""
from app.core.database import Base
from app.models.auth import User, Role, Permission, UserProfile, UserSession, ConsentRecord, user_roles, role_permissions
from app.models.geography import State, District, Block, Panchayat
from app.models.school import School, SchoolFacility, SchoolDataSource, DataImportJob
from app.models.report import Issue, IssueCategory, IssueEvidence, IssueStatusHistory, IssueStatusEnum
from app.models.verification import VerificationReview, VerificationChecklist, VerificationOutcomeEnum
from app.models.authority import Department, AuthorityOffice, AuthorityDesignation, AuthoritySubmission, AuthorityResponse, GrievanceReference, Escalation
from app.models.representative import Representative, Commitment, LegislativeActivity
from app.models.poll import Poll, PollOption, PollVote
from app.models.volunteer import VolunteerApplication, VolunteerProfile, VolunteerTask, VolunteerActivityLog, VolunteerStipend, VolunteerReimbursement
from app.models.finance import Budget, BudgetLine, FundingCampaign, Donation, Expense
from app.models.governance import AuditLog, Notification, Publication, SystemSetting

__all__ = [
    "Base",
    "User",
    "Role",
    "Permission",
    "UserProfile",
    "UserSession",
    "ConsentRecord",
    "user_roles",
    "role_permissions",
    "State",
    "District",
    "Block",
    "Panchayat",
    "School",
    "SchoolFacility",
    "SchoolDataSource",
    "DataImportJob",
    "Issue",
    "IssueCategory",
    "IssueEvidence",
    "IssueStatusHistory",
    "IssueStatusEnum",
    "VerificationReview",
    "VerificationChecklist",
    "VerificationOutcomeEnum",
    "Department",
    "AuthorityOffice",
    "AuthorityDesignation",
    "AuthoritySubmission",
    "AuthorityResponse",
    "GrievanceReference",
    "Escalation",
    "Representative",
    "Commitment",
    "LegislativeActivity",
    "Poll",
    "PollOption",
    "PollVote",
    "VolunteerApplication",
    "VolunteerProfile",
    "VolunteerTask",
    "VolunteerActivityLog",
    "VolunteerStipend",
    "VolunteerReimbursement",
    "Budget",
    "BudgetLine",
    "FundingCampaign",
    "Donation",
    "Expense",
    "AuditLog",
    "Notification",
    "Publication",
    "SystemSetting",
]
