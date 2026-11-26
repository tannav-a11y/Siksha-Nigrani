"""
Shiksha Nigrani - Elected Representative Accountability Endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import require_role, SystemRole
from app.models.auth import User
from app.models.representative import Representative, Commitment, LegislativeActivity
from app.schemas.representative import (
    RepresentativeResponse,
    CommitmentResponse,
    LegislativeActivityResponse,
    CommitmentCreateRequest,
)

router = APIRouter(prefix="/representatives", tags=["Representative Accountability"])


@router.get("", response_model=List[RepresentativeResponse])
def list_representatives(
    district: Optional[str] = Query(None),
    position: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Returns public elected representatives (MLAs, MPs) with public commitment counts.
    """
    stmt = db.query(Representative)
    if district:
        stmt = stmt.filter(Representative.district_name.ilike(f"%{district}%"))
    if position:
        stmt = stmt.filter(Representative.position.ilike(f"%{position}%"))

    reps = stmt.all()
    result = []
    for r in reps:
        result.append(
            RepresentativeResponse(
                id=r.id,
                name=r.name,
                position=r.position,
                constituency_name=r.constituency_name,
                district_name=r.district_name,
                party_affiliation=r.party_affiliation,
                official_contact_channel=r.official_contact_channel,
                official_profile_url=r.official_profile_url,
                data_source=r.data_source,
                last_verified_date=r.last_verified_date,
                commitments_count=len(r.commitments),
                activities_count=len(r.activities),
                commitments=[CommitmentResponse.model_validate(c) for c in r.commitments],
                activities=[LegislativeActivityResponse.model_validate(a) for a in r.activities]
            )
        )
    return result


@router.get("/{rep_id}", response_model=RepresentativeResponse)
def get_representative_profile(rep_id: str, db: Session = Depends(get_db)):
    """Full accountability profile of representative with sourced promises and legislative activity."""
    r = db.query(Representative).filter(Representative.id == rep_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Representative not found.")

    return RepresentativeResponse(
        id=r.id,
        name=r.name,
        position=r.position,
        constituency_name=r.constituency_name,
        district_name=r.district_name,
        party_affiliation=r.party_affiliation,
        official_contact_channel=r.official_contact_channel,
        official_profile_url=r.official_profile_url,
        data_source=r.data_source,
        last_verified_date=r.last_verified_date,
        commitments_count=len(r.commitments),
        activities_count=len(r.activities),
        commitments=[CommitmentResponse.model_validate(c) for c in r.commitments],
        activities=[LegislativeActivityResponse.model_validate(a) for a in r.activities]
    )


@router.post("/commitments", response_model=CommitmentResponse, status_code=status.HTTP_201_CREATED)
def record_public_commitment(
    req: CommitmentCreateRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.CONTENT_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Documents a publicly made promise or policy commitment with source attribution.
    """
    rep = db.query(Representative).filter(Representative.id == req.representative_id).first()
    if not rep:
        raise HTTPException(status_code=404, detail="Representative not found.")

    commitment = Commitment(
        representative_id=rep.id,
        title=req.title,
        original_statement=req.original_statement,
        statement_date=req.statement_date,
        source_url=req.source_url,
        intended_outcome=req.intended_outcome,
        relevant_department=req.relevant_department,
        estimated_timeline=req.estimated_timeline,
        status="RECORDED"
    )
    db.add(commitment)
    db.commit()
    db.refresh(commitment)
    return CommitmentResponse.model_validate(commitment)
