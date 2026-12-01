"""Reporting job listings through POST /api/jobs/<job_id>/report."""

import os
import sys
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

# Lets this test import files from app/src
SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, SRC_DIR)

# These MUST come after sys.path.insert(...)
import jobrec.app as app_module  # noqa: E402
import jobrec.openaiapi  # noqa: E402,F401  (registers the user_info table with Base)
from jobrec.app import app  # noqa: E402
from jobrec.db import Base  # noqa: E402
from jobrec.job_listing import JobListing  # noqa: E402
from jobrec.job_store import upsert_listings  # noqa: E402
from jobrec.reports import (  # noqa: E402
    REPORT_LIMIT,
    HiddenJobTable,
    JobReportTable,
    ReportRateTable,
    has_reported,
    report_counts,
    report_job,
)

ALICE = {"Authorization": "Bearer alice"}
BOB = {"Authorization": "Bearer bob"}


def listing(source_job_id, title):
    return JobListing(
        title=title,
        company_name="Acme",
        location="West Lafayette, IN",
        description=f"{title} at Acme",
        source="test",
        application_url=f"https://example.com/{source_job_id}",
        source_job_id=source_job_id,
        status="open",
    )


@pytest.fixture
def client(engine, monkeypatch):
    Base.metadata.create_all(engine)
    upsert_listings(
        engine,
        [listing(f"job{n}", f"Job {n}") for n in range(REPORT_LIMIT + 2)],
    )

    # The token names the user, so tests can act as more than one.
    async def verify_token(token):
        return {"sub": f"test|{token}"}

    monkeypatch.setattr(app_module, "engine", engine)
    monkeypatch.setattr("jobrec.auth.api_client.verify_access_token", verify_token)
    return app.test_client()


def report(client, job_id, headers=ALICE, **body):
    return client.post(
        f"/api/jobs/{job_id}/report", json={"reason": "closed", **body}, headers=headers
    )


def job_ids(client, headers=ALICE):
    response = client.get("/api/jobs?page_size=50", headers=headers)
    assert response.status_code == 200
    return {job["id"] for job in response.get_json()}


def test_report_is_stored_without_the_user(client, engine):
    response = report(client, "test-job1", reason="other", details="  Fake company  ")
    assert response.status_code == 201

    with Session(engine) as session:
        rows = session.scalars(select(JobReportTable)).all()
    assert [(r.job_id, r.reason, r.details) for r in rows] == [("test-job1", "other", "Fake company")]
    # Anonymous: the report table has no user column at all, and only the date is kept
    assert "user_id" not in JobReportTable.__table__.columns
    assert rows[0].reported_on == datetime.now(timezone.utc).date()


def test_no_table_stores_the_user_or_links_them_to_a_job(client, engine):
    report(client, "test-job1")

    with Session(engine) as session:
        stored = [
            str(value)
            for table in (JobReportTable, HiddenJobTable, ReportRateTable)
            for row in session.execute(select(table)).all()
            for value in row[0].__dict__.values()
        ]
        hidden = session.scalars(select(HiddenJobTable.key)).all()
    assert not any("alice" in value for value in stored)
    # hidden_jobs holds only an opaque hash: no user id and no job id
    assert len(hidden) == 1 and "test-job1" not in hidden[0]
    assert set(HiddenJobTable.__table__.columns.keys()) == {"key"}


def test_reports_build_up_across_users(client, engine):
    assert report(client, "test-job1", headers=ALICE).status_code == 201
    assert report(client, "test-job1", headers=BOB, reason="harmful").status_code == 201
    assert sorted(report_counts(engine)) == [("test-job1", "closed", 1), ("test-job1", "harmful", 1)]


def test_reported_job_is_hidden_only_for_that_user(client):
    assert "test-job1" in job_ids(client, ALICE)
    report(client, "test-job1")

    assert "test-job1" not in job_ids(client, ALICE)
    assert "test-job1" in job_ids(client, BOB)


