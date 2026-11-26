"""
Shiksha Nigrani - Elected Representative Accountability Models
Tracks MLAs, MPs, documented public commitments, and legislative activity from public sources.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class Representative(Base, TimestampMixin):
    __tablename__ = "representatives"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    position: Mapped[str] = mapped_column(String(50), nullable=False)  # MLA, MP, Municipal Councillor
    constituency_name: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    district_name: Mapped[str] = mapped_column(String(100), default="Patna")
    party_affiliation: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    term_start: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    term_end: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    official_contact_channel: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    official_profile_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    data_source: Mapped[str] = mapped_column(String(200), default="Election Commission of India / Vidhan Sabha Secretariat")
    last_verified_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    commitments: Mapped[List["Commitment"]] = relationship("Commitment", back_populates="representative", cascade="all, delete-orphan")
    activities: Mapped[List["LegislativeActivity"]] = relationship("LegislativeActivity", back_populates="representative", cascade="all, delete-orphan")


class Commitment(Base, TimestampMixin):
    __tablename__ = "commitments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    representative_id: Mapped[str] = mapped_column(String(36), ForeignKey("representatives.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    original_statement: Mapped[str] = mapped_column(Text, nullable=False)
    statement_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    
    intended_outcome: Mapped[str] = mapped_column(Text, nullable=False)
    relevant_department: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    estimated_timeline: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    progress_evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    status: Mapped[str] = mapped_column(String(50), default="RECORDED")  # RECORDED, UNDER_REVIEW, PROGRESS_DOCUMENTED, COMPLETED_AND_VERIFIED, DELAYED, NOT_ENOUGH_EVIDENCE, DISPUTED
    last_reviewed_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    representative: Mapped["Representative"] = relationship("Representative", back_populates="commitments")


class LegislativeActivity(Base, TimestampMixin):
    __tablename__ = "legislative_activities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    representative_id: Mapped[str] = mapped_column(String(36), ForeignKey("representatives.id", ondelete="CASCADE"), nullable=False)
    activity_type: Mapped[str] = mapped_column(String(100), nullable=False)  # Question Raised, Debate, Committee Work, Representation
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    representative: Mapped["Representative"] = relationship("Representative", back_populates="activities")
