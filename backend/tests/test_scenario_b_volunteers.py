"""
Shiksha Nigrani - Scenario B: Jan Sahayak Volunteer Programme Tests
Application -> Activation -> Workspace -> Unconditioned Monthly Stipend
"""
from app.models.volunteer import VolunteerProfile


def test_scenario_b_volunteer_lifecycle(client, admin_token, db_session):
    admin_auth, _ = admin_token

    # 1. Register a user for volunteer applicant
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={
            "phone": "9822233344",
            "email": "volunteer_applicant@patna.org",
            "password": "VolPassword2026!",
            "full_name": "Pooja Kumari",
            "preferred_language": "hi",
            "district": "Patna",
            "block": "Danapur",
            "consent_given": True
        }
    )
    assert reg_resp.status_code == 201
    vol_user_id = reg_resp.json()["user_id"]

    # 2. Submit volunteer application
    app_resp = client.post(
        "/api/v1/volunteers/apply",
        json={
            "full_name": "Pooja Kumari",
            "age": 22,
            "phone": "9822233344",
            "email": "volunteer_applicant@patna.org",
            "district_name": "Patna",
            "locality": "Digha, Danapur",
            "education": "BA Final Year, Patna University",
            "weekly_hours_available": 4,
            "motivation": "Dedicated to improving local government school conditions through nonpartisan evidence.",
            "consent_to_policy": True
        }
    )
    assert app_resp.status_code == 201
    app_id = app_resp.json()["id"]

    # Reject underage applicant
    underage_resp = client.post(
        "/api/v1/volunteers/apply",
        json={
            "full_name": "Underage Student",
            "age": 16,
            "phone": "9822233399",
            "email": "underage@patna.org",
            "district_name": "Patna",
            "locality": "Gardanibagh",
            "education": "Class 11",
            "weekly_hours_available": 4,
            "motivation": "I want to help.",
            "consent_to_policy": True
        }
    )
    assert underage_resp.status_code in [400, 422]

    # 3. Admin activates volunteer
    activate_resp = client.post(
        f"/api/v1/volunteers/applications/{app_id}/activate",
        headers={"Authorization": f"Bearer {admin_auth}"},
        params={
            "assigned_area": "Digha - Pilot Area",
            "user_id": vol_user_id
        }
    )
    assert activate_resp.status_code == 200
    badge_no = activate_resp.json()["badge_number"]
    assert "SN-VOL-PAT-" in badge_no

    # 4. Admin approves monthly stipend (₹1,000 fixed unconditioned)
    # Fetch volunteer profile id
    apps_list = client.get(
        "/api/v1/volunteers/applications",
        headers={"Authorization": f"Bearer {admin_auth}"}
    )
    assert apps_list.status_code == 200

    # Get profile from db
    db_session.expire_all()
    prof = db_session.query(VolunteerProfile).filter(VolunteerProfile.user_id == vol_user_id).first()
    assert prof is not None, "VolunteerProfile should have been created on activation"
    prof_id = prof.id

    stipend_resp = client.post(
        "/api/v1/volunteers/stipend/approve",
        headers={"Authorization": f"Bearer {admin_auth}"},
        json={
            "volunteer_id": prof_id,
            "month_year": "2026-11",
            "approved_amount": 1000.00,
            "transaction_reference": "UPI-PAT-VOL-10114"
        }
    )
    assert stipend_resp.status_code == 200
    assert stipend_resp.json()["approved_amount"] == 1000.00
    assert stipend_resp.json()["status"] == "PAID"
