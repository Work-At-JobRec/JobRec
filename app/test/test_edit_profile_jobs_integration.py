"""Integration test: editing the profile changes job compatibility.

Exercises PUT /api/update_profile (the Edit Profile pop-up) together with
GET /api/profile and GET /api/jobs against one shared database. It checks
that skills saved through Edit Profile are the ones the job matching code
reads, so a mismatch in field names or stored format between the profile
editor and the recommender fails this test.
"""

import os
import sys

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Lets this test import files from app/src
SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, SRC_DIR)

# These MUST come after sys.path.insert(...)
import jobrec.app as app_module  # noqa: E402
from jobrec.app import app  # noqa: E402
from jobrec.db import Base  # noqa: E402
from jobrec.job_listing import JobListing  # noqa: E402
from jobrec.job_store import listing_key, upsert_listings  # noqa: E402
from jobrec.openaiapi import SkillRanking, UserInfoTable  # noqa: E402
from jobrec.skill_detection import (  # noqa: E402
    DiscoveredSkill,
    persist_discovered_skills,
    store_listing_skills,
)

TEST_USER = "test|edit-profile-integration-user"
HEADERS = {"Authorization": "Bearer test-token"}


def profile(skills):
    return {
        "name": "Test User",
        "email": "test@example.com",
        "phone": "(555) 555-5555",
        "location": "West Lafayette, IN",
        "skills": skills,
        "education": [],
        "projects": [],
        "socials": [],
        "employment_history": [],
    }


def make_client(tmp_path, monkeypatch, starting_skills):
    engine = create_engine(f"sqlite+pysqlite:///{tmp_path / 'integration.db'}")
    Base.metadata.create_all(engine)

    listing = JobListing(
        title="Data Analyst",
        company_name="Acme",
        location="West Lafayette, IN",
        description="Analyze data with SQL and Python",
        source="test",
        application_url="https://example.com/data-analyst",
        source_job_id="data-analyst",
        pay="USD 80,000 per year",
        status="open",
    )
    upsert_listings(engine, [listing])
    persist_discovered_skills(
        engine,
        [
            DiscoveredSkill(skill_name="Python", proficiency_level=4),
            DiscoveredSkill(skill_name="SQL", proficiency_level=4),
        ],
    )
    store_listing_skills(
        engine,
        {
            listing_key(listing): [
                SkillRanking(skill_name="Python", proficiency_level=4),
                SkillRanking(skill_name="SQL", proficiency_level=4),
            ]
        },
    )
    with Session(engine) as session:
        session.add(
            UserInfoTable(
                user_id=TEST_USER, info=profile(starting_skills), done_processing=True
            )
        )
        session.commit()

    async def verify_token(token):
        return {"sub": TEST_USER}

    monkeypatch.setattr(app_module, "engine", engine)
    monkeypatch.setattr("jobrec.auth.api_client.verify_access_token", verify_token)
    return app.test_client()


def requirement_status(job):
    return {req["skill"]: req["met"] for req in job["requirements"]}


def test_skills_added_in_edit_profile_raise_job_compatibility(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch, starting_skills=[])

    # Before: no skills, so the job needing Python and SQL is not a match.
    before = client.get("/api/jobs", headers=HEADERS).get_json()
    assert before[0]["compatibility"] == 0

    # Add one skill through Edit Profile: a half match, with SQL still unmet.
    response = client.put(
        "/api/update_profile",
        json=profile([{"skill_name": "Python", "proficiency_level": 4}]),
        headers=HEADERS,
    )
    assert response.status_code == 200
    half = client.get("/api/jobs", headers=HEADERS).get_json()[0]
    assert half["compatibility"] == 50
    assert requirement_status(half) == {"Python": True, "SQL": False}

    # Add the second skill: the job becomes a full match.
    client.put(
        "/api/update_profile",
        json=profile(
            [
                {"skill_name": "Python", "proficiency_level": 4},
                {"skill_name": "SQL", "proficiency_level": 4},
            ]
        ),
        headers=HEADERS,
    )
    full = client.get("/api/jobs", headers=HEADERS).get_json()[0]
    assert full["compatibility"] == 100
    assert requirement_status(full) == {"Python": True, "SQL": True}

    # The profile page shows the same skills the job matching used.
    saved = client.get("/api/profile", headers=HEADERS).get_json()
    assert [s["skill_name"] for s in saved["user_info"]["skills"]] == ["Python", "SQL"]


def test_skills_removed_in_edit_profile_lower_job_compatibility(tmp_path, monkeypatch):
    client = make_client(
        tmp_path,
        monkeypatch,
        starting_skills=[
            {"skill_name": "Python", "proficiency_level": 4},
            {"skill_name": "SQL", "proficiency_level": 4},
        ],
    )
    assert client.get("/api/jobs", headers=HEADERS).get_json()[0]["compatibility"] == 100

    # Save the profile with SQL removed: the job drops to a half match.
    client.put(
        "/api/update_profile",
        json=profile([{"skill_name": "Python", "proficiency_level": 4}]),
        headers=HEADERS,
    )
    job = client.get("/api/jobs", headers=HEADERS).get_json()[0]
    assert job["compatibility"] == 50
    assert requirement_status(job) == {"Python": True, "SQL": False}
