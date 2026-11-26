"""
Shiksha Nigrani - School Intelligence & Infrastructure Models
UDISE+ schema compliance with provenance, facilities snapshot, and CSV ETL tracking.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class SchoolDataSource(Base, TimestampMixin):
    __tablename__ = "school_data_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    dataset_name: Mapped[str] = mapped_column(String(150), nullable=False)  # e.g., "UDISE+ 2024-25 Bihar State Release"
    publisher: Mapped[str] = mapped_column(String(150), default="Ministry of Education, GoI")
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    publication_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    imported_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class School(Base, TimestampMixin):
    __tablename__ = "schools"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    udise_code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    panchayat_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("panchayats.id", ondelete="SET NULL"), nullable=True)
    
    district_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    block_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    locality_or_village: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    pincode: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    category: Mapped[str] = mapped_column(String(100), default="Primary with Upper Primary")
    management_type: Mapped[str] = mapped_column(String(100), default="Department of Education")
    classes_offered: Mapped[Optional[str]] = mapped_column(String(50), default="Class 1 to 8")
    
    # Geographic location
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    is_pilot: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    panchayat: Mapped[Optional["Panchayat"]] = relationship("Panchayat", back_populates="schools")
    facilities: Mapped[Optional["SchoolFacility"]] = relationship("SchoolFacility", back_populates="school", uselist=False, cascade="all, delete-orphan")
    issues: Mapped[List["Issue"]] = relationship("Issue", back_populates="school")


class SchoolFacility(Base, TimestampMixin):
    __tablename__ = "school_facilities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    school_id: Mapped[str] = mapped_column(String(36), ForeignKey("schools.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Enrolment & Faculty
    total_enrolment: Mapped[int] = mapped_column(Integer, default=0)
    boys_enrolment: Mapped[int] = mapped_column(Integer, default=0)
    girls_enrolment: Mapped[int] = mapped_column(Integer, default=0)
    total_teachers: Mapped[int] = mapped_column(Integer, default=0)
    student_teacher_ratio: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Basic Infrastructure
    drinking_water_available: Mapped[bool] = mapped_column(Boolean, default=True)
    drinking_water_functional: Mapped[bool] = mapped_column(Boolean, default=True)
    drinking_water_source: Mapped[Optional[str]] = mapped_column(String(100), default="Handpump / Tap")

    boys_toilet_count: Mapped[int] = mapped_column(Integer, default=1)
    boys_toilet_functional: Mapped[int] = mapped_column(Integer, default=1)
    girls_toilet_count: Mapped[int] = mapped_column(Integer, default=1)
    girls_toilet_functional: Mapped[int] = mapped_column(Integer, default=1)

    electricity_available: Mapped[bool] = mapped_column(Boolean, default=True)
    electricity_functional: Mapped[bool] = mapped_column(Boolean, default=True)

    library_available: Mapped[bool] = mapped_column(Boolean, default=False)
    playground_available: Mapped[bool] = mapped_column(Boolean, default=False)
    boundary_wall_status: Mapped[str] = mapped_column(String(100), default="Partial / Pucca")
    ramps_available: Mapped[bool] = mapped_column(Boolean, default=False)

    data_confidence: Mapped[str] = mapped_column(String(50), default="Official UDISE+ Baseline (Periodic)")
    data_source_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("school_data_sources.id"), nullable=True)

    school: Mapped["School"] = relationship("School", back_populates="facilities")


class DataImportJob(Base, TimestampMixin):
    __tablename__ = "data_import_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    dataset_name: Mapped[str] = mapped_column(String(150), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING")  # PENDING, PROCESSING, COMPLETED, FAILED
    total_rows: Mapped[int] = mapped_column(Integer, default=0)
    imported_rows: Mapped[int] = mapped_column(Integer, default=0)
    duplicate_rows: Mapped[int] = mapped_column(Integer, default=0)
    failed_rows: Mapped[int] = mapped_column(Integer, default=0)
    error_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
