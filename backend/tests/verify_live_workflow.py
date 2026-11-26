"""
Shiksha Nigrani - Live End-to-End Vertical Workflow Verification Script
Tests all 10 steps of the primary civic workflow against an active FastAPI server over real HTTP:
1. Citizen registration
2. School search
3. Issue submission
4. Secure evidence upload
5. Human verification review (with independence gate)
6. Authority identification
7. Official representation (PDF generation)
8. Response tracking (grievance ref + authority response)
9. Independent ground resolution verification
10. Public status update (timeline + dashboard statistics)
"""
import sys
import os
import time
import subprocess
import io
import httpx

SERVER_URL = "http://127.0.0.1:8000"

def log_step(step_num: int, title: str):
    print(f"\n{'='*70}\nSTEP {step_num}: {title}\n{'='*70}")

def main():
    print("Starting Shiksha Nigrani Live Workflow Verification...")

    # 0. Ensure server is running or start it
    server_process = None
    client = httpx.Client(timeout=10.0)
    try:
        r = client.get(f"{SERVER_URL}/health")
        if r.status_code == 200:
            print("FastAPI server is already running on 127.0.0.1:8000.")
    except Exception:
        print("Starting FastAPI server on 127.0.0.1:8000...")
        env = os.environ.copy()
        python_exe = sys.executable
        server_process = subprocess.Popen(
            [python_exe, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
            cwd=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            env=env
        )
        # Wait for server to boot
        started = False
        for _ in range(30):
            try:
                r = client.get(f"{SERVER_URL}/health")
                if r.status_code == 200:
                    started = True
                    break
            except Exception:
                time.sleep(0.5)
        if not started:
            print("FATAL: Failed to start FastAPI server.")
            if server_process:
                server_process.kill()
            sys.exit(1)
        print("FastAPI server successfully started!")

    try:
        # STEP 1: Citizen Registration
        log_step(1, "Citizen Registration with DPDPA 2023 Consent")
        unique_phone = f"98{int(time.time()) % 100000000:08d}"
        citizen_payload = {
            "phone": unique_phone,
            "password": "CitizenSecure2026!",
            "full_name": "Ramesh Kumar Gupta",
            "preferred_language": "hi",
            "district": "Patna",
            "block": "Patna Sadar",
            "consent_given": True
        }
        res = client.post(f"{SERVER_URL}/api/v1/auth/register", json=citizen_payload)
        assert res.status_code == 201, f"Reg failed: {res.text}"
        citizen_data = res.json()
        citizen_token = citizen_data["access_token"]
        citizen_id = citizen_data["user_id"]
        citizen_headers = {"Authorization": f"Bearer {citizen_token}"}
        print(f"Citizen registered successfully! User ID: {citizen_id}, Phone: {unique_phone}")

        # Login as Admin for reviewer actions
        login_res = client.post(
            f"{SERVER_URL}/api/v1/auth/login",
            json={"phone_or_email": "9876543210", "password": "AdminPass2026!"}
        )
        assert login_res.status_code == 200, f"Admin login failed: {login_res.text}"
        admin_token = login_res.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        print("Super Admin logged in successfully.")

        # STEP 2: School Search
        log_step(2, "School Search by UDISE and Name")
        schools_res = client.get(f"{SERVER_URL}/api/v1/schools?query=Gardanibagh")
        assert schools_res.status_code == 200, f"School search failed: {schools_res.text}"
        schools = schools_res.json()
        assert len(schools) > 0, "No school found matching Gardanibagh"
        school = schools[0]
        school_id = school["id"]
        school_name = school["name"]
        print(f"Selected School: {school_name} (UDISE: {school['udise_code']}, ID: {school_id})")

        # Category fetch
        cat_res = client.get(f"{SERVER_URL}/api/v1/reports/categories")
        assert cat_res.status_code == 200
        categories = cat_res.json()
        water_cat = next((c for c in categories if "water" in c["title_en"].lower()), categories[0])
        category_id = water_cat["id"]
        print(f"Selected Category: {water_cat['title_en']} (ID: {category_id})")

        # STEP 3: Issue Submission
        log_step(3, "Citizen Submits Report with Declarations")
        report_payload = {
            "school_id": school_id,
            "category_id": category_id,
            "title": "Submersible pump failure causing total tap water cut-off",
            "description": "Drinking water taps are completely dry for 10 days. Students are forced to drink unboiled well water outside school boundary.",
            "location_within_school": "Primary wing drinking water station",
            "is_ongoing": True,
            "reporter_declaration": True
        }
        report_res = client.post(f"{SERVER_URL}/api/v1/reports", json=report_payload, headers=citizen_headers)
        assert report_res.status_code == 201, f"Report submission failed: {report_res.text}"
        report_data = report_res.json()
        issue_id = report_data["id"]
        tracking_number = report_data["tracking_number"]
        print(f"Issue Submitted! Tracking Number: {tracking_number}, Status: {report_data['status']}")
        assert report_data["status"] == "RECEIVED"

        # STEP 4: Secure Evidence Upload
        log_step(4, "Secure Upload to Private Evidence Vault")
        fake_jpeg = (
            b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07"
            b"\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.' \",#\x1c\x1c"
            b"(7),01444\x1f'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01"
            b"\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xbf\x00\xff\xd9"
        )
        files = {"file": ("dry_taps.jpg", io.BytesIO(fake_jpeg), "image/jpeg")}
        upload_res = client.post(f"{SERVER_URL}/api/v1/reports/{issue_id}/upload-evidence", files=files, headers=citizen_headers)
        assert upload_res.status_code == 200, f"Evidence upload failed: {upload_res.text}"
        evidence_data = upload_res.json()
        print(f"Evidence Vaulted! ID: {evidence_data['evidence_id']}, Checksum: {evidence_data['checksum_sha256'][:16]}..., Approval: {evidence_data['public_approval_status']}")
        assert evidence_data["public_approval_status"] == "PENDING_MODERATION"

        # STEP 5: Reviewer Independence Gate & Human Verification
        log_step(5, "Reviewer Verification & Conflict of Interest Checks")
        # 5a. Verify that the reporting citizen CANNOT verify their own report
        self_verify = client.post(
            f"{SERVER_URL}/api/v1/verification/{issue_id}/review",
            json={
                "outcome": "CONFIRMED",
                "notes": "Self verification attempt",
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
            },
            headers=citizen_headers
        )
        assert self_verify.status_code in [403], f"Expected 403 for self-verification, got {self_verify.status_code}"
        print("Self-verification strictly blocked by RBAC and independence rules [PASS].")

        # 5b. Authorized Reviewer verifies the issue
        review_res = client.post(
            f"{SERVER_URL}/api/v1/verification/{issue_id}/review",
            json={
                "outcome": "CONFIRMED",
                "notes": "Verified against Gardanibagh campus layout. Evidence photo confirms dry pipeline. No children visible.",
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
            },
            headers=admin_headers
        )
        assert review_res.status_code == 200, f"Review failed: {review_res.text}"
        print(f"Issue Verified! Outcome: {review_res.json()['outcome']}")

        # STEP 6: Authority Identification
        log_step(6, "Authority Identification for Official Submission")
        auth_res = client.get(f"{SERVER_URL}/api/v1/authorities?district=Patna")
        assert auth_res.status_code == 200
        authorities = auth_res.json()
        assert len(authorities) > 0, "No authorities found"
        deo = next((a for a in authorities if "district" in a["office_name"].lower()), authorities[0])
        desig = deo["designations"][0]
        desig_id = desig["id"]
        print(f"Identified Authority: {deo['office_name']} -> {desig['title']} (ID: {desig_id})")

        # STEP 7: Official Representation Generation & PDF Dispatch
        log_step(7, "Generate Official Representation & PDF")
        rep_res = client.post(
            f"{SERVER_URL}/api/v1/representations",
            json={
                "issue_id": issue_id,
                "designation_id": desig_id,
                "requested_action": "Sanction urgent repair/replacement of submersible pump and ensure potable water within 5 days.",
                "target_response_days": 15
            },
            headers=admin_headers
        )
        assert rep_res.status_code == 201, f"Representation creation failed: {rep_res.text}"
        rep_data = rep_res.json()
        submission_id = rep_data["id"]
        rep_ref = rep_data["representation_reference"]
        pdf_path = rep_data.get("pdf_document_path")
        print(f"Representation Drafted & Dispatched! Ref: {rep_ref}")
        print(f"Generated PDF File: {pdf_path}")
        assert pdf_path and os.path.exists(pdf_path), "Representation PDF file was not created on disk!"

        # STEP 8: Response Tracking & Bihar Grievance Registration
        log_step(8, "Link Grievance Reference & Authority Response")
        # 8a. Link grievance number
        griev_res = client.post(
            f"{SERVER_URL}/api/v1/representations/{submission_id}/grievance",
            json={
                "portal_name": "Bihar Sahyog",
                "grievance_number": f"SAHYOG-PAT-{int(time.time()) % 100000}",
                "source_url": "https://sahyog.bihar.gov.in"
            },
            headers=admin_headers
        )
        assert griev_res.status_code == 200
        print(f"Bihar Sahyog Grievance Linked: {griev_res.json()['grievance_number']}")

        # 8b. Authority responds claiming repair has completed
        resp_res = client.post(
            f"{SERVER_URL}/api/v1/representations/{submission_id}/response",
            json={
                "response_summary": "DEO Patna dispatched PHED technician under work order #812. Pump motor replaced.",
                "action_promised_or_taken": "Replaced burned pump capacitor and tested water pressure.",
                "is_resolution_claimed": True
            },
            headers=admin_headers
        )
        assert resp_res.status_code == 200
        print("Authority response logged claiming resolution.")

        # Check status is NOT marked resolved yet
        status_check = client.get(f"{SERVER_URL}/api/v1/reports/{tracking_number}")
        assert status_check.status_code == 200
        current_st = status_check.json()["status"]
        print(f"Current Issue Status: {current_st}")
        assert current_st == "RESOLUTION_UNDER_INDEPENDENT_VERIFICATION", (
            f"Expected RESOLUTION_UNDER_INDEPENDENT_VERIFICATION, got {current_st}"
        )
        print("Status is correctly held in RESOLUTION_UNDER_INDEPENDENT_VERIFICATION pending ground check [PASS].")

        # STEP 9: Independent Ground Resolution Verification
        log_step(9, "Independent Ground Resolution Verification by Jan Sahayak Volunteer")
        res_verify_res = client.post(
            f"{SERVER_URL}/api/v1/representations/{issue_id}/verify-resolution",
            params={
                "ground_evidence_notes": "Volunteer Priya Sharma conducted on-site physical inspection. Water taps are operating with normal flow. Clean drinking water restored for all students.",
                "is_confirmed_resolved": True
            },
            headers=admin_headers
        )
        assert res_verify_res.status_code == 200, f"Ground verification failed: {res_verify_res.text}"
        new_status = res_verify_res.json()["new_status"]
        print(f"Ground Verification Outcome: {new_status}")
        assert new_status == "RESOLVED_AND_INDEPENDENTLY_VERIFIED"

        # STEP 10: Public Status Update & Privacy Assurance
        log_step(10, "Public Status Update, Privacy Assurance & Public Analytics")
        public_issue = client.get(f"{SERVER_URL}/api/v1/reports/{tracking_number}")
        assert public_issue.status_code == 200
        pub_json = public_issue.json()
        assert pub_json["status"] == "RESOLVED_AND_INDEPENDENTLY_VERIFIED"
        print(f"Public Issue Final Status: {pub_json['status']}")
        print(f"Public Status History Entries: {len(pub_json['status_history'])}")

        # Ensure citizen private identity (name, phone) is NEVER leaked in public JSON
        raw_text = public_issue.text
        assert "Ramesh Kumar Gupta" not in raw_text, "Privacy breach: Citizen name leaked in public API!"
        assert unique_phone not in raw_text, "Privacy breach: Citizen phone leaked in public API!"
        print("Privacy check passed: No citizen PII is exposed publicly [PASS].")

        # Check public statistics
        stats_res = client.get(f"{SERVER_URL}/api/v1/analytics/metrics")
        assert stats_res.status_code == 200
        stats = stats_res.json()
        print(f"Public Analytics: Schools: {stats['schools_listed']}, Reports: {stats['reports_received']}, Verified Resolved: {stats['issues_independently_resolved']}")
        assert stats["issues_independently_resolved"] >= 1, "Public stats did not increment verified resolutions"

        print("\n" + "#"*70)
        print("SUCCESS: ALL 10 STEPS OF THE PRIMARY CIVIC WORKFLOW COMPLETED & VERIFIED OVER LIVE HTTP!")
        print("#"*70)

    finally:
        if server_process:
            print("Stopping background server...")
            server_process.kill()

if __name__ == "__main__":
    main()
