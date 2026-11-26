"""
Shiksha Nigrani - Authority Directory & Public Office Endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import require_role, SystemRole
from app.models.authority import AuthorityOffice, AuthorityDesignation, Department
from app.schemas.authority import AuthorityOfficeResponse, AuthorityDesignationResponse

router = APIRouter(prefix="/authorities", tags=["Authority Accountability"])


@router.get("", response_model=List[AuthorityOfficeResponse])
def list_authority_offices(
    district: Optional[str] = Query(None),
    jurisdiction: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Returns public authority offices, designations, and public contact channels.
    Does not publish private personal numbers of individual officers.
    """
    stmt = db.query(AuthorityOffice)
    if district:
        stmt = stmt.filter(AuthorityOffice.district_name.ilike(f"%{district}%"))
    if jurisdiction:
        stmt = stmt.filter(AuthorityOffice.jurisdiction_level.ilike(f"%{jurisdiction}%"))

    offices = stmt.all()
    result = []
    for o in offices:
        res = AuthorityOfficeResponse(
            id=o.id,
            office_name=o.office_name,
            jurisdiction_level=o.jurisdiction_level,
            district_name=o.district_name,
            official_address=o.official_address,
            official_email=o.official_email,
            official_phone=o.official_phone,
            portal_url=o.portal_url,
            responsibility_notes=o.responsibility_notes,
            designations=[
                AuthorityDesignationResponse.model_validate(d)
                for d in o.designations if d.is_current
            ]
        )
        result.append(res)
    return result


@router.get("/{office_id}", response_model=AuthorityOfficeResponse)
def get_authority_office_detail(office_id: str, db: Session = Depends(get_db)):
    """Returns detailed information for a specific public authority office."""
    o = db.query(AuthorityOffice).filter(AuthorityOffice.id == office_id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Authority office not found.")

    return AuthorityOfficeResponse(
        id=o.id,
        office_name=o.office_name,
        jurisdiction_level=o.jurisdiction_level,
        district_name=o.district_name,
        official_address=o.official_address,
        official_email=o.official_email,
        official_phone=o.official_phone,
        portal_url=o.portal_url,
        responsibility_notes=o.responsibility_notes,
        designations=[
            AuthorityDesignationResponse.model_validate(d)
            for d in o.designations if d.is_current
        ]
    )
