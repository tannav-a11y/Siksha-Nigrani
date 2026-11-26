"""
Shiksha Nigrani - Unified Schemas Package
"""
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    TokenResponse,
    UserResponse,
    RoleSchema,
    UserProfileSchema,
)
from app.schemas.school import (
    SchoolSummaryResponse,
    SchoolDetailResponse,
    SchoolCreateRequest,
    FacilityResponse,
    CSVImportResultResponse,
)
from app.schemas.report import (
    IssuePublicResponse,
    IssuePrivateResponse,
    IssueCreateRequest,
    IssueCategoryResponse,
    IssueStatusTransitionRequest,
)
from app.schemas.verification import (
    VerificationReviewCreateRequest,
    VerificationReviewResponse,
    VerificationChecklistSchema,
    RedactionApprovalRequest,
)
from app.schemas.authority import (
    AuthorityOfficeResponse,
    AuthoritySubmissionResponse,
    RepresentationCreateRequest,
    ResponseRecordRequest,
    GrievanceRecordRequest,
    EscalationCreateRequest,
)
from app.schemas.representative import (
    RepresentativeResponse,
    CommitmentResponse,
    CommitmentCreateRequest,
)
from app.schemas.poll import (
    PollResponse,
    PollOptionResponse,
    PollCreateRequest,
    VoteSubmitRequest,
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
from app.schemas.finance import (
    BudgetResponse,
    FundingCampaignResponse,
    FinancialSummaryResponse,
    DonationInitiateRequest,
    DonationWebhookPayload,
)
from app.schemas.analytics import (
    PublicDashboardMetricsResponse,
    RecentActivityItem,
    DistrictBreakdownItem,
    CategoryBreakdownItem,
)
