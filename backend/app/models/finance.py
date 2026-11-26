"""
Shiksha Nigrani - Financial Management & Limited Advance-Funding Models
Enforces advance funding formula, donation ceilings, automatic campaign closure, and public ledgers.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class Budget(Base, TimestampMixin):
    __tablename__ = "budgets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    period_name: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "Patna Pilot Month 1-2 Operating Budget"
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    
    total_approved_amount: Mapped[float] = mapped_column(Float, default=6000.00, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    approved_by_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)

    lines: Mapped[List["BudgetLine"]] = relationship("BudgetLine", back_populates="budget", cascade="all, delete-orphan")


class BudgetLine(Base, TimestampMixin):
    __tablename__ = "budget_lines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    budget_id: Mapped[str] = mapped_column(String(36), ForeignKey("budgets.id", ondelete="CASCADE"), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)  # Volunteer 1 Stipend, Local Travel, Printing, Hosting, Contingency
    monthly_amount: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    budget: Mapped["Budget"] = relationship("Budget", back_populates="lines")
    expenses: Mapped[List["Expense"]] = relationship("Expense", back_populates="budget_line")


class FundingCampaign(Base, TimestampMixin):
    __tablename__ = "funding_campaigns"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(150), nullable=False)  # e.g., "Patna 3-School Pilot Operations"
    
    # Funding Formula: Target = Approved eligible operating expenses for next 1-2 months - Eligible funds already allocated
    target_amount: Mapped[float] = mapped_column(Float, default=4500.00, nullable=False)
    raised_amount: Mapped[float] = mapped_column(Float, default=0.00, nullable=False)
    
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", index=True)  # DRAFT, ACTIVE, TARGET_REACHED_CLOSED
    opened_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    donations: Mapped[List["Donation"]] = relationship("Donation", back_populates="campaign", cascade="all, delete-orphan")


class Donation(Base, TimestampMixin):
    __tablename__ = "donations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    campaign_id: Mapped[str] = mapped_column(String(36), ForeignKey("funding_campaigns.id", ondelete="CASCADE"), nullable=False, index=True)
    
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    donor_display_name: Mapped[str] = mapped_column(String(150), default="Anonymous Citizen")
    is_anonymous_public: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Private Donor Identifiers (Encrypted or omitted from public endpoints)
    donor_email: Mapped[str] = mapped_column(String(255), nullable=False)
    donor_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    
    idempotency_key: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    gateway_payment_id: Mapped[Optional[str]] = mapped_column(String(100), unique=True, index=True, nullable=True)
    gateway_signature: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    status: Mapped[str] = mapped_column(String(50), default="INITIATED")  # INITIATED, SUCCESS, FAILED, REFUNDED
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    campaign: Mapped["FundingCampaign"] = relationship("FundingCampaign", back_populates="donations")


class Expense(Base, TimestampMixin):
    __tablename__ = "expenses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    budget_line_id: Mapped[str] = mapped_column(String(36), ForeignKey("budget_lines.id"), nullable=False)
    
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    payee_name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    expense_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    receipt_document_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    payment_reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    approved_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)

    budget_line: Mapped["BudgetLine"] = relationship("BudgetLine", back_populates="expenses")
