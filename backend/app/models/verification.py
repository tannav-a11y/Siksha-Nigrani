"""
Shiksha Nigrani - Evidence Verification & Review Models
Enforces independent reviewer checklist and conflict-of-interest declarations.
"""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class VerificationOutcomeEnum:
    CONFIRMED = "CONFIRMED"
    PARTIALLY_CONFIRMED = "PARTIALLY_CONFIRMED"
    REQUIRES_FURTHER_EVIDENCE = "REQUIRES_FURTHER_EVIDENCE"
    NOT_SUBSTANTIATED = "NOT_SUBSTANTIATED"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"
    DUPLICATE_REPORT = "DUPLICATE_REPORT"


class VerificationReview(Base, TimestampMixin):
    __tablename__ = "verification_reviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    issue_id: Mapped[str] = mapped_column(String(36), ForeignKey("issues.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    outcome: Mapped[str] = mapped_column(String(60), nullable=False)
    notes: Mapped[str] = mapped_column(Text, nullable=False)
    conflict_of_interest_declared: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Dual-review requirement for disputed or severe allegations
    is_disputed: Mapped[bool] = mapped_column(Boolean, default=False)
    second_review_required: Mapped[bool] = mapped_column(Boolean, default=False)
    second_reviewer_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    second_review_outcome: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    second_review_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    issue: Mapped["Issue"] = relationship("Issue", back_populates="verification_reviews")
    checklist: Mapped[Optional["VerificationChecklist"]] = relationship("VerificationChecklist", back_populates="review", uselist=False, cascade="all, delete-orphan")


class VerificationChecklist(Base):
    __tablename__ = "verification_checklists"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    review_id: Mapped[str] = mapped_column(String(36), ForeignKey("verification_reviews.id", ondelete="CASCADE"), unique=True, nullable=False)

    school_correctly_identified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    evidence_is_relevant: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    incident_date_known: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    claimed_condition_visible: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    corroborating_info_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    misleading_context_checked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    no_child_identifying_details: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    field_verification_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    review: Mapped["VerificationReview"] = relationship("VerificationReview", back_populates="checklist")
