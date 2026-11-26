"""
Shiksha Nigrani - End-to-End Scenario A: School Issue Lifecycle
Citizen reports -> Private Upload -> Verification -> Representation -> Sahyog Grievance -> Independent Resolution
"""
import io
from app.models.report import IssueStatusEnum
from app.models.verification import VerificationOutcomeEnum


def test_scenario_a_full_issue_lifecycle(client, admin_token):
    admin_auth, admin_id = admin_token

    # 1. Citizen registers
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={
            "phone": "9811122233",
            "password": "CitizenSecret2026!",
            "full_name": "Anoop Verma",
            "preferred_language": "hi",
            "district": "Patna",
            "block": "Patna Sadar",
            "consent_given": True
        }
    )
    assert reg_resp.status_code == 201
    citizen_auth = reg_resp.json()["access_token"]
    citizen_id = reg_resp.json()["user_id"]

    # 2. Citizen searches and selects a school
    schools_resp = client.get("/api/v1/schools?query=Gardanibagh")
    assert schools_resp.status_code == 200
    schools = schools_resp.json()
    assert len(schools) >= 1
    school_id = schools[0]["id"]

    # Fetch categories
    cat_resp = client.get("/api/v1/reports/categories")
    assert cat_resp.status_code == 200
    cat_id = cat_resp.json()[0]["id"]  # Drinking water

    # 3. Citizen submits an issue
    report_resp = client.post(
        "/api/v1/reports",
        headers={"Authorization": f"Bearer {citizen_auth}"},
        json={
            "school_id": school_id,
            "category_id": cat_id,
            "title": "Submersible pump motor burned out, zero drinking water",
            "description": "Main submersible drinking water pump has been non-functional for 14 days. 340 students bringing water from home.",
            "location_within_school": "Near main gate water booth",
            "is_ongoing": True,
            "reporter_declaration": True
        }
    )
    assert report_resp.status_code == 201
    issue_data = report_resp.json()
    issue_id = issue_data["id"]
    tracking_no = issue_data["tracking_number"]
    assert issue_data["status"] == IssueStatusEnum.RECEIVED

    # 4. Upload evidence privately
    fake_img = io.BytesIO(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.' \",#\x1c\x1c(7),01444\x1f'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xbf\x00\xff\xd9")
    upload_resp = client.post(
        f"/api/v1/reports/{issue_id}/upload-evidence",
        headers={"Authorization": f"Bearer {citizen_auth}"},
        files={"file": ("motor_defect.jpg", fake_img, "image/jpeg")}
    )
    assert upload_resp.status_code == 200
    assert upload_resp.json()["public_approval_status"] == "PENDING_MODERATION"

    # 5. Reviewer Independence Gate: Submitting reporter CANNOT verify their own report
    self_verify_resp = client.post(
        f"/api/v1/verification/{issue_id}/review",
        headers={"Authorization": f"Bearer {citizen_auth}"},
        json={
            "outcome": VerificationOutcomeEnum.CONFIRMED,
            "notes": "Attempting self verification",
            "conflict_of_interest_declared": True,
            "checklist": {
                "school_correctly_identified": True,
                "evidence_is_relevant": True,
                "incident_date_known": True,
                "claimed_condition_visible": True,
                "corroborating_info_available": True,
                "misleading_context_checked": True,
                "no_child_identifying_details": True,
                "field_verification_required": False
            }
        }
    )
    # Blocked due to lack of reviewer role or conflict of interest
    assert self_verify_resp.status_code in [403]

    # 6. Authorized Reviewer verifies the issue
    verify_resp = client.post(
        f"/api/v1/verification/{issue_id}/review",
        headers={"Authorization": f"Bearer {admin_auth}"},
        json={
            "outcome": VerificationOutcomeEnum.CONFIRMED,
            "notes": "Field photo verified against Gardanibagh campus structure. No child imagery present.",
            "conflict_of_interest_declared": True,
            "checklist": {
                "school_correctly_identified": True,
                "evidence_is_relevant": True,
                "incident_date_known": True,
                "claimed_condition_visible": True,
                "corroborating_info_available": True,
                "misleading_context_checked": True,
                "no_child_identifying_details": True,
                "field_verification_required": False
            }
        }
    )
    assert verify_resp.status_code == 200
    assert verify_resp.json()["outcome"] == VerificationOutcomeEnum.CONFIRMED

    # 7. Reviewer generates Official Representation & PDF
    auth_list_resp = client.get("/api/v1/authorities?district=Patna")
    assert auth_list_resp.status_code == 200
    authorities = auth_list_resp.json()
    assert len(authorities) >= 1
    desig_id = authorities[0]["designations"][0]["id"]

    rep_resp = client.post(
        "/api/v1/representations",
        headers={"Authorization": f"Bearer {admin_auth}"},
        json={
            "issue_id": issue_id,
            "designation_id": desig_id,
            "requested_action": "Sanction emergency motor replacement and restore tap water within 7 days.",
            "target_response_days": 15
        }
    )
    assert rep_resp.status_code == 201
    submission_id = rep_resp.json()["id"]
    rep_ref = rep_resp.json()["representation_reference"]
    assert "pdf_document_path" in rep_resp.json()

    # 8. Link official Bihar Sahyog grievance reference
    griev_resp = client.post(
        f"/api/v1/representations/{submission_id}/grievance",
        headers={"Authorization": f"Bearer {admin_auth}"},
        json={
            "portal_name": "Bihar Sahyog",
            "grievance_number": "SAHYOG-BR-2026-99214",
            "source_url": "https://sahyog.bihar.gov.in/Sahyog/Default.aspx"
        }
    )
    assert griev_resp.status_code == 200
    assert griev_resp.json()["grievance_number"] == "SAHYOG-BR-2026-99214"

    # 9. Record Authority Response claiming resolution
    resp_resp = client.post(
        f"/api/v1/representations/{submission_id}/response",
        headers={"Authorization": f"Bearer {admin_auth}"},
        json={
            "response_summary": "DEO Office issued work order #441. Submersible pump replaced by contractor.",
            "action_promised_or_taken": "Replaced 1.5HP submersible motor and flushed pipeline.",
            "is_resolution_claimed": True
        }
    )
    assert resp_resp.status_code == 200

    # Verify status is NOT resolved yet (must be RESOLUTION_UNDER_INDEPENDENT_VERIFICATION)
    issue_status_resp = client.get(f"/api/v1/reports/{tracking_no}")
    assert issue_status_resp.status_code == 200
    assert issue_status_resp.json()["status"] == IssueStatusEnum.RESOLUTION_UNDER_INDEPENDENT_VERIFICATION

    # 10. Independent ground resolution check confirms water is running
    res_verify_resp = client.post(
        f"/api/v1/representations/{issue_id}/verify-resolution",
        headers={"Authorization": f"Bearer {admin_auth}"},
        params={
            "ground_evidence_notes": "Jan Sahayak volunteer visited campus at 11:30 AM. Tap water functional with adequate flow.",
            "is_confirmed_resolved": True
        }
    )
    assert res_verify_resp.status_code == 200
    assert res_verify_resp.json()["new_status"] == IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED

    # Check public status is updated
    final_resp = client.get(f"/api/v1/reports/{tracking_no}")
    assert final_resp.json()["status"] == IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED
    # Ensure reporter name or phone NEVER appears in public response
    assert "Anoop Verma" not in final_resp.text
    assert "9811122233" not in final_resp.text
