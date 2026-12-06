"""Review job listing reports, and delete them once they have been dealt with.

Run from app:
  poetry run python -m jobrec.review_reports                         list reports, most reported jobs first
  poetry run python -m jobrec.review_reports resolve <job_id>        dry run: how many reports would be deleted
  poetry run python -m jobrec.review_reports resolve <job_id> --delete

Resolving deletes that job's rows from job_reports only. Users who reported the job keep it
hidden from their recommendations. Uses the same DATABASE_URL setting as the web app.
"""

import argparse
import sys
from os import environ as env

from dotenv import load_dotenv
from sqlalchemy import create_engine

from jobrec.db import Base
from jobrec.reports import other_details, report_counts, resolve_reports


def main(argv=None, *, engine=None) -> int:
    parser = argparse.ArgumentParser(description="Review job listing reports and delete resolved ones.")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("list", help="list reports, most reported jobs first (the default)")
    resolve = commands.add_parser("resolve", help="delete every report of one job")
    resolve.add_argument("job_id", help="the job id, as in /jobs/<job_id>")
    resolve.add_argument("--delete", action="store_true", help="actually delete the reports (default is a dry run)")
    args = parser.parse_args(argv)

    if engine is None:
        load_dotenv()
        engine = create_engine(env.get("DATABASE_URL", "sqlite+pysqlite:///user_skills.db"))
        Base.metadata.create_all(engine)

    if args.command == "resolve":
        count = resolve_reports(engine, args.job_id, dry_run=not args.delete)
        if args.delete:
            print(f"Deleted {count} reports of {args.job_id}.")
        else:
            print(f"Dry run. {args.job_id} has {count} reports. Run with --delete to delete them.")
        return 0

    counts = report_counts(engine)
    if not counts:
        print("No reports.")
        return 0
    print("Reports by job and reason:")
    for job_id, reason, count in counts:
        print(f"  {count:>4}  {reason:<14} {job_id}")
    details = other_details(engine)
    if details:
        print('\n"Other" reports:')
        for job_id, reported_on, text in details:
            print(f"  {reported_on}  {job_id}: {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
