"""
Shiksha Nigrani - Financial Advance-Funding & Target Calculation Service
Strict implementation of limited advance funding rules, budget capping, and campaign auto-closure.
"""
from typing import Tuple, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.finance import Budget, FundingCampaign, Donation, Expense
from app.core.config import settings


class DonationTargetService:
    @staticmethod
    def calculate_campaign_target(
        db: Session,
        months_ahead: int = 2
    ) -> Tuple[float, float, float, float]:
        """
        Computes:
        (monthly_budget, total_approved_target, eligible_funds_available, remaining_needed)
        Formula:
        Required Advance Funding = Approved eligible operating expenses for next 1-2 months - Eligible funds already allocated
        """
        # 1. Fetch current active budget
        active_budget = db.query(Budget).filter(Budget.is_active == True).first()
        if not active_budget:
            # Fallback to pilot defaults: ₹3,000 / month
            monthly_budget = settings.PILOT_MONTHLY_BUDGET_INR
        else:
            monthly_budget = active_budget.total_approved_amount / max(1, settings.MAX_ADVANCE_FUNDING_MONTHS)

        total_target_for_period = monthly_budget * min(months_ahead, settings.MAX_ADVANCE_FUNDING_MONTHS)

        # 2. Calculate total successful donations collected so far
        total_donations = db.query(func.coalesce(func.sum(Donation.amount), 0.0)).filter(
            Donation.status == "SUCCESS"
        ).scalar()

        # 3. Calculate total approved expenses disbursed
        total_expenses = db.query(func.coalesce(func.sum(Expense.amount), 0.0)).scalar()

        # Current unspent treasury balance
        current_treasury = max(0.0, float(total_donations) - float(total_expenses))

        # 4. Remaining fundraising requirement
        remaining_needed = max(0.0, total_target_for_period - current_treasury)

        return (
            round(monthly_budget, 2),
            round(total_target_for_period, 2),
            round(current_treasury, 2),
            round(remaining_needed, 2)
        )

    @staticmethod
    def check_and_update_campaign_status(db: Session, campaign_id: str) -> FundingCampaign:
        """
        Reconciles campaign raised amount and checks if target is reached.
        If raised >= target, automatically sets status to TARGET_REACHED_CLOSED and stamps closed_at.
        """
        campaign = db.query(FundingCampaign).filter(FundingCampaign.id == campaign_id).first()
        if not campaign:
            raise ValueError(f"Campaign {campaign_id} not found.")

        # Re-sum all successful donations for this specific campaign
        successful_total = db.query(func.coalesce(func.sum(Donation.amount), 0.0)).filter(
            Donation.campaign_id == campaign_id,
            Donation.status == "SUCCESS"
        ).scalar()

        campaign.raised_amount = float(successful_total)

        if campaign.raised_amount >= campaign.target_amount:
            campaign.status = "TARGET_REACHED_CLOSED"
            if not campaign.closed_at:
                campaign.closed_at = datetime.utcnow()
        elif campaign.status == "TARGET_REACHED_CLOSED" and campaign.raised_amount < campaign.target_amount:
            # In case of refund, campaign can reopen
            campaign.status = "ACTIVE"
            campaign.closed_at = None

        db.commit()
        db.refresh(campaign)
        return campaign
