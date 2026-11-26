"""
Shiksha Nigrani - Financial Transparency & Limited Advance Funding Schemas
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class BudgetLineResponse(BaseModel):
    id: str
    category: str
    monthly_amount: float
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class BudgetResponse(BaseModel):
    id: str
    period_name: str
    start_date: datetime
    end_date: datetime
    total_approved_amount: float
    is_active: bool
    lines: List[BudgetLineResponse] = []

    class Config:
        from_attributes = True


class FundingCampaignResponse(BaseModel):
    id: str
    title: str
    target_amount: float
    raised_amount: float
    remaining_amount: float
    percentage_funded: float
    status: str
    opened_at: datetime
    closed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PublicDonationResponse(BaseModel):
    id: str
    amount: float
    donor_display_name: str
    paid_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ExpenseResponse(BaseModel):
    id: str
    category: str
    amount: float
    payee_name: str
    description: str
    expense_date: datetime
    payment_reference: Optional[str] = None

    class Config:
        from_attributes = True


class FinancialSummaryResponse(BaseModel):
    current_approved_monthly_budget: float
    advance_funding_months_target: int
    total_funding_target: float
    amount_already_funded: float
    remaining_funding_needed: float
    campaign_status: str
    recent_donations: List[PublicDonationResponse] = []
    recent_expenses: List[ExpenseResponse] = []


class DonationInitiateRequest(BaseModel):
    campaign_id: str
    amount: float = Field(..., gt=10, le=10000, description="Contribution in INR")
    donor_display_name: Optional[str] = "Anonymous Citizen"
    is_anonymous_public: bool = False
    donor_email: EmailStr
    donor_phone: Optional[str] = None


class DonationWebhookPayload(BaseModel):
    gateway_payment_id: str
    idempotency_key: str
    amount: float
    signature: str
