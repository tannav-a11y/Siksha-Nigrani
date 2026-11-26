"""
Shiksha Nigrani - Community Priority Polling & Voting Endpoints
Authenticated secret ballot voting with duplicate prevention and anti-abuse safeguards.
"""
import hashlib
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.config import settings
from app.core.permissions import get_current_user, get_current_user_optional, require_role, SystemRole
from app.models.auth import User
from app.models.poll import Poll, PollOption, PollVote
from app.schemas.poll import (
    PollResponse,
    PollOptionResponse,
    PollCreateRequest,
    VoteSubmitRequest,
)

router = APIRouter(prefix="/polls", tags=["Community Priority Polls"])


def compute_voter_hash(user_id: str, poll_id: str) -> str:
    """Computes secret one-way hash ensuring anonymous voting while preventing duplicate votes."""
    raw = f"{user_id}:{poll_id}:{settings.SECRET_KEY}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@router.get("", response_model=List[PollResponse])
def list_polls(
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Returns active community priority polls with aggregate vote counts and user participation state.
    """
    polls = db.query(Poll).order_by(Poll.start_date.desc()).all()
    result = []

    for p in polls:
        total_votes = db.query(PollVote).filter(PollVote.poll_id == p.id).count()

        # Check if current user has voted
        user_voted = False
        if current_user:
            v_hash = compute_voter_hash(current_user.id, p.id)
            user_voted = db.query(PollVote).filter(PollVote.poll_id == p.id, PollVote.voter_hash == v_hash).first() is not None

        options_res = []
        for opt in p.options:
            opt_votes = db.query(PollVote).filter(PollVote.option_id == opt.id).count()
            options_res.append(
                PollOptionResponse(
                    id=opt.id,
                    option_text=opt.option_text,
                    display_order=opt.display_order,
                    vote_count=opt_votes
                )
            )

        result.append(
            PollResponse(
                id=p.id,
                title=p.title,
                description=p.description,
                poll_type=p.poll_type,
                district_name=p.district_name,
                start_date=p.start_date,
                end_date=p.end_date,
                status=p.status,
                total_votes=total_votes,
                options=options_res,
                has_current_user_voted=user_voted
            )
        )
    return result


@router.post("/{poll_id}/vote")
def cast_poll_vote(
    poll_id: str,
    req: VoteSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Casts an authenticated vote on a priority poll.
    Duplicate voting is strictly blocked via voter hash constraint.
    """
    poll = db.query(Poll).filter(Poll.id == poll_id).first()
    if not poll:
        raise HTTPException(status_code=404, detail="Poll not found.")

    if poll.status != "ACTIVE" or poll.end_date < datetime.utcnow():
        raise HTTPException(status_code=400, detail="This poll is closed and no longer accepting votes.")

    option = db.query(PollOption).filter(PollOption.id == req.option_id, PollOption.poll_id == poll.id).first()
    if not option:
        raise HTTPException(status_code=404, detail="Invalid poll option selected.")

    voter_hash = compute_voter_hash(current_user.id, poll.id)

    # Check duplicate
    existing_vote = db.query(PollVote).filter(
        PollVote.poll_id == poll.id,
        PollVote.voter_hash == voter_hash
    ).first()

    if existing_vote:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already cast a vote in this community priority poll."
        )

    vote = PollVote(
        poll_id=poll.id,
        option_id=option.id,
        voter_hash=voter_hash
    )
    db.add(vote)
    db.commit()

    return {
        "message": "Vote recorded successfully.",
        "poll_id": poll.id,
        "option_id": option.id
    }


@router.post("", response_model=PollResponse, status_code=status.HTTP_201_CREATED)
def create_priority_poll(
    req: PollCreateRequest,
    current_user: User = Depends(require_role([SystemRole.SUPER_ADMIN, SystemRole.CONTENT_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Creates a new community priority poll.
    """
    poll = Poll(
        title=req.title,
        description=req.description,
        poll_type=req.poll_type,
        district_name=req.district_name,
        school_id=req.school_id,
        start_date=req.start_date,
        end_date=req.end_date,
        status="ACTIVE"
    )
    db.add(poll)
    db.flush()

    for idx, opt_text in enumerate(req.options):
        opt = PollOption(
            poll_id=poll.id,
            option_text=opt_text,
            display_order=idx + 1
        )
        db.add(opt)

    db.commit()
    db.refresh(poll)

    return PollResponse(
        id=poll.id,
        title=poll.title,
        description=poll.description,
        poll_type=poll.poll_type,
        district_name=poll.district_name,
        start_date=poll.start_date,
        end_date=poll.end_date,
        status=poll.status,
        total_votes=0,
        options=[
            PollOptionResponse(id=o.id, option_text=o.option_text, display_order=o.display_order, vote_count=0)
            for o in poll.options
        ],
        has_current_user_voted=False
    )
