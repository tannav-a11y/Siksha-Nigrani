"""
Shiksha Nigrani - Scenario C: Limited Advance Funding & Donation Gateway Tests
Budget -> Campaign Target -> Sandbox Webhook -> Auto-Closure on Target Met
"""
import uuid
import hashlib
from app.core.config import settings
from app.models.finance import FundingCampaign


def test_scenario_c_advance_funding_and_auto_close(client, db_session):
    # 1. Fetch live financial summary
    summary_resp = client.get("/api/v1/finance/summary")
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["current_approved_monthly_budget"] > 0
    assert summary["remaining_funding_needed"] > 0

    # 2. Get active campaign
    campaign = db_session.query(FundingCampaign).filter(FundingCampaign.status == "ACTIVE").first()
    campaign_id = campaign.id
    target_needed = campaign.target_amount - campaign.raised_amount

    # 3. Initiate sandbox contribution
    init_resp = client.post(
        "/api/v1/finance/donate/initiate",
        json={
            "campaign_id": campaign_id,
            "amount": min(1000.0, target_needed),
            "donor_display_name": "Dr. S. K. Sinha",
            "is_anonymous_public": False,
            "donor_email": "donor@bihar.org"
        }
    )
    assert init_resp.status_code == 200
    init_data = init_resp.json()
    idempotency_key = init_data["idempotency_key"]
    gateway_payment_id = f"pay_mock_{uuid.uuid4().hex[:8]}"

    # 4. Process payment webhook
    webhook_resp = client.post(
        "/api/v1/finance/donate/webhook",
        json={
            "gateway_payment_id": gateway_payment_id,
            "idempotency_key": idempotency_key,
            "amount": init_data["amount"],
            "signature": "mock_test_signature"
        }
    )
    assert webhook_resp.status_code == 200
    assert webhook_resp.json()["status"] == "PROCESSED"

    # 5. Idempotency test: repeating the webhook does not double credit
    repeat_resp = client.post(
        "/api/v1/finance/donate/webhook",
        json={
            "gateway_payment_id": gateway_payment_id,
            "idempotency_key": idempotency_key,
            "amount": init_data["amount"],
            "signature": "mock_test_signature"
        }
    )
    assert repeat_resp.status_code == 200
    assert repeat_resp.json()["status"] == "ALREADY_PROCESSED"

    # 6. Target Met Auto-Closure: Pay remaining amount to complete campaign
    db_session.expire_all()
    camp_updated = db_session.query(FundingCampaign).filter(FundingCampaign.id == campaign_id).first()
    remaining = camp_updated.target_amount - camp_updated.raised_amount

    if remaining > 0:
        init_close = client.post(
            "/api/v1/finance/donate/initiate",
            json={
                "campaign_id": campaign_id,
                "amount": remaining,
                "donor_display_name": "Patna Community Collective",
                "is_anonymous_public": True,
                "donor_email": "collective@patna.org"
            }
        )
        assert init_close.status_code == 200
        close_idem = init_close.json()["idempotency_key"]
        close_pay_id = f"pay_mock_{uuid.uuid4().hex[:8]}"

        wh_close = client.post(
            "/api/v1/finance/donate/webhook",
            json={
                "gateway_payment_id": close_pay_id,
                "idempotency_key": close_idem,
                "amount": remaining,
                "signature": "mock_test_signature"
            }
        )
        assert wh_close.status_code == 200
        assert wh_close.json()["campaign_status"] == "TARGET_REACHED_CLOSED"

    # 7. Further donations MUST be rejected once target is met
    excess_donation = client.post(
        "/api/v1/finance/donate/initiate",
        json={
            "campaign_id": campaign_id,
            "amount": 500.0,
            "donor_display_name": "Late Contributor",
            "donor_email": "late@patna.org"
        }
    )
    assert excess_donation.status_code == 400
    assert "target has been fully met" in excess_donation.json()["detail"].lower() or "closed" in excess_donation.json()["detail"].lower()
