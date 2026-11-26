"""
Shiksha Nigrani - Citizen Reporting & Evidence Models
Strict separation between private evidence and public derivative views with 15-state status machine.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class IssueStatusEnum:
    RECEIVED = "RECEIVED"
    UNDER_INITIAL_REVIEW = "UNDER_INITIAL_REVIEW"
    NEEDS_ADDITIONAL_INFO = "NEEDS_ADDITIONAL_INFO"
    UNDER_VERIFICATION = "UNDER_VERIFICATION"
    VERIFIED = "VERIFIED"
    NOT_SUBSTANTIATED = "NOT_SUBSTANTIATED"
    DUPLICATE = "DUPLICATE"
    SENT_TO_AUTHORITY = "SENT_TO_AUTHORITY"
    ACKNOWLEDGED_BY_AUTHORITY = "ACKNOWLEDGED_BY_AUTHORITY"
    AWAITING_AUTHORITY_RESPONSE = "AWAITING_AUTHORITY_RESPONSE"
    ACTION_REPORTED_BY_AUTHORITY = "ACTION_REPORTED_BY_AUTHORITY"
    RESOLUTION_UNDER_INDEPENDENT_VERIFICATION = "RESOLUTION_UNDER_INDEPENDENT_VERIFICATION"
    RESOLVED_AND_INDEPENDENTLY_VERIFIED = "RESOLVED_AND_INDEPENDENTLY_VERIFIED"
    REOPENED = "REOPENED"
    CLOSED_WITH_EXPLANATION = "CLOSED_WITH_EXPLANATION"


class IssueCategory(Base, TimestampMixin):
    __tablename__ = "issue_categories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(100), nullable=False)
    title_hi: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    issues: Mapped[List["Issue"]] = relationship("Issue", back_populates="category")


class Issue(Base, TimestampMixin):
    __tablename__ = "issues"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tracking_number: Mapped[str] = mapped_column(String(30), unique=True, index=True, nullable=False)  # e.g., SN-PAT-2026-0001
    
    school_id: Mapped[str] = mapped_column(String(36), ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    category_id: Mapped[str] = mapped_column(String(36), ForeignKey("issue_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    
    # Private Reporter Link (Identity strictly protected from public API serializers)
    reporter_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    incident_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    location_within_school: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    is_ongoing: Mapped[bool] = mapped_column(Boolean, default=True)

    status: Mapped[str] = mapped_column(String(60), default=IssueStatusEnum.RECEIVED, index=True, nullable=False)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    public_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    school: Mapped["School"] = relationship("School", back_populates="issues")
    category: Mapped["IssueCategory"] = relationship("IssueCategory", back_populates="issues")
    evidence_items: Mapped[List["IssueEvidence"]] = relationship("IssueEvidence", back_populates="issue", cascade="all, delete-orphan")
    status_history: Mapped[List["IssueStatusHistory"]] = relationship("IssueStatusHistory", back_populates="issue", cascade="all, delete-orphan", order_by="IssueStatusHistory.timestamp.desc()")
    verification_reviews: Mapped[List["VerificationReview"]] = relationship("VerificationReview", back_populates="issue", cascade="all, delete-orphan")
    authority_submissions: Mapped[List["AuthoritySubmission"]] = relationship("AuthoritySubmission", back_populates="issue")


class IssueEvidence(Base, TimestampMixin):
    __tablename__ = "issue_evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    issue_id: Mapped[str] = mapped_column(String(36), ForeignKey("issues.id", ondelete="CASCADE"), nullable=False, index=True)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)  # image, video, document
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Storage isolation
    raw_storage_path: Mapped[str] = mapped_column(String(500), nullable=False)  # Private vault path
    public_derivative_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)  # Redacted public path
    
    checksum_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(nullable=False)
    
    # Redaction & Safeguards
    exif_stripped: Mapped[bool] = mapped_column(Boolean, default=False)
    redaction_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    contains_children_imagery: Mapped[bool] = mapped_column(Boolean, default=False)
    is_approved_for_public: Mapped[bool] = mapped_column(Boolean, default=False, index=True)

    issue: Mapped["Issue"] = relationship("Issue", back_populates="evidence_items")


class IssueStatusHistory(Base):
    __tablename__ = "issue_status_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    issue_id: Mapped[str] = mapped_column(String(36), ForeignKey("issues.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_status: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    new_status: Mapped[str] = mapped_column(String(60), nullable=False)
    changed_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_doc_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    issue: Mapped["Issue"] = relationship("Issue", back_populates="status_history")
