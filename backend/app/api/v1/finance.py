"""
Shiksha Nigrani - Financial Management & Limited Advance Funding Endpoints
Implements advance funding target formula, sandbox donation gateway, and auto-closing campaigns.
"""
import uuid
import hashlib
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.database import get_db
from app.core.config import settings
from app.core.permissions import require_role, SystemRole
from app.models.auth import User
from app.models.finance import Budget, BudgetLine, FundingCampaign, Donation, Expense
from app.schemas.finance import (
    FinancialSummaryResponse,
    FundingCampaignResponse,
    DonationInitiateRequest,
    DonationWebhookPayload,
    PublicDonationResponse,
    ExpenseResponse,
)
from app.services.donation_target_service import DonationTargetService

router = APIRouter(prefix="/finance", tags=["Financial Transparency & Advance Funding"])


@router.get("/summary", response_model=FinancialSummaryResponse)
def get_financial_summary(db: Session = Depends(get_db)):
    """
    Public live financial transparency ledger.
    Shows monthly operating budget, advance target, funds raised, remaining target,
    recent donations (anonymized where chosen), and approved expenses.
    """
    monthly_budget, total_target, current_treasury, remaining_needed = (
        DonationTargetService.calculate_campaign_target(db, months_ahead=2)
    )

    campaign = db.query(FundingCampaign).filter(FundingCampaign.status == "ACTIVE").first()
    campaign_status = campaign.status if campaign else "TARGET_REACHED_CLOSED"

    recent_donations = db.query(Donation).filter(
        Donation.status == "SUCCESS"
    ).order_by(desc(Donation.paid_at)).limit(10).all()

    recent_expenses = db.query(Expense).order_by(desc(Expense.expense_date)).limit(10).all()

    donations_resp = []
    for d in recent_donations:
        donor_name = "Anonymous Citizen" if d.is_anonymous_public else d.donor_display_name
        donations_resp.append(
            PublicDonationResponse(
                id=d.id,
                amount=d.amount,
                donor_display_name=donor_name,
                paid_at=d.paid_at
            )
        )

    expenses_resp = []
    for e in recent_expenses:
        expenses_resp.append(
            ExpenseResponse(
                id=e.id,
                category=e.budget_line.category if e.budget_line else "Operations",
                amount=e.amount,
                payee_name=e.payee_name,
                description=e.description,
                expense_date=e.expense_date,
                payment_reference=e.payment_reference
            )
        )

    return FinancialSummaryResponse(
        current_approved_monthly_budget=monthly_budget,
        advance_funding_months_target=settings.MAX_ADVANCE_FUNDING_MONTHS,
        total_funding_target=total_target,
        amount_already_funded=current_treasury,
        remaining_funding_needed=remaining_needed,
        campaign_status=campaign_status,
        recent_donations=donations_resp,
        recent_expenses=expenses_resp
    )


@router.post("/donate/initiate")
def initiate_sandbox_donation(
    req: DonationInitiateRequest,
    db: Session = Depends(get_db)
):
    """
    Initiates a citizen contribution in test/sandbox mode.
    Strictly enforces advance funding ceiling: rejects donations if campaign target is already reached.
    """
    campaign = db.query(FundingCampaign).filter(FundingCampaign.id == req.campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Funding campaign not found.")

    if campaign.status == "TARGET_REACHED_CLOSED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign is currently closed! Our advance operating target has been fully met. Thank you for your support."
        )

    # Check if this donation would exceed the remaining target
    remaining = max(0.0, campaign.target_amount - campaign.raised_amount)
    if remaining <= 0.0:
        campaign.status = "TARGET_REACHED_CLOSED"
        campaign.closed_at = datetime.utcnow()
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Funding target reached. No further donations are being accepted for this period."
        )

    idempotency_key = f"IDEM-{uuid.uuid4().hex[:12].upper()}"

    donation = Donation(
        campaign_id=campaign.id,
        amount=min(req.amount, remaining),  # Cap at remaining requirement
        donor_display_name=req.donor_display_name or "Anonymous Citizen",
        is_anonymous_public=req.is_anonymous_public,
        donor_email=req.donor_email,
        donor_phone=req.donor_phone,
        idempotency_key=idempotency_key,
        status="INITIATED"
    )
    db.add(donation)
    db.commit()
    db.refresh(donation)

    # Mock payment gateway order payload
    mock_order_id = f"order_mock_{uuid.uuid4().hex[:10]}"

    return {
        "message": "Donation session initiated (Sandbox Gateway).",
        "donation_id": donation.id,
        "amount": donation.amount,
        "idempotency_key": idempotency_key,
        "gateway_order_id": mock_order_id,
        "gateway_provider": "sandbox"
    }


@router.post("/donate/webhook")
def payment_gateway_webhook(
    payload: DonationWebhookPayload,
    db: Session = Depends(get_db)
):
    """
    Secure webhook endpoint for payment gateway reconciliation.
    Guarantees idempotency and automatically closes campaign upon reaching target.
    """
    donation = db.query(Donation).filter(
        Donation.idempotency_key == payload.idempotency_key
    ).first()

    if not donation:
        raise HTTPException(status_code=404, detail="No matching transaction found for idempotency key.")

    if donation.status == "SUCCESS":
        return {"status": "ALREADY_PROCESSED", "donation_id": donation.id}

    # Verify signature simulation
    expected_sig = hashlib.sha256(
        f"{payload.idempotency_key}:{payload.gateway_payment_id}:{settings.PAYMENT_GATEWAY_SECRET}".encode()
    ).hexdigest()

    # In sandbox mode, accept valid signature or test sandbox token
    if payload.signature != "mock_test_signature" and payload.signature != expected_sig:
        raise HTTPException(status_code=400, detail="Invalid payment webhook cryptographic signature.")

    donation.gateway_payment_id = payload.gateway_payment_id
    donation.gateway_signature = payload.signature
    donation.status = "SUCCESS"
    donation.paid_at = datetime.utcnow()
    db.commit()

    # Reconcile campaign target and auto-close if reached
    updated_campaign = DonationTargetService.check_and_update_campaign_status(
        db, donation.campaign_id
    )

    return {
        "status": "PROCESSED",
        "donation_id": donation.id,
        "amount_received": donation.amount,
        "campaign_total_raised": updated_campaign.raised_amount,
        "campaign_status": updated_campaign.status
    }
