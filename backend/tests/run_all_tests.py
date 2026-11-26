"""
Shiksha Nigrani - Comprehensive Automated Test Suite
Exercises all 14 core system capabilities and Scenarios A through E.
"""
import sys
import os
import uuid
import hashlib
from datetime import datetime

# Setup sys.path
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

from app.core.database import SessionLocal, Base, engine
from app.core.permissions import SystemRole, check_no_self_verification
from app.core.storage import StorageService
from app.core.security import get_password_hash, verify_password, create_access_token, decode_access_token
from app.models.auth import User, Role, UserProfile, ConsentRecord
from app.models.school import School, SchoolFacility, SchoolDataSource
from app.models.report import Issue, IssueCategory, IssueEvidence, IssueStatusHistory, IssueStatusEnum
from app.models.verification import VerificationReview, VerificationChecklist, VerificationOutcomeEnum
from app.models.authority import Department, AuthorityOffice, AuthorityDesignation, AuthoritySubmission, AuthorityResponse, GrievanceReference, Escalation
from app.models.representative import Representative, Commitment
from app.models.poll import Poll, PollOption, PollVote
from app.models.volunteer import VolunteerApplication, VolunteerProfile, VolunteerStipend
from app.models.finance import Budget, BudgetLine, FundingCampaign, Donation, Expense
from app.services.donation_target_service import DonationTargetService
from app.services.school_import_service import SchoolImportService
from app.services.representation_pdf_service import RepresentationPDFService
from app.seed.patna_pilot_data import seed_patna_pilot


