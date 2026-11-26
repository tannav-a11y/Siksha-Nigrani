"""
Shiksha Nigrani - Role-Based Access Control (RBAC) & Security Dependencies
Enforces access control across 11 system roles and guarantees reviewer independence.
"""
from typing import List, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.security import decode_access_token

security = HTTPBearer(auto_error=False)


# System Roles Definition (as specified in PART 4)
class SystemRole:
    PUBLIC_VISITOR = "public_visitor"
    REGISTERED_CITIZEN = "registered_citizen"
    VOLUNTEER_APPLICANT = "volunteer_applicant"
    ACTIVE_VOLUNTEER = "active_volunteer"
    DISTRICT_COORDINATOR = "district_coordinator"
    EVIDENCE_REVIEWER = "evidence_reviewer"
    AUTHORITY_LIAISON = "authority_liaison"
    FINANCE_ADMIN = "finance_admin"
    CONTENT_ADMIN = "content_admin"
    INDEPENDENT_AUDITOR = "independent_auditor"
    SUPER_ADMIN = "super_admin"


ALL_STAFF_ROLES = [
    SystemRole.DISTRICT_COORDINATOR,
    SystemRole.EVIDENCE_REVIEWER,
    SystemRole.AUTHORITY_LIAISON,
    SystemRole.FINANCE_ADMIN,
    SystemRole.CONTENT_ADMIN,
    SystemRole.INDEPENDENT_AUDITOR,
    SystemRole.SUPER_ADMIN,
]


def get_current_user_optional(
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    """Returns authenticated user if a valid bearer token is present, else None."""
    if not auth or not auth.credentials:
        return None
    payload = decode_access_token(auth.credentials)
    if not payload:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None

    from app.models.auth import User
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    return user


def get_current_user(
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    """Enforces authentication; raises 401 if token is missing or invalid."""
    if not auth or not auth.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please provide a valid Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(auth.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed authentication token payload.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    from app.models.auth import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account does not exist.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated. Please contact administration.",
        )
    return user


def require_role(allowed_roles: List[str]):
    """
    Dependency factory that checks if the authenticated user possesses
    at least one of the specified allowed roles.
    Super administrators implicitly pass all role checks.
    """
    def role_checker(current_user = Depends(get_current_user)):
        user_roles = [r.name for r in current_user.roles]
        if SystemRole.SUPER_ADMIN in user_roles:
            return current_user
        if not any(role in user_roles for role in allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role(s): {', '.join(allowed_roles)}. Your roles: {', '.join(user_roles) if user_roles else 'None'}",
            )
        return current_user
    return role_checker


def check_no_self_verification(reviewer_id: str, reporter_id: Optional[str]) -> None:
    """
    Reviewer independence rule: A volunteer or reviewer must NEVER be the sole
    reviewer of their own report. Raises HTTP 403 if reviewer is the reporter.
    """
    if reporter_id and str(reviewer_id) == str(reporter_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Conflict of Interest: A reporter or volunteer cannot review or verify their own submission.",
        )
