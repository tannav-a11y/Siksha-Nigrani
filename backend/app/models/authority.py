"""
Shiksha Nigrani - Authority Directory, Official Representations & Escalation Models
Tracks public authorities, representation workflows, Bihar Sahyog grievance links, and escalations.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class Department(Base, TimestampMixin):
    __tablename__ = "departments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)  # e.g., "Education Department, Government of Bihar"
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    offices: Mapped[List["AuthorityOffice"]] = relationship("AuthorityOffice", back_populates="department")


class AuthorityOffice(Base, TimestampMixin):
    __tablename__ = "authority_offices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    department_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("departments.id"), nullable=True)
    office_name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    jurisdiction_level: Mapped[str] = mapped_column(String(50), nullable=False)  # School, Block, District, State
    district_name: Mapped[str] = mapped_column(String(100), default="Patna")
    
    official_address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    official_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    official_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    portal_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    responsibility_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    department: Mapped[Optional["Department"]] = relationship("Department", back_populates="offices")
    designations: Mapped[List["AuthorityDesignation"]] = relationship("AuthorityDesignation", back_populates="office", cascade="all, delete-orphan")


class AuthorityDesignation(Base, TimestampMixin):
    __tablename__ = "authority_designations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    office_id: Mapped[str] = mapped_column(String(36), ForeignKey("authority_offices.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(150), index=True, nullable=False)  # e.g., "District Education Officer"
    is_current: Mapped[bool] = mapped_column(Boolean, default=True)

    office: Mapped["AuthorityOffice"] = relationship("AuthorityOffice", back_populates="designations")
    submissions: Mapped[List["AuthoritySubmission"]] = relationship("AuthoritySubmission", back_populates="designation")


class AuthoritySubmission(Base, TimestampMixin):
    __tablename__ = "authority_submissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    issue_id: Mapped[str] = mapped_column(String(36), ForeignKey("issues.id", ondelete="CASCADE"), nullable=False, index=True)
    designation_id: Mapped[str] = mapped_column(String(36), ForeignKey("authority_designations.id"), nullable=False)
    
    representation_reference: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    submission_method: Mapped[str] = mapped_column(String(50), default="Official Representation")  # Speed Post, Email, Sahyog Portal
    submission_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    requested_action: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_document_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    acknowledgement_evidence_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    target_response_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    statutory_deadline_source: Mapped[Optional[str]] = mapped_column(String(200), default="Citizen Charter / Bihar Right to Public Grievance Redressal Act")
    status: Mapped[str] = mapped_column(String(50), default="SUBMITTED")  # SUBMITTED, ACKNOWLEDGED, RESPONDED, OVERDUE, RESOLVED

    issue: Mapped["Issue"] = relationship("Issue", back_populates="authority_submissions")
    designation: Mapped["AuthorityDesignation"] = relationship("AuthorityDesignation", back_populates="submissions")
    responses: Mapped[List["AuthorityResponse"]] = relationship("AuthorityResponse", back_populates="submission", cascade="all, delete-orphan")
    grievances: Mapped[List["GrievanceReference"]] = relationship("GrievanceReference", back_populates="submission", cascade="all, delete-orphan")
    escalations: Mapped[List["Escalation"]] = relationship("Escalation", back_populates="submission", cascade="all, delete-orphan")


class AuthorityResponse(Base, TimestampMixin):
    __tablename__ = "authority_responses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    submission_id: Mapped[str] = mapped_column(String(36), ForeignKey("authority_submissions.id", ondelete="CASCADE"), nullable=False)
    response_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    response_summary: Mapped[str] = mapped_column(Text, nullable=False)
    action_promised_or_taken: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    official_document_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_resolution_claimed: Mapped[bool] = mapped_column(Boolean, default=False)

    submission: Mapped["AuthoritySubmission"] = relationship("AuthoritySubmission", back_populates="responses")


class GrievanceReference(Base, TimestampMixin):
    __tablename__ = "grievance_references"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    submission_id: Mapped[str] = mapped_column(String(36), ForeignKey("authority_submissions.id", ondelete="CASCADE"), nullable=False)
    portal_name: Mapped[str] = mapped_column(String(100), default="Bihar Sahyog")  # e.g., Bihar Sahyog, CPGRAMS
    grievance_number: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    submission_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    portal_status: Mapped[str] = mapped_column(String(100), default="Registered")
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    submission: Mapped["AuthoritySubmission"] = relationship("AuthoritySubmission", back_populates="grievances")


class Escalation(Base, TimestampMixin):
    __tablename__ = "escalations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    submission_id: Mapped[str] = mapped_column(String(36), ForeignKey("authority_submissions.id", ondelete="CASCADE"), nullable=False)
    escalation_level: Mapped[str] = mapped_column(String(50), nullable=False)  # REMINDER, HIGHER_AUTHORITY, GRIEVANCE_PORTAL, RTI_REQUEST, STATUTORY_APPEAL
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    initiated_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    escalation_document_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    submission: Mapped["AuthoritySubmission"] = relationship("AuthoritySubmission", back_populates="escalations")
