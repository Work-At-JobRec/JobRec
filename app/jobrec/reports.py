"""Job listing reports, sent from the Report Listing pop-up via POST /api/jobs/<job_id>/report.

No table stores a user id, and nothing in the database links a report to the person who sent it:

- ``job_reports`` is a log of every report: which job, why, and the date (no time of day). It has
  no user column. The app only adds rows; once a job's reports have been dealt with, delete them
  with ``python -m jobrec.review_reports resolve <job_id> --delete``.
- ``hidden_jobs`` lets a user stop seeing jobs they reported. Each row is only a keyed hash of
  (user, job), so the table holds no user id, no job id and no time. To check a job the app
  recomputes the hash; without the server's REPORT_HASH_KEY the rows can't be traced back.
- ``report_rate`` powers the spam check: a keyed hash of the user plus the time, with no job,
  kept for one hour only. A user with ``REPORT_LIMIT`` reports in ``REPORT_WINDOW`` is put on
  hold and further reports are refused until the hour passes.

Hashes are HMAC-SHA256 with REPORT_HASH_KEY (environment / .env). Keep that key secret and
don't change it: a new key makes every user's reported jobs reappear.
"""

import hashlib
import hmac
import logging
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from os import environ as env

from sqlalchemy import Date, DateTime, Engine, Integer, String, Text, delete, func, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from jobrec.db import Base

logger = logging.getLogger(__name__)

# Must match the `code` values of REPORT_REASONS in frontend/src/api/jobs.js
REPORT_REASONS = {"closed", "inaccurate", "harmful", "compatibility", "other"}
MAX_DETAILS_CHARS = 1000
REPORT_LIMIT = 10
REPORT_WINDOW = timedelta(hours=1)

_DEV_KEY = "jobrec-dev-report-key"
_warned_dev_key = False


def _hash_key() -> bytes:
    global _warned_dev_key
    key = env.get("REPORT_HASH_KEY")
    if not key:
        if not _warned_dev_key:
            logger.warning("REPORT_HASH_KEY is not set; using the development key for report hashes")
            _warned_dev_key = True
        key = _DEV_KEY
    return key.encode("utf-8")


def _digest(*parts: str) -> str:
    # \x1f separates the parts so ("ab", "c") and ("a", "bc") hash differently
    return hmac.new(_hash_key(), "\x1f".join(parts).encode("utf-8"), hashlib.sha256).hexdigest()


def hidden_key(user_id: str, job_id: str) -> str:
    """The opaque value stored in hidden_jobs for this user and job."""
    return _digest("hidden", user_id, job_id)


def _rate_key(user_id: str) -> str:
    return _digest("rate", user_id)


class JobReportTable(Base):
    """One row per report. Anonymous: there is deliberately no user column."""

    __tablename__ = "job_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    reason: Mapped[str] = mapped_column(String(32), nullable=False)
    # Text typed into the "Other" box; null for the other reasons
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    # The day only (UTC), so a report can't be matched to anyone's activity by its exact time
    reported_on: Mapped[date] = mapped_column(Date, nullable=False)


class HiddenJobTable(Base):
    """A job some user reported, hidden from that user. Only a keyed hash of (user, job)."""

    __tablename__ = "hidden_jobs"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)


class ReportRateTable(Base):
    """Recent reports per (hashed) user for the hourly limit. Rows older than an hour are deleted."""

    __tablename__ = "report_rate"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)


class InvalidReport(ValueError):
    """The reason or details sent with a report are not acceptable."""


@dataclass
class ReportResult:
    # "saved", "already_reported" (this user reported the job before; nothing new stored)
    # or "on_hold" (spam check: too many reports in the last hour; nothing stored)
    status: str


