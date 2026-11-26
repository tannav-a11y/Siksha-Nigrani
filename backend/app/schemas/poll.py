"""
Shiksha Nigrani - Community Priority Polls Schemas
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class PollOptionResponse(BaseModel):
    id: str
    option_text: str
    display_order: int
    vote_count: int = 0

    class Config:
        from_attributes = True


class PollResponse(BaseModel):
    id: str
    title: str
    description: str
    poll_type: str
    district_name: str
    start_date: datetime
    end_date: datetime
    status: str
    total_votes: int = 0
    options: List[PollOptionResponse] = []
    has_current_user_voted: bool = False

    class Config:
        from_attributes = True


class PollCreateRequest(BaseModel):
    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=15)
    poll_type: str = "PRIORITY"
    district_name: str = "Patna"
    school_id: Optional[str] = None
    start_date: datetime = Field(default_factory=datetime.utcnow)
    end_date: datetime
    options: List[str] = Field(..., min_length=2, description="At least two voting options required")


class VoteSubmitRequest(BaseModel):
    option_id: str
