"""
Shiksha Nigrani - Scenario D: Representative Commitments & Community Polls
"""
from datetime import datetime


def test_scenario_d_representatives_and_community_polls(client, admin_token, citizen_token, db_session):
    admin_auth, _ = admin_token
    cit_auth, cit_id = citizen_token

    # 1. Create a representative
    from app.models.representative import Representative
    rep = Representative(
        name="Shri Nitin Nabin",
        position="Member of Legislative Assembly (MLA)",
        constituency_name="Bankipur",
        district_name="Patna",
        party_affiliation="Authoritative Public Record (ECI 2020)",
        official_profile_url="http://vidhansabha.bih.nic.in/member_profile.aspx"
    )
    db_session.add(rep)
    db_session.commit()
    rep_id = rep.id

    # 2. Record publicly documented commitment
    com_resp = client.post(
        "/api/v1/representatives/commitments",
        headers={"Authorization": f"Bearer {admin_auth}"},
        json={
            "representative_id": rep_id,
            "title": "Solar Roof Power & Safe Tap Water for Bankipur Government Schools",
            "original_statement": "In the district development meeting, announced fund allocation for solar rooftop power in 10 urban schools.",
            "statement_date": datetime.utcnow().isoformat(),
            "source_url": "https://prdbihar.gov.in/press_release_patna_2026.pdf",
            "intended_outcome": "Uninterrupted power for classroom fans and drinking water pumps."
        }
    )
    assert com_resp.status_code == 201

    # 3. Fetch representative public profile
    rep_resp = client.get(f"/api/v1/representatives/{rep_id}")
    assert rep_resp.status_code == 200
    assert rep_resp.json()["commitments_count"] >= 1
    assert "Solar Roof Power" in rep_resp.json()["commitments"][0]["title"]

    # 4. Community Priority Poll
    polls_resp = client.get("/api/v1/polls")
    assert polls_resp.status_code == 200
    polls = polls_resp.json()
    assert len(polls) >= 1
    target_poll = polls[0]
    poll_id = target_poll["id"]
    option_id = target_poll["options"][0]["id"]

    # 5. Citizen casts vote
    vote_resp = client.post(
        f"/api/v1/polls/{poll_id}/vote",
        headers={"Authorization": f"Bearer {cit_auth}"},
        json={"option_id": option_id}
    )
    assert vote_resp.status_code == 200
    assert vote_resp.json()["message"] == "Vote recorded successfully."

    # 6. Duplicate vote attempt MUST be rejected
    dup_vote_resp = client.post(
        f"/api/v1/polls/{poll_id}/vote",
        headers={"Authorization": f"Bearer {cit_auth}"},
        json={"option_id": option_id}
    )
    assert dup_vote_resp.status_code == 400
    assert "already cast a vote" in dup_vote_resp.json()["detail"].lower()