def test_job_page_says_whether_the_user_reported_it(client):
    assert client.get("/api/jobs/test-job1", headers=ALICE).get_json()["reported"] is False
    report(client, "test-job1")
    assert client.get("/api/jobs/test-job1", headers=ALICE).get_json()["reported"] is True
    assert client.get("/api/jobs/test-job1", headers=BOB).get_json()["reported"] is False


def test_reporting_the_same_job_twice_stores_one_report(client, engine):
    assert report(client, "test-job1").status_code == 201
    assert report(client, "test-job1").status_code == 200
    with Session(engine) as session:
        assert len(session.scalars(select(JobReportTable)).all()) == 1


@pytest.mark.parametrize(
    "body",
    [
        {"reason": "boring"},
        {"reason": None},
        {"reason": "other"},
        {"reason": "other", "details": "   "},
        {"reason": "other", "details": "x" * 1001},
    ],
)
def test_bad_reports_are_rejected(client, engine, body):
    assert report(client, "test-job1", **body).status_code == 400
    with Session(engine) as session:
        assert session.scalars(select(JobReportTable)).all() == []


def test_unknown_job_is_not_reported(client):
    assert report(client, "test-nope").status_code == 404


def test_too_many_reports_in_an_hour_puts_the_user_on_hold(client, engine):
    for n in range(REPORT_LIMIT):
        assert report(client, f"test-job{n}").status_code == 201

    response = report(client, f"test-job{REPORT_LIMIT}")
    assert response.status_code == 429
    assert "test-job10" in job_ids(client, ALICE)  # the held report changed nothing
    with Session(engine) as session:
        assert len(session.scalars(select(JobReportTable)).all()) == REPORT_LIMIT

    # Other users aren't affected
    assert report(client, f"test-job{REPORT_LIMIT}", headers=BOB).status_code == 201


def test_hold_ends_once_the_hour_has_passed(engine):
    Base.metadata.create_all(engine)
    start = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    for n in range(REPORT_LIMIT):
        assert report_job(engine, "u", f"job{n}", "closed", None, now=start).status == "saved"

    assert report_job(engine, "u", "late", "closed", None, now=start + timedelta(minutes=59)).status == "on_hold"
    assert report_job(engine, "u", "late", "closed", None, now=start + timedelta(minutes=61)).status == "saved"
    assert has_reported(engine, "u", "late")


def test_rate_rows_older_than_an_hour_are_deleted(engine):
    Base.metadata.create_all(engine)
    start = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    report_job(engine, "u", "job1", "closed", None, now=start)
    report_job(engine, "v", "job2", "closed", None, now=start + timedelta(hours=2))
    with Session(engine) as session:
        assert len(session.scalars(select(ReportRateTable)).all()) == 1


def test_a_different_key_cannot_find_the_hidden_jobs(engine, monkeypatch):
    Base.metadata.create_all(engine)
    monkeypatch.setenv("REPORT_HASH_KEY", "first-key")
    report_job(engine, "u", "job1", "closed", None)
    assert has_reported(engine, "u", "job1")
    monkeypatch.setenv("REPORT_HASH_KEY", "other-key")
    assert not has_reported(engine, "u", "job1")


def test_resolving_deletes_only_that_jobs_reports(client, engine, capsys):
    from jobrec.review_reports import main

    report(client, "test-job1", headers=ALICE)
    report(client, "test-job1", headers=BOB, reason="other", details="Scam")
    report(client, "test-job2", headers=ALICE)

    assert main(["list"], engine=engine) == 0
    listed = capsys.readouterr().out
    assert "test-job1" in listed and "Scam" in listed

    # Dry run by default: nothing deleted
    assert main(["resolve", "test-job1"], engine=engine) == 0
    assert sorted(job for job, _, _ in report_counts(engine)) == ["test-job1", "test-job1", "test-job2"]

    assert main(["resolve", "test-job1", "--delete"], engine=engine) == 0
    assert "Deleted 2 reports" in capsys.readouterr().out
    assert [job for job, _, _ in report_counts(engine)] == ["test-job2"]
    # The reporters still don't see the job again
    assert "test-job1" not in job_ids(client, ALICE)
