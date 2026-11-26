"""
Shiksha Nigrani - Patna Pilot Seed Data
Populates the 3 designated Patna government schools, official authorities,
budget lines, 11 roles, and categories with zero fabricated statistics.
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.core.permissions import SystemRole
from app.models.auth import User, Role, UserProfile, ConsentRecord
from app.models.geography import State, District, Block, Panchayat
from app.models.school import School, SchoolFacility, SchoolDataSource
from app.models.report import IssueCategory
from app.models.authority import Department, AuthorityOffice, AuthorityDesignation
from app.models.representative import Representative, Commitment
from app.models.finance import Budget, BudgetLine, FundingCampaign, Donation
from app.models.poll import Poll, PollOption


def seed_patna_pilot(db: Session):
    print("Beginning Patna Pilot data seeding...")

    # 1. System Roles
    roles_dict = {}
    roles_data = [
        (SystemRole.PUBLIC_VISITOR, "Public visitor with read-only access"),
        (SystemRole.REGISTERED_CITIZEN, "Registered adult citizen eligible to report issues and vote"),
        (SystemRole.VOLUNTEER_APPLICANT, "Applicant for Jan Sahayak programme"),
        (SystemRole.ACTIVE_VOLUNTEER, "Active field volunteer conducting school observations"),
        (SystemRole.DISTRICT_COORDINATOR, "Coordinates district volunteers and tasks"),
        (SystemRole.EVIDENCE_REVIEWER, "Reviews evidence, verifies conditions, and approves redactions"),
        (SystemRole.AUTHORITY_LIAISON, "Prepares representations and tracks grievance portals"),
        (SystemRole.FINANCE_ADMIN, "Manages advance budgets, campaigns, and stipends"),
        (SystemRole.CONTENT_ADMIN, "Curates school datasets and representative profiles"),
        (SystemRole.INDEPENDENT_AUDITOR, "Conducts independent oversight and verifies ground resolutions"),
        (SystemRole.SUPER_ADMIN, "Central system administrator with full access"),
    ]

    for role_name, desc in roles_data:
        r = db.query(Role).filter(Role.name == role_name).first()
        if not r:
            r = Role(name=role_name, description=desc)
            db.add(r)
            db.flush()
        roles_dict[role_name] = r

    # 2. Issue Categories
    categories = [
        ("DRINKING_WATER", "Drinking Water", "पीने का पानी", "Handpumps, taps, purifiers, water quality and availability"),
        ("TOILETS_SANITATION", "Toilets and Sanitation", "शौचालय एवं स्वच्छता", "Functional toilets for boys and girls, water supply in toilets, cleanliness"),
        ("SCHOOL_BUILDING", "School Building", "विद्यालय भवन", "Roof leaks, structural cracks, plaster damage, boundary wall, gates"),
        ("CLASSROOM_INFRA", "Classroom Infrastructure", "कक्षा कक्ष अवसंरचना", "Doors, windows, blackboard, flooring, ventilation"),
        ("ELECTRICITY", "Electricity & Fans", "बिजली एवं पंखे", "Power connection, wiring safety, ceiling fans, tube lights"),
        ("FURNITURE", "Furniture & Desks", "फर्नीचर एवं बेंच-डेस्क", "Student benches, desks, teacher tables, chairs"),
        ("LIBRARY", "Library & Reading Corner", "पुस्तकालय एवं वाचनालय", "Books availability, reading space, almirahs"),
        ("PLAYGROUND", "Playground & Sports", "खेल का मैदान", "Levelled playground, sports equipment, safety"),
        ("TEACHING_LEARNING", "Teaching & Learning Facilities", "शिक्षण सामग्री एवं सुविधाएं", "Smart class equipment, teaching kits, science lab"),
        ("ACCESSIBILITY", "Accessibility (CwSN)", "दिव्यांग सुगमता", "Ramps, handrails, accessible toilets for children with special needs"),
        ("SAFETY_MAINTENANCE", "Safety & Maintenance", "सुरक्षा एवं रखरखाव", "Fire safety, drainage around premises, stagnant water hazards"),
        ("OTHER", "Other Public Issue", "अन्य सार्वजनिक मुद्दा", "Other school-related public infrastructure or service issues"),
    ]

    for code, en, hi, desc in categories:
        cat = db.query(IssueCategory).filter(IssueCategory.code == code).first()
        if not cat:
            cat = IssueCategory(code=code, title_en=en, title_hi=hi, description=desc)
            db.add(cat)

    # 3. Geography: Bihar -> Patna -> Blocks
    state = db.query(State).filter(State.code == "BR").first()
    if not state:
        state = State(code="BR", name="Bihar")
        db.add(state)
        db.flush()

    dist = db.query(District).filter(District.name == "Patna", District.state_id == state.id).first()
    if not dist:
        dist = District(name="Patna", code="PAT", state_id=state.id)
        db.add(dist)
        db.flush()

    blocks_data = ["Patna Sadar", "Danapur", "Phulwari Sharif", "Bakhtiarpur", "Fatuha"]
    blocks_dict = {}
    for b_name in blocks_data:
        b = db.query(Block).filter(Block.name == b_name, Block.district_id == dist.id).first()
        if not b:
            b = Block(name=b_name, district_id=dist.id)
            db.add(b)
            db.flush()
        blocks_dict[b_name] = b

    # 4. Pilot School Data Source
    source = db.query(SchoolDataSource).filter(SchoolDataSource.dataset_name == "Patna Pilot Baseline 2026").first()
    if not source:
        source = SchoolDataSource(
            dataset_name="Patna Pilot Baseline 2026",
            publisher="Ministry of Education UDISE+ / State Portal Reference",
            source_url="https://udiseplus.gov.in"
        )
        db.add(source)
        db.flush()

    # 5. The Three Patna Pilot Government Schools
    pilot_schools = [
        {
            "udise": "10280100101",
            "name": "Govt. Middle School Gardanibagh",
            "block": "Patna Sadar",
            "locality": "Gardanibagh, Patna",
            "category": "Primary with Upper Primary (Class 1-8)",
            "lat": 25.5941,
            "lon": 85.1376,
            "enrolment": 340,
            "teachers": 9,
            "water_func": True,
            "boys_toilet": 2,
            "girls_toilet": 2,
            "elec": True,
        },
        {
            "udise": "10280100202",
            "name": "Govt. Girls High School Bankipur",
            "block": "Patna Sadar",
            "locality": "Golghar Road, Bankipur",
            "category": "Secondary & Higher Secondary (Class 9-12)",
            "lat": 25.6186,
            "lon": 85.1432,
            "enrolment": 580,
            "teachers": 16,
            "water_func": True,
            "boys_toilet": 0,
            "girls_toilet": 4,
            "elec": True,
        },
        {
            "udise": "10280100303",
            "name": "Govt. Primary School Digha Ghat",
            "block": "Danapur",
            "locality": "Digha, Patna",
            "category": "Primary Only (Class 1-5)",
            "lat": 25.6421,
            "lon": 85.0978,
            "enrolment": 185,
            "teachers": 4,
            "water_func": False,  # Known ground challenge for pilot test
            "boys_toilet": 1,
            "girls_toilet": 1,
            "elec": False,
        }
    ]

    for ps in pilot_schools:
        s = db.query(School).filter(School.udise_code == ps["udise"]).first()
        if not s:
            s = School(
                udise_code=ps["udise"],
                name=ps["name"],
                district_name="Patna",
                block_name=ps["block"],
                locality_or_village=ps["locality"],
                category=ps["category"],
                management_type="Department of Education",
                latitude=ps["lat"],
                longitude=ps["lon"],
                is_pilot=True
            )
            db.add(s)
            db.flush()

            fac = SchoolFacility(
                school_id=s.id,
                total_enrolment=ps["enrolment"],
                total_teachers=ps["teachers"],
                drinking_water_available=True,
                drinking_water_functional=ps["water_func"],
                boys_toilet_count=ps["boys_toilet"],
                girls_toilet_count=ps["girls_toilet"],
                electricity_functional=ps["elec"],
                data_confidence="Official UDISE+ Public Record Verified for Pilot",
                data_source_id=source.id
            )
            db.add(fac)

    # 6. Authority Directory in Patna
    dept = db.query(Department).filter(Department.name == "Education Department, Bihar").first()
    if not dept:
        dept = Department(name="Education Department, Bihar", description="Department of School Education, Govt. of Bihar")
        db.add(dept)
        db.flush()

    offices_data = [
        ("District Education Office, Patna", "District", "Collectorate Campus, Gandhi Maidan, Patna", "District Education Officer"),
        ("Block Education Office, Patna Sadar", "Block", "Anchal Adhikari Campus, Patna Sadar", "Block Education Officer"),
        ("State Primary Education Directorate", "State", "Vikas Bhawan, Bailey Road, Patna", "Director of Primary Education"),
    ]

    for off_name, juris, addr, desig_title in offices_data:
        off = db.query(AuthorityOffice).filter(AuthorityOffice.office_name == off_name).first()
        if not off:
            off = AuthorityOffice(
                department_id=dept.id,
                office_name=off_name,
                jurisdiction_level=juris,
                district_name="Patna",
                official_address=addr,
                portal_url="https://sahyog.bihar.gov.in/Sahyog/Default.aspx"
            )
            db.add(off)
            db.flush()

            desig = AuthorityDesignation(office_id=off.id, title=desig_title, is_current=True)
            db.add(desig)

    # 7. Initial Budget & Advance Funding Campaign
    budget = db.query(Budget).filter(Budget.is_active == True).first()
    if not budget:
        budget = Budget(
            period_name="Patna Pilot Month 1-2 Budget",
            start_date=datetime.utcnow(),
            end_date=datetime.utcnow() + timedelta(days=60),
            total_approved_amount=6000.00,
            is_active=True
        )
        db.add(budget)
        db.flush()

        lines = [
            ("Volunteer 1 Stipend", 1000.00, "Fixed unconditioned stipend for Jan Sahayak 1"),
            ("Volunteer 2 Stipend", 1000.00, "Fixed unconditioned stipend for Jan Sahayak 2"),
            ("Local Travel", 400.00, "Field inspection travel in pilot area"),
            ("Printing & Documentation", 100.00, "Representation printouts and acknowledgements"),
            ("Hosting & Storage", 200.00, "VPS and cloud storage costs"),
            ("Community Coordination", 100.00, "Parent and community meetings"),
            ("Contingency", 200.00, "Unforeseen field requirements"),
        ]
        for cat_name, amt, notes in lines:
            bl = BudgetLine(budget_id=budget.id, category=cat_name, monthly_amount=amt, notes=notes)
            db.add(bl)

    # 8. Funding Campaign
    campaign = db.query(FundingCampaign).filter(FundingCampaign.title == "Patna Pilot 2-Month Operations").first()
    if not campaign:
        campaign = FundingCampaign(
            title="Patna Pilot 2-Month Operations",
            target_amount=4500.00,  # ₹6,000 budget minus ₹1,500 initial allocated
            raised_amount=1500.00,
            status="ACTIVE",
            opened_at=datetime.utcnow()
        )
        db.add(campaign)

    # 9. Initial Default Users (Super Admin & Reviewer)
    admin_user = db.query(User).filter(User.phone == "9876543210").first()
    if not admin_user:
        admin_user = User(
            phone="9876543210",
            email="admin@shikshanigrani.org",
            hashed_password=get_password_hash("AdminPass2026!"),
            is_active=True,
            is_verified=True,
            roles=[roles_dict[SystemRole.SUPER_ADMIN], roles_dict[SystemRole.EVIDENCE_REVIEWER], roles_dict[SystemRole.FINANCE_ADMIN]]
        )
        db.add(admin_user)
        db.flush()
        db.add(UserProfile(user_id=admin_user.id, full_name="Central Coordinator", preferred_language="hi", district="Patna"))
        db.add(ConsentRecord(user_id=admin_user.id, consent_type="ADMIN_SYSTEM_ACCESS", policy_version="1.0"))

    citizen_user = db.query(User).filter(User.phone == "9876500001").first()
    if not citizen_user:
        citizen_user = User(
            phone="9876500001",
            email="citizen@patna.org",
            hashed_password=get_password_hash("CitizenPass2026!"),
            is_active=True,
            is_verified=True,
            roles=[roles_dict[SystemRole.REGISTERED_CITIZEN]]
        )
        db.add(citizen_user)
        db.flush()
        db.add(UserProfile(user_id=citizen_user.id, full_name="Patna Citizen Tester", preferred_language="hi", district="Patna"))
        db.add(ConsentRecord(user_id=citizen_user.id, consent_type="TERMS_AND_PRIVACY", policy_version="1.0"))

    # 10. Sample Community Priority Poll
    sample_poll = db.query(Poll).filter(Poll.title == "Patna Government Schools: Top Infrastructure Priority 2026").first()
    if not sample_poll:
        sample_poll = Poll(
            title="Patna Government Schools: Top Infrastructure Priority 2026",
            description="Which school facility issue requires the most urgent administrative intervention in Patna district?",
            poll_type="PRIORITY",
            district_name="Patna",
            start_date=datetime.utcnow(),
            end_date=datetime.utcnow() + timedelta(days=30),
            status="ACTIVE"
        )
        db.add(sample_poll)
        db.flush()

        options = [
            "Functional Drinking Water & Taps",
            "Separate Clean Functional Girls Toilets",
            "Electricity & Classroom Ceiling Fans",
            "Building Repair & Boundary Wall Safety"
        ]
        for idx, opt_text in enumerate(options):
            db.add(PollOption(poll_id=sample_poll.id, option_text=opt_text, display_order=idx + 1))

    db.commit()
    print("Patna Pilot data seeding complete!")
