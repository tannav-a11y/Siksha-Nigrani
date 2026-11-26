"""
Shiksha Nigrani - Platform Governance, Audit Logs, Publications & Notifications
Immutable activity logging for DPDP Act compliance and administrative traceability.
"""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(100), index=True, nullable=False)  # e.g., "STATUS_TRANSITION", "VERIFICATION_SUBMITTED", "DONATION_RECEIVED"
    entity_name: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "Issue", "Donation", "VolunteerStipend"
    entity_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    
    details_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    notification_type: Mapped[str] = mapped_column(String(50), default="IN_APP")  # IN_APP, EMAIL, SMS
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    link_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)


class Publication(Base, TimestampMixin):
    __tablename__ = "publications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    reporting_period: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "November 2026 Monthly Audit"
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    published_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True, index=True)


class SystemSetting(Base, TimestampMixin):
    __tablename__ = "system_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    key: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
