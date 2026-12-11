"""Deferred skill analysis for stored job listings."""

import argparse
import logging
import sys
from dataclasses import dataclass
from os import environ as env
import time

from dotenv import load_dotenv
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from jobrec.db import make_engine
from jobrec.job_store import JobListingTable
from jobrec.skill_detection import (
    DEFAULT_SKILL_CANDIDATE_CAP,
    detect_document_skills,
    get_skill_catalog,
    save_listing_skill_analysis,
)

logger = logging.getLogger(__name__)

DEFAULT_LIMIT = 50


@dataclass
class ExtractionResult:
    processed: int = 0
    failed: int = 0
    stale: int = 0
    pending: int = 0


def extract_pending_listing_skills(
    engine: Engine,
    *,
    limit: int = DEFAULT_LIMIT,
    candidate_cap: int = DEFAULT_SKILL_CANDIDATE_CAP,
) -> ExtractionResult:
    """Analyze up to ``limit`` pending listings, leaving failures queued for retry."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    if candidate_cap < 1:
        raise ValueError("candidate_cap must be at least 1")

    catalog = get_skill_catalog(engine)
    with Session(engine) as session:
        pending = list(
            session.execute(
                select(
                    JobListingTable.dedupe_key,
                    JobListingTable.description,
                )
                .where(JobListingTable.skills_pending.is_(True))
                .order_by(JobListingTable.id)
                .limit(limit)
            )
        )

    result = ExtractionResult()
    for dedupe_key, description in pending:
        start_time = time.perf_counter_ns()
        try:
            if description.strip():
                catalog = get_skill_catalog(engine)
                matched, discovered = detect_document_skills(
                    description,
                    catalog,
                    document_type="job listing",
                    candidate_cap=candidate_cap,
                )
            else:
                # No text to analyze. Use the same guarded save as normal rows
                # so blank descriptions cannot monopolize the next batch.
                matched, discovered = [], []
            saved = save_listing_skill_analysis(
                engine, dedupe_key, description, matched, discovered
            )
        except Exception:
            logger.exception("Skill extraction failed for listing %s", dedupe_key)
            result.failed += 1
            continue
        if saved:
            result.processed += 1
        else:
            result.stale += 1
        end_time = time.perf_counter_ns()
        logger.info(
            f"skill extraction took {(end_time - start_time) / 10 ** 9} seconds"
        )

    with Session(engine) as session:
        result.pending = (
            session.scalar(
                select(func.count())
                .select_from(JobListingTable)
                .where(JobListingTable.skills_pending.is_(True))
            )
            or 0
        )
    return result


def exit_code(result: ExtractionResult) -> int:
    return 1 if result.failed else 0


def main(argv: list[str] | None = None, *, engine: Engine | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract skills from stored listings marked for analysis."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help=f"maximum pending listings to analyze per run (default: {DEFAULT_LIMIT})",
    )
    parser.add_argument(
        "--candidate-cap",
        type=int,
        default=DEFAULT_SKILL_CANDIDATE_CAP,
        help=(
            "maximum BM25-ranked catalog candidates passed to the model per listing "
            f"(default: {DEFAULT_SKILL_CANDIDATE_CAP})"
        ),
    )
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    if args.candidate_cap < 1:
        parser.error("--candidate-cap must be at least 1")

    if engine is None:
        load_dotenv()
        logging.basicConfig(
            level=logging.INFO, format="%(levelname)s %(name)s: %(message)s"
        )
        engine = make_engine(
            env.get("DATABASE_URL", "sqlite+pysqlite:///user_skills.db")
        )

    result = extract_pending_listing_skills(
        engine, limit=args.limit, candidate_cap=args.candidate_cap
    )
    print(
        f"Skill extraction: {result.processed} processed, {result.failed} failed, "
        f"{result.stale} changed during analysis, {result.pending} still pending"
    )
    return exit_code(result)


if __name__ == "__main__":
    sys.exit(main())
