"""
Shiksha Nigrani - Central Administration & Audit Log Endpoints
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.database import get_db
from app.core.permissions import require_role, SystemRole
from app.models.auth import User, Role
from app.models.governance import AuditLog
from app.schemas.auth import UserResponse

router = APIRouter(prefix="/admin", tags=["Platform Administration & Audit"])


@router.get("/users", response_model=List[UserResponse])
def list_system_users(
    role_filter: Optional[str] = Query(None),
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN])),
    db: Session = Depends(get_db)
):
    """Lists system users and their assigned roles."""
    users = db.query(User).all()
    if role_filter:
        users = [u for u in users if any(r.name == role_filter for r in u.roles)]
    return users


@router.post("/users/{user_id}/assign-role")
def assign_user_role(
    user_id: str,
    role_name: str,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN])),
    db: Session = Depends(get_db)
):
    """Assigns an RBAC role to a user account."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    role = db.query(Role).filter(Role.name == role_name).first()
    if not role:
        raise HTTPException(status_code=404, detail=f"Role '{role_name}' does not exist.")

    if role not in user.roles:
        user.roles.append(role)
        db.commit()

    return {
        "message": f"Role '{role_name}' assigned successfully.",
        "user_id": user.id,
        "current_roles": [r.name for r in user.roles]
    }


@router.get("/audit-logs")
def get_system_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.INDEPENDENT_AUDITOR])),
    db: Session = Depends(get_db)
):
    """
    Returns immutable audit log entries for regulatory compliance and administrative inspection.
    """
    logs = db.query(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit).all()
    return logs
