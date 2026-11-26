"""
Shiksha Nigrani - Volunteer Management Models (Jan Sahayak Programme)
Recruitment, Onboarding, Task Management, Fixed Monthly Stipend Register, and Field Reimbursements.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class VolunteerApplication(Base, TimestampMixin):
    __tablename__ = "volunteer_applications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    phone: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    
    district_name: Mapped[str] = mapped_column(String(100), default="Patna")
    locality: Mapped[str] = mapped_column(String(150), nullable=False)
    education: Mapped[str] = mapped_column(String(200), nullable=False)
    weekly_hours_available: Mapped[int] = mapped_column(Integer, default=4)
    motivation: Mapped[str] = mapped_column(Text, nullable=False)
    
    consent_to_policy: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="APPLICATION_RECEIVED")  # APPLICATION_RECEIVED, SCREENED, INTERVIEWED, SELECTED, TRAINING_COMPLETED, ACTIVE, REJECTED, WITHDRAWN

    profile: Mapped[Optional["VolunteerProfile"]] = relationship("VolunteerProfile", back_populates="application", uselist=False)


class VolunteerProfile(Base, TimestampMixin):
    __tablename__ = "volunteer_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    application_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("volunteer_applications.id"), unique=True, nullable=True)
    
    badge_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    assigned_district: Mapped[str] = mapped_column(String(100), default="Patna")
    assigned_area: Mapped[str] = mapped_column(String(150), nullable=False)
    assigned_schools: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON-encoded array of UDISE codes
    
    policy_acknowledged_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    safeguarding_trained_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE")  # ACTIVE, INACTIVE, SUSPENDED

    application: Mapped[Optional["VolunteerApplication"]] = relationship("VolunteerApplication", back_populates="profile")
    tasks: Mapped[List["VolunteerTask"]] = relationship("VolunteerTask", back_populates="volunteer", cascade="all, delete-orphan")
    activity_logs: Mapped[List["VolunteerActivityLog"]] = relationship("VolunteerActivityLog", back_populates="volunteer", cascade="all, delete-orphan")
    stipends: Mapped[List["VolunteerStipend"]] = relationship("VolunteerStipend", back_populates="volunteer", cascade="all, delete-orphan")
    reimbursements: Mapped[List["VolunteerReimbursement"]] = relationship("VolunteerReimbursement", back_populates="volunteer", cascade="all, delete-orphan")


class VolunteerTask(Base, TimestampMixin):
    __tablename__ = "volunteer_tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    volunteer_id: Mapped[str] = mapped_column(String(36), ForeignKey("volunteer_profiles.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    task_type: Mapped[str] = mapped_column(String(50), default="SCHOOL_OBSERVATION")  # SCHOOL_OBSERVATION, PARENT_INTERACTION, FOLLOWUP
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="ASSIGNED")  # ASSIGNED, IN_PROGRESS, COMPLETED

    volunteer: Mapped["VolunteerProfile"] = relationship("VolunteerProfile", back_populates="tasks")


class VolunteerActivityLog(Base, TimestampMixin):
    __tablename__ = "volunteer_activity_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    volunteer_id: Mapped[str] = mapped_column(String(36), ForeignKey("volunteer_profiles.id", ondelete="CASCADE"), nullable=False)
    activity_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    hours_spent: Mapped[float] = mapped_column(Float, default=2.0)
    summary: Mapped[str] = mapped_column(String(255), nullable=False)
    field_notes: Mapped[str] = mapped_column(Text, nullable=False)

    volunteer: Mapped["VolunteerProfile"] = relationship("VolunteerProfile", back_populates="activity_logs")


class VolunteerStipend(Base, TimestampMixin):
    __tablename__ = "volunteer_stipends"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    volunteer_id: Mapped[str] = mapped_column(String(36), ForeignKey("volunteer_profiles.id", ondelete="CASCADE"), nullable=False)
    month_year: Mapped[str] = mapped_column(String(20), index=True, nullable=False)  # "2026-11"
    
    # Fixed monthly stipend (₹1,000). Independent of complaint volume or outcomes
    approved_amount: Mapped[float] = mapped_column(Float, default=1000.00, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING_REVIEW")  # PENDING_REVIEW, APPROVED, PAYMENT_INITIATED, PAID, ON_HOLD, REVERSED
    
    payment_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    transaction_reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    payment_method: Mapped[str] = mapped_column(String(50), default="NEFT/UPI Direct")
    approved_by_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)

    volunteer: Mapped["VolunteerProfile"] = relationship("VolunteerProfile", back_populates="stipends")


class VolunteerReimbursement(Base, TimestampMixin):
    __tablename__ = "volunteer_reimbursements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    volunteer_id: Mapped[str] = mapped_column(String(36), ForeignKey("volunteer_profiles.id", ondelete="CASCADE"), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # TRAVEL, PRINTING, COMMUNITY_MEETING, OTHER
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    receipt_document_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    
    status: Mapped[str] = mapped_column(String(50), default="PENDING")  # PENDING, APPROVED, REIMBURSED, REJECTED
    approved_by_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)

    volunteer: Mapped["VolunteerProfile"] = relationship("VolunteerProfile", back_populates="reimbursements")