def validate_report(reason: object, details: object) -> tuple[str, str | None]:
    """Checks a report's reason and details; returns them cleaned up or raises InvalidReport."""
    if reason not in REPORT_REASONS:
        raise InvalidReport(f"reason must be one of: {', '.join(sorted(REPORT_REASONS))}")
    if reason != "other":
        return reason, None
    if not isinstance(details, str) or not details.strip():
        raise InvalidReport("details are required when the reason is 'other'")
    details = details.strip()
    if len(details) > MAX_DETAILS_CHARS:
        raise InvalidReport(f"details must be at most {MAX_DETAILS_CHARS} characters")
    return reason, details


def report_job(
    engine: Engine,
    user_id: str,
    job_id: str,
    reason: str,
    details: str | None,
    now: datetime | None = None,
) -> ReportResult:
    """Stores an anonymous report and hides the job from this user.

    Call ``validate_report`` first. Reporting a job the user already reported stores nothing.
    """
    now = now or datetime.now(timezone.utc)
    hidden = hidden_key(user_id, job_id)
    rate_key = _rate_key(user_id)
    with Session(engine) as session:
        if session.get(HiddenJobTable, hidden) is not None:
            return ReportResult("already_reported")

        # Forget everyone's reports older than the window; only the last hour is ever kept
        session.execute(delete(ReportRateTable).where(ReportRateTable.reported_at <= now - REPORT_WINDOW))
        recent = session.scalar(
            select(func.count()).select_from(ReportRateTable).where(ReportRateTable.user_key == rate_key)
        )
        if recent >= REPORT_LIMIT:
            session.commit()
            return ReportResult("on_hold")

        session.add(JobReportTable(job_id=job_id, reason=reason, details=details, reported_on=now.date()))
        session.add(HiddenJobTable(key=hidden))
        session.add(ReportRateTable(user_key=rate_key, reported_at=now))
        session.commit()
    return ReportResult("saved")


def has_reported(engine: Engine, user_id: str, job_id: str) -> bool:
    with Session(engine) as session:
        return session.get(HiddenJobTable, hidden_key(user_id, job_id)) is not None


def hidden_keys(session: Session, user_id: str, job_ids: list[str]) -> set[str]:
    """Which of these job ids this user reported, to leave out of their recommendations."""
    if not job_ids:
        return set()
    keys = {hidden_key(user_id, job_id): job_id for job_id in job_ids}
    found = set()
    key_list = list(keys)
    # Look the keys up in chunks so the IN (...) list stays a reasonable size
    for start in range(0, len(key_list), 500):
        chunk = key_list[start : start + 500]
        found.update(session.scalars(select(HiddenJobTable.key).where(HiddenJobTable.key.in_(chunk))))
    return {keys[key] for key in found}


def resolve_reports(engine: Engine, job_id: str, dry_run: bool = True) -> int:
    """Deletes every report of a job once it has been dealt with; returns how many there were.

    With dry_run (the default) nothing is deleted. Users who reported the job keep it hidden.
    """
    with Session(engine) as session:
        count = session.scalar(
            select(func.count()).select_from(JobReportTable).where(JobReportTable.job_id == job_id)
        )
        if not dry_run:
            session.execute(delete(JobReportTable).where(JobReportTable.job_id == job_id))
            session.commit()
    return count


def other_details(engine: Engine) -> list[tuple[str, date, str]]:
    """(job id, date, text) for every "Other" report, oldest first."""
    with Session(engine) as session:
        rows = session.execute(
            select(JobReportTable.job_id, JobReportTable.reported_on, JobReportTable.details)
            .where(JobReportTable.reason == "other")
            .order_by(JobReportTable.reported_on, JobReportTable.id)
        )
        return [(job_id, reported_on, details) for job_id, reported_on, details in rows]


def report_counts(engine: Engine) -> list[tuple[str, str, int]]:
    """(job id, reason, number of reports), most reported first; for reviewing reports."""
    with Session(engine) as session:
        rows = session.execute(
            select(JobReportTable.job_id, JobReportTable.reason, func.count())
            .group_by(JobReportTable.job_id, JobReportTable.reason)
            .order_by(func.count().desc())
        )
        return [(job_id, reason, count) for job_id, reason, count in rows]