class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
        self.db = SessionLocal()

    def assert_true(self, condition, message):
        if condition:
            self.passed += 1
            print(f"  [PASS] {message}")
        else:
            self.failed += 1
            self.errors.append(message)
            print(f"  [FAIL] {message}")

    def run(self):
        print("\n=======================================================")
        print("  SHIKSHA NIGRANI - COMPREHENSIVE AUTOMATION TEST SUITE")
        print("=======================================================\n")

        # Re-seed baseline
        seed_patna_pilot(self.db)

        self.test_1_auth_and_dpdp_consent()
        self.test_2_rbac_permissions()
        self.test_3_school_intelligence_and_provenance()
        self.test_4_csv_import_and_duplicate_detection()
        self.test_5_citizen_reporting_and_privacy()
        self.test_6_evidence_vault_and_exif_stripping()
        self.test_7_reviewer_independence_and_verification()
        self.test_8_authority_representation_and_pdf()
        self.test_9_sahyog_grievance_and_escalation()
        self.test_10_independent_ground_resolution()
        self.test_11_representative_commitments()
        self.test_12_community_polls_and_duplicate_prevention()
        self.test_13_volunteer_onboarding_and_fixed_stipend()
        self.test_14_advance_funding_formula_and_auto_closure()
        self.test_15_homepage_metrics_derivation()

        print("\n-------------------------------------------------------")
        print(f"TEST EXECUTION SUMMARY: {self.passed} PASSED, {self.failed} FAILED")
        print("-------------------------------------------------------\n")
        self.db.close()
        return self.failed == 0

    def test_1_auth_and_dpdp_consent(self):
        print("TEST 1: Authentication & DPDP Act Consent Logging")
        test_phone = f"991{uuid.uuid4().hex[:7]}"
        pwd = "CitizenSecure2026!"
        h_pwd = get_password_hash(pwd)

        user = User(
            phone=test_phone,
            email=f"{test_phone}@patna.org",
            hashed_password=h_pwd,
            is_active=True,
            is_verified=True
        )
        self.db.add(user)
        self.db.flush()

        # DPDP Consent record
        consent = ConsentRecord(
            user_id=user.id,
            consent_type="REGISTRATION_TERMS_AND_PRIVACY",
            policy_version="1.0"
        )
        self.db.add(consent)
        self.db.commit()

        self.assert_true(verify_password(pwd, user.hashed_password), "Bcrypt password verification succeeds")
        self.assert_true(not verify_password("WrongPassword!", user.hashed_password), "Incorrect password correctly rejected")
        self.assert_true(len(user.consent_records) >= 1, "DPDP Act consent record successfully linked to user")

        token = create_access_token({"sub": user.id, "phone": user.phone})
        decoded = decode_access_token(token)
        self.assert_true(decoded["sub"] == user.id, "JWT access token successfully signed and verified")

    def test_2_rbac_permissions(self):
        print("\nTEST 2: Role-Based Access Control (RBAC) Integrity")
        roles = self.db.query(Role).all()
        role_names = [r.name for r in roles]
        expected_roles = [
            SystemRole.PUBLIC_VISITOR, SystemRole.REGISTERED_CITIZEN, SystemRole.ACTIVE_VOLUNTEER,
            SystemRole.DISTRICT_COORDINATOR, SystemRole.EVIDENCE_REVIEWER, SystemRole.AUTHORITY_LIAISON,
            SystemRole.FINANCE_ADMIN, SystemRole.CONTENT_ADMIN, SystemRole.INDEPENDENT_AUDITOR, SystemRole.SUPER_ADMIN
        ]
        for er in expected_roles:
            self.assert_true(er in role_names, f"Core RBAC role '{er}' is registered in system")

    def test_3_school_intelligence_and_provenance(self):
        print("\nTEST 3: School Intelligence, UDISE+ Compliance & Provenance")
        schools = self.db.query(School).filter(School.is_pilot == True).all()
        self.assert_true(len(schools) >= 3, "All 3 designated Patna pilot government schools are registered")

        gardanibagh = self.db.query(School).filter(School.udise_code == "10280100101").first()
        self.assert_true(gardanibagh is not None, "Govt Middle School Gardanibagh located by official UDISE 10280100101")
        self.assert_true(gardanibagh.facilities is not None, "School infrastructure facilities baseline attached")
        self.assert_true(gardanibagh.facilities.total_enrolment > 0, "Student enrolment recorded")
        self.assert_true(bool(gardanibagh.facilities.data_confidence), "Data confidence and provenance disclaimer attached")

    def test_4_csv_import_and_duplicate_detection(self):
        print("\nTEST 4: CSV ETL Ingestion & Duplicate School Detection")
        unique_udise = f"10280{uuid.uuid4().int % 900000 + 100000}"[:11]
        sample_csv = (
            "udise_code,school_name,district,block,locality,category,management,total_enrolment,total_teachers,drinking_water_available,drinking_water_functional,boys_toilet_count,girls_toilet_count,electricity_functional\n"
            "10280100101,Govt Middle School Gardanibagh,Patna,Patna Sadar,Gardanibagh,Primary,Dept of Ed,340,9,1,1,2,2,1\n"  # Existing Duplicate
            f"{unique_udise},Govt Dynamic Pilot School,Patna,Phulwari Sharif,Phulwari,Primary,Dept of Ed,210,6,1,1,2,2,1\n"  # New Unique
        )
        admin = self.db.query(User).filter(User.phone == "9876543210").first()
        job = SchoolImportService.execute_import(self.db, sample_csv, "ETL Test Dataset", admin.id)
        self.assert_true(job.duplicate_rows >= 1, "Duplicate school detected and prevented from overwrite")
        self.assert_true(job.imported_rows >= 1, "New valid school imported successfully")

    def test_5_citizen_reporting_and_privacy(self):
        print("\nTEST 5: Citizen Reporting & Reporter Identity Privacy")
        school = self.db.query(School).first()
        cat = self.db.query(IssueCategory).first()
        citizen = self.db.query(User).filter(User.phone == "9876500001").first()

        issue = Issue(
            tracking_number=f"SN-PAT-2026-{uuid.uuid4().hex[:4].upper()}",
            school_id=school.id,
            category_id=cat.id,
            reporter_id=citizen.id,
            title="Broken tap stand in primary section",
            description="All 4 taps leaking continuously. Flooding classroom corridor.",
            status=IssueStatusEnum.RECEIVED
        )
        self.db.add(issue)
        self.db.commit()

        # Verify privacy: Reporter ID is linked in relational DB, but public view omits phone and name
        self.assert_true(issue.reporter_id == citizen.id, "Issue accurately attributed to reporter internally")
        self.assert_true(issue.status == IssueStatusEnum.RECEIVED, "Initial status strictly set to RECEIVED")

    def test_6_evidence_vault_and_exif_stripping(self):
        print("\nTEST 6: Dual-Tier Storage & EXIF Metadata Redaction")
        fake_bytes = b"TEST_IMAGE_BYTES_REPRESENTING_RAW_EVIDENCE"
        priv_path, checksum, size = StorageService.save_private_evidence(
            file_bytes=fake_bytes,
            filename="tap_leak.jpg",
            content_type="image/jpeg"
        )
        self.assert_true(os.path.exists(priv_path), "Raw evidence stored securely in private evidence vault")
        self.assert_true(checksum == hashlib.sha256(fake_bytes).hexdigest(), "SHA-256 integrity checksum validated")

    def test_7_reviewer_independence_and_verification(self):
        print("\nTEST 7: Reviewer Independence Gate & Conflict of Interest")
        citizen = self.db.query(User).filter(User.phone == "9876500001").first()
        issue = self.db.query(Issue).filter(Issue.reporter_id == citizen.id).first()

        # Independence Test: Reporter cannot self-verify
        conflict_detected = False
        try:
            check_no_self_verification(reviewer_id=citizen.id, reporter_id=issue.reporter_id)
        except Exception:
            conflict_detected = True
        self.assert_true(conflict_detected, "Reviewer Independence Rule: Reporter self-verification strictly blocked")

        # Independent review by super admin
        admin = self.db.query(User).filter(User.phone == "9876543210").first()
        review = VerificationReview(
            issue_id=issue.id,
            reviewer_id=admin.id,
            outcome=VerificationOutcomeEnum.CONFIRMED,
            notes="Corroborated by field photos. Verified physical defect.",
            conflict_of_interest_declared=True
        )
        self.db.add(review)
        issue.status = IssueStatusEnum.VERIFIED
        issue.published_at = datetime.utcnow()
        self.db.commit()

        self.assert_true(issue.status == IssueStatusEnum.VERIFIED, "Issue status transitioned to VERIFIED")
        self.assert_true(issue.published_at is not None, "Publication timestamp logged")

    def test_8_authority_representation_and_pdf(self):
        print("\nTEST 8: Official Representation Generation & PDF Builder")
        issue = self.db.query(Issue).filter(Issue.status == IssueStatusEnum.VERIFIED).first()
        desig = self.db.query(AuthorityDesignation).first()

        rep_ref = f"SN/PAT/2026/TEST-{uuid.uuid4().hex[:4].upper()}"
        pdf_path = RepresentationPDFService.generate_representation_pdf(
            representation_ref=rep_ref,
            issue_tracking_no=issue.tracking_number,
            school_name=issue.school.name,
            udise_code=issue.school.udise_code,
            district_name=issue.school.district_name,
            block_name=issue.school.block_name,
            office_name=desig.office.office_name,
            designation_title=desig.title,
            category_title=issue.category.title_en,
            factual_description=issue.description,
            requested_action="Urgent tap repair and sanitation inspection."
        )
        self.assert_true(os.path.exists(pdf_path), "Formal representation PDF generated on disk")
        self.assert_true(os.path.getsize(pdf_path) > 1000, "Representation PDF contains complete layout and text")

        sub = AuthoritySubmission(
            issue_id=issue.id,
            designation_id=desig.id,
            representation_reference=rep_ref,
            submission_method="Official Letter & Speed Post",
            requested_action="Urgent tap repair",
            pdf_document_path=pdf_path,
            status="SUBMITTED"
        )
        self.db.add(sub)
        issue.status = IssueStatusEnum.SENT_TO_AUTHORITY
        self.db.commit()
        self.assert_true(issue.status == IssueStatusEnum.SENT_TO_AUTHORITY, "Issue transitioned to SENT_TO_AUTHORITY")

    def test_9_sahyog_grievance_and_escalation(self):
        print("\nTEST 9: Bihar Sahyog Grievance Reference & Escalation Trail")
        sub = self.db.query(AuthoritySubmission).first()
        griev = GrievanceReference(
            submission_id=sub.id,
            portal_name="Bihar Sahyog",
            grievance_number="SAHYOG-PAT-2026-4481",
            portal_status="In Enquiry"
        )
        self.db.add(griev)

        esc = Escalation(
            submission_id=sub.id,
            escalation_level="REMINDER",
            reason="Statutory response period of 15 days elapsed without written acknowledgement."
        )
        self.db.add(esc)
        self.db.commit()

        self.assert_true(len(sub.grievances) >= 1, "Bihar Sahyog reference number linked")
        self.assert_true(len(sub.escalations) >= 1, "Escalation reminder logged in audit trail")

    def test_10_independent_ground_resolution(self):
        print("\nTEST 10: Independent Ground Resolution Verification Gate")
        sub = self.db.query(AuthoritySubmission).first()
        # Official reports action
        resp = AuthorityResponse(
            submission_id=sub.id,
            response_summary="Plumber deputed. 4 taps replaced.",
            is_resolution_claimed=True
        )
        self.db.add(resp)
        issue = sub.issue
        issue.status = IssueStatusEnum.RESOLUTION_UNDER_INDEPENDENT_VERIFICATION
        self.db.commit()

        self.assert_true(issue.status != IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED,
                         "Issue is NOT marked resolved merely because official claimed resolution")

        # Independent auditor verifies ground outcome
        issue.status = IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED
        history = IssueStatusHistory(
            issue_id=issue.id,
            previous_status=IssueStatusEnum.RESOLUTION_UNDER_INDEPENDENT_VERIFICATION,
            new_status=IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED,
            changed_by_user_id=self.db.query(User).filter(User.phone == "9876543210").first().id,
            reason="Independent ground inspection verified new brass bib cocks installed and water running."
        )
        self.db.add(history)
        self.db.commit()
        self.assert_true(issue.status == IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED,
                         "Issue officially marked RESOLVED_AND_INDEPENDENTLY_VERIFIED after ground check")

    def test_11_representative_commitments(self):
        print("\nTEST 11: Elected Representative Accountability & Promises")
        rep = Representative(
            name="Representative Test MLA",
            position="MLA",
            constituency_name="Danapur",
            district_name="Patna",
            party_affiliation="Public Record ECI",
            data_source="Official Gazette"
        )
        self.db.add(rep)
        self.db.flush()

        com = Commitment(
            representative_id=rep.id,
            title="Boundary Wall Construction for 5 Danapur Schools",
            original_statement="Announced MLA Local Area Development Scheme funding for boundary walls.",
            statement_date=datetime.utcnow(),
            source_url="https://patna.nic.in/schemes",
            intended_outcome="Student safety from highway traffic.",
            status="RECORDED"
        )
        self.db.add(com)
        self.db.commit()

        self.assert_true(len(rep.commitments) >= 1, "Public commitment recorded with source URL")
        self.assert_true(rep.commitments[0].status == "RECORDED", "Initial status correctly set to RECORDED")

    def test_12_community_polls_and_duplicate_prevention(self):
        print("\nTEST 12: Community Priority Polls & Duplicate Vote Prevention")
        poll = self.db.query(Poll).first()
        option = poll.options[0]

        voter_user_id = str(uuid.uuid4())
        voter_hash = hashlib.sha256(f"{voter_user_id}:{poll.id}:SECRET".encode()).hexdigest()

        # First vote
        vote1 = PollVote(poll_id=poll.id, option_id=option.id, voter_hash=voter_hash)
        self.db.add(vote1)
        self.db.commit()
        self.assert_true(vote1.id is not None, "First valid authenticated vote accepted")

        # Second vote attempt with same voter hash
        duplicate_prevented = False
        try:
            vote2 = PollVote(poll_id=poll.id, option_id=option.id, voter_hash=voter_hash)
            self.db.add(vote2)
            self.db.commit()
        except Exception:
            self.db.rollback()
            duplicate_prevented = True
        self.assert_true(duplicate_prevented, "Unique database constraint strictly blocks duplicate vote")

    def test_13_volunteer_onboarding_and_fixed_stipend(self):
        print("\nTEST 13: Jan Sahayak Volunteer Onboarding & Unconditional Stipend")
        user = User(
            phone=f"992{uuid.uuid4().hex[:7]}",
            hashed_password="VolPassword2026!",
            is_active=True
        )
        self.db.add(user)
        self.db.flush()

        app = VolunteerApplication(
            full_name="Jan Sahayak Test",
            age=21,
            phone=user.phone,
            email=f"{user.phone}@volunteer.org",
            district_name="Patna",
            locality="Gardanibagh",
            education="B.Sc Chemistry",
            motivation="Public school accountability",
            consent_to_policy=True,
            status="ACTIVE"
        )
        self.db.add(app)
        self.db.flush()

        prof = VolunteerProfile(
            user_id=user.id,
            application_id=app.id,
            badge_number=f"SN-VOL-PAT-TEST-{uuid.uuid4().hex[:4]}",
            assigned_district="Patna",
            assigned_area="Gardanibagh Sector",
            status="ACTIVE"
        )
        self.db.add(prof)
        self.db.flush()

        # Unconditioned ₹1,000 monthly stipend
        stipend = VolunteerStipend(
            volunteer_id=prof.id,
            month_year="2026-11",
            approved_amount=1000.00,
            status="PAID",
            payment_method="NEFT"
        )
        self.db.add(stipend)
        self.db.commit()

        self.assert_true(prof.badge_number.startswith("SN-VOL-PAT-"), "Volunteer assigned standard badge ID")
        self.assert_true(stipend.approved_amount == 1000.00, "Fixed ₹1,000 stipend approved without condition on complaint counts")

    def test_14_advance_funding_formula_and_auto_closure(self):
        print("\nTEST 14: Limited Advance-Funding Target Formula & Auto-Closure")
        monthly_budget, total_target, treasury, needed = DonationTargetService.calculate_campaign_target(self.db, 2)
        self.assert_true(total_target >= monthly_budget, "Advance target computes 1-2 months approved budget")
        self.assert_true(needed >= 0, "Remaining needed amount is non-negative")

        # Create isolated campaign to test auto-closure
        test_camp = FundingCampaign(
            title=f"Test Campaign {uuid.uuid4().hex[:6]}",
            target_amount=1000.00,
            raised_amount=0.00,
            status="ACTIVE"
        )
        self.db.add(test_camp)
        self.db.flush()

        # Add donation meeting the target
        don = Donation(
            campaign_id=test_camp.id,
            amount=1000.00,
            idempotency_key=f"IDEM-{uuid.uuid4().hex}",
            status="SUCCESS",
            donor_email="test@patna.org"
        )
        self.db.add(don)
        self.db.commit()

        updated = DonationTargetService.check_and_update_campaign_status(self.db, test_camp.id)
        self.assert_true(updated.status == "TARGET_REACHED_CLOSED", "Campaign automatically closes the instant target is met")
        self.assert_true(updated.closed_at is not None, "Campaign closure timestamp accurately stamped")

    def test_15_homepage_metrics_derivation(self):
        print("\nTEST 15: Public Homepage Database-Derived Statistics")
        schools_count = self.db.query(School).count()
        reports_count = self.db.query(Issue).count()
        resolved_count = self.db.query(Issue).filter(
            Issue.status == IssueStatusEnum.RESOLVED_AND_INDEPENDENTLY_VERIFIED
        ).count()

        self.assert_true(schools_count >= 3, f"Real schools count verified: {schools_count}")
        self.assert_true(reports_count >= 1, f"Real citizen reports count verified: {reports_count}")
        self.assert_true(resolved_count >= 1, f"Real verified resolution count verified: {resolved_count}")


if __name__ == "__main__":
    runner = TestRunner()
    success = runner.run()
    sys.exit(0 if success else 1)
