"""
Shiksha Nigrani - Community Priority Polling & Feedback Models
Authenticated voting with secret ballot hashing and duplicate prevention.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Integer, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class Poll(Base, TimestampMixin):
    __tablename__ = "polls"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    poll_type: Mapped[str] = mapped_column(String(50), default="PRIORITY")  # PRIORITY, EXPERIENCE
    
    district_name: Mapped[str] = mapped_column(String(100), default="Patna")
    school_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("schools.id", ondelete="SET NULL"), nullable=True)
    
    start_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE")  # DRAFT, ACTIVE, CLOSED

    options: Mapped[List["PollOption"]] = relationship("PollOption", back_populates="poll", cascade="all, delete-orphan")
    votes: Mapped[List["PollVote"]] = relationship("PollVote", back_populates="poll", cascade="all, delete-orphan")


class PollOption(Base):
    __tablename__ = "poll_options"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    poll_id: Mapped[str] = mapped_column(String(36), ForeignKey("polls.id", ondelete="CASCADE"), nullable=False)
    option_text: Mapped[str] = mapped_column(String(255), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, default=0)

    poll: Mapped["Poll"] = relationship("Poll", back_populates="options")
    votes: Mapped[List["PollVote"]] = relationship("PollVote", back_populates="option", cascade="all, delete-orphan")


class PollVote(Base):
    __tablename__ = "poll_votes"
    __table_args__ = (
        UniqueConstraint("poll_id", "voter_hash", name="uq_poll_voter"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    poll_id: Mapped[str] = mapped_column(String(36), ForeignKey("polls.id", ondelete="CASCADE"), nullable=False)
    option_id: Mapped[str] = mapped_column(String(36), ForeignKey("poll_options.id", ondelete="CASCADE"), nullable=False)
    
    # Voter hash: SHA-256(user_id + poll_id + salt) prevents viewing how a user voted while strictly blocking duplicates
    voter_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    voted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    poll: Mapped["Poll"] = relationship("Poll", back_populates="votes")
    option: Mapped["PollOption"] = relationship("PollOption", back_populates="votes")
