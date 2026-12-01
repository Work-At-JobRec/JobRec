import os
import math
from os import environ as env
import time
from urllib.parse import urlparse
from flask import (
    Flask,
    flash,
    request,
    redirect,
    render_template,
    url_for,
    jsonify,
    Response,
)
from sqlalchemy import create_engine, select, delete
from sqlalchemy.orm import Session
from jobrec.openaiapi import (
    UserInfoTable,
    update_skill_db,
    UserInfo,
    clean_user_info,
)
from pydantic import ValidationError
from jobrec.job_store import (
    JobListingTable,
    count_finalized_listings,
    count_listings,
    ensure_job_listing_schema,
)
from threading import Thread
import hashlib
import uuid
from pypdf import PdfReader
from docx import Document
from dotenv import load_dotenv
import jobrec.auth as auth
from jobrec.bookmarks import (
    add_bookmark,
    get_bookmarked_jobs,
    is_bookmarked,
    remove_bookmark,
)
from jobrec.jobs import MAX_JOB_RESULTS, MAX_PAGE_SIZE, get_jobs, get_job
from jobrec.reports import InvalidReport, has_reported, report_job, validate_report
from jobrec.auth import require_auth, get_user_id
import importlib
import logging

from jobrec.job_sources import load_sources, scrape_all

load_dotenv()

logger = logging.getLogger(__name__)
logging.basicConfig(filename="jobrec_backend.log", level=logging.INFO)


RESUME_FOLDER = env.get("RESUME_FOLDER", "uploads")
ALLOWED_EXTENSIONS = {"pdf", "docx"}

os.makedirs(RESUME_FOLDER, exist_ok=True)
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = RESUME_FOLDER
app.secret_key = "test"

os.makedirs(RESUME_FOLDER, mode=600, exist_ok=True)

mock_userid: str = "test|mockuser1"


engine = create_engine(env.get("DATABASE_URL", "sqlite+pysqlite:///user_skills.db"))
ensure_job_listing_schema(engine)

# Development only: clear user data whenever app starts
if env.get("DEV") is not None:
    with Session(engine) as session:
        session.execute(delete(UserInfoTable))


@app.route("/api/update_profile", methods=["PUT"])
@require_auth
def update_profile():
    """Replace the user's whole profile with the one they edited by hand.

    The body is a complete profile in the same shape GET /api/profile returns.
    """
    try:
        user_info = clean_user_info(
            UserInfo.model_validate(request.get_json(silent=True) or {})
        )
    except ValidationError as e:
        return jsonify(error=e.errors(include_url=False, include_input=False)), 400

    user_id = get_user_id()
    with Session(engine) as session:
        row = session.get(UserInfoTable, user_id)
        if row is None:
            session.add(
                UserInfoTable(
                    user_id=user_id, info=user_info.model_dump(), done_processing=True
                )
            )
        elif not row.done_processing:
            # A resume is still being parsed and would overwrite these edits
            return jsonify(error="Your resume is still being parsed"), 409
        else:
            row.info = user_info.model_dump()
        session.commit()

    return jsonify(status="done", user_info=user_info.model_dump())


# given a user and a listing, estimate the percentage of candidates the user exceeds in qualifications
@app.route("/api/candidate_percentile")
@require_auth
def get_candidate_percentile():
    data = request.get_json()
    user_id = get_user_id()

    listing_id = data.get("listing_id")
    return jsonify("not implemented"), 500


# prune jobs from the database which are closed
@app.route("/api/prune", methods=["POST"])
@require_auth
def prune_old_jobs():
    # TODO: ensure user is admin, then prune
    raise NotImplementedError


@app.route("/api/run_scraper", methods=["POST"])
@require_auth
def start_scraper():
    # TODO: replace with auth0 permission check
    if False:
        p = Thread(target=scrape_all, args=[engine, load_sources()])
        p.start()
        print("finished scheduling process")
        return Response(status=200)
    return Response(status=401)


@app.route("/api/onboarding", methods=["POST"])
@require_auth
def complete_onboarding():
    user_id = get_user_id()
    with Session(engine) as session:
        stmt = select(UserInfoTable).where(UserInfoTable.user_id == user_id)
        try:
            user_info_raw = session.scalars(stmt).one()
            user_info = UserInfo.model_validate(user_info_raw.info)
            user_info.name = request.form.get("name")
            user_info.email = request.form.get("email")
            user_info.phone = request.form.get("phone")
            user_info.location = request.form.get("address")
            user_info_raw.info = user_info.model_dump()
        except:
            new_user_personals = UserInfo(
                name=request.form.get("name"),
                email=request.form.get("email"),
                phone=request.form.get("phone"),
                location=request.form.get("address"),
                skills=[],
                education=[],
                projects=[],
                socials=[],
                employment_history=[],
            )
            new_user = UserInfoTable(
                user_id=user_id,
                info=new_user_personals.model_dump(),
                done_processing=True,
            )
            session.add(new_user)
        session.commit()
    return Response(status=200)


@app.route("/api/onboarding/skip", methods=["POST"])
@require_auth
def skip_onboarding():
    user_id = get_user_id()

    with Session(engine) as session:
        stmt = select(UserInfoTable).where(UserInfoTable.user_id == user_id)

        existing_user = session.scalars(stmt).one_or_none()

        if existing_user is None:
            empty_profile = UserInfo(
                name=None,
                email=None,
                phone=None,
                location=None,
                skills=[],
                education=[],
                projects=[],
                socials=[],
                employment_history=[],
            )

            new_user = UserInfoTable(
                user_id=user_id,
                info=empty_profile.model_dump(),
                done_processing=True,
            )

            session.add(new_user)
            session.commit()

    return Response(status=200)


# new home page
@app.route("/")
@require_auth
def home():
    return Response(status=404)


@app.route("/api/profile")
@require_auth
def profile():
    user_id = get_user_id()
    with Session(engine) as session:
        stmt = select(UserInfoTable).where(UserInfoTable.user_id == user_id)
        try:
            user_info_raw = session.scalars(stmt).one()
        except:
            return jsonify(status="empty", user_info=None)
    if user_info_raw.done_processing:
        try:
            user_info = UserInfo.model_validate(user_info_raw.info)
            return jsonify(status="done", user_info=user_info.model_dump())
        except:
            return jsonify(status="done", user_info=None)
    return jsonify(status="processing", user_info=None)


# Remove a single skill (matched by name, case-insensitive) from the user's profile
@app.route("/api/profile/skills", methods=["DELETE"])
@require_auth
def remove_skill():
    user_id = get_user_id()
    skill_name = (request.get_json(silent=True) or {}).get("skill_name")
    if not skill_name:
        return Response(status=400)

    normalized = skill_name.strip().lower()
    with Session(engine) as session:
        stmt = select(UserInfoTable).where(UserInfoTable.user_id == user_id)
        user_info_raw = session.scalars(stmt).one_or_none()
        if user_info_raw is None or not user_info_raw.done_processing:
            return Response(status=404)
        try:
            user_info = UserInfo.model_validate(user_info_raw.info)
        except:
            return Response(status=404)

        user_info.skills = [
            s for s in user_info.skills if s.skill_name.strip().lower() != normalized
        ]
        # Assign a fresh dict so SQLAlchemy detects the change to the JSON column
        user_info_raw.info = user_info.model_dump()
        session.commit()

    return jsonify(status="done", user_info=user_info.model_dump())


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/api/jobs")
@require_auth
def jobs_api():

    salary_parameter = request.args.get("desired_salary")
    desired_salary: float | None = None
    if salary_parameter is not None:
        try:
            desired_salary = float(salary_parameter)
        except ValueError:
            return jsonify(error="desired_salary must be a positive annual amount"), 400
        if not math.isfinite(desired_salary) or desired_salary <= 0:
            return jsonify(error="desired_salary must be a positive annual amount"), 400
    try:
        page = int(request.args.get("page", "1"))
        page_size = int(request.args.get("page_size", str(MAX_JOB_RESULTS)))
    except ValueError:
        return jsonify(error="page and page_size must be positive integers"), 400
    if page < 1:
        return jsonify(error="page must be at least 1"), 400
    if page_size < 1 or page_size > MAX_PAGE_SIZE:
        return (
            jsonify(error=f"page_size must be between 1 and {MAX_PAGE_SIZE}"),
            400,
        )
    start_time = time.perf_counter_ns()
    res = get_jobs(
        engine,
        get_user_id(),
        desired_salary,
        request.args.get("location"),
        page=page,
        page_size=page_size,
    )
    end_time = time.perf_counter_ns()
    listing_count = count_finalized_listings(engine)
    print(
        f"ranking {listing_count} jobs took {(end_time - start_time) / 10 ** 9} seconds"
    )
    return jsonify(res)


@app.route("/api/jobs/<job_id>")
@require_auth
def job_detail_api(job_id: str):
    salary_parameter = request.args.get("desired_salary")
    desired_salary: float | None = None
    if salary_parameter is not None:
        try:
            desired_salary = float(salary_parameter)
        except ValueError:
            return jsonify(error="desired_salary must be a positive annual amount"), 400
        if not math.isfinite(desired_salary) or desired_salary <= 0:
            return jsonify(error="desired_salary must be a positive annual amount"), 400
    job = get_job(job_id, engine, get_user_id(), desired_salary)
    if job is None:
        return jsonify(error="Job not found"), 404
    job["reported"] = has_reported(engine, get_user_id(), job_id)
    return jsonify(job)


# Report a job listing. The report itself is stored anonymously; the job is hidden from
# this user's recommendations. More than REPORT_LIMIT reports in an hour puts the user on hold.
@app.route("/api/jobs/<job_id>/report", methods=["POST"])
@require_auth
def report_job_api(job_id: str):
    user_id = get_user_id()
    body = request.get_json(silent=True) or {}
    try:
        reason, details = validate_report(body.get("reason"), body.get("details"))
    except InvalidReport as err:
        return jsonify(error=str(err)), 400
    if get_job(job_id, engine, user_id) is None:
        return jsonify(error="Job not found"), 404
    result = report_job(engine, user_id, job_id, reason, details)
    if result.status == "on_hold":
        logger.warning("Report limit reached; holding further reports from this user for now")
        return jsonify(error="Too many reports in the last hour. Please try again later."), 429
    if result.status == "already_reported":
        return jsonify(reported=True), 200
    return jsonify(reported=True), 201


@app.route("/api/bookmarks")
@require_auth
def bookmarks_api():
    return jsonify(get_bookmarked_jobs(engine, get_user_id()))


# GET: whether the job is bookmarked. PUT: bookmark it. DELETE: remove the bookmark.
@app.route("/api/bookmarks/<job_id>", methods=["GET", "PUT", "DELETE"])
@require_auth
def bookmark_api(job_id: str):
    user_id = get_user_id()
    if request.method == "PUT":
        if get_job(job_id, engine, user_id) is None:
            return jsonify(error="Job not found"), 404
        add_bookmark(engine, user_id, job_id)
    elif request.method == "DELETE":
        remove_bookmark(engine, user_id, job_id)
    return jsonify(bookmarked=is_bookmarked(engine, user_id, job_id))


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def upload_filename(user_id, browser_filename: str) -> str:
    """The name a resume is stored under: the owner's hashed id plus a random token.

    The browser's filename decides only the extension. Two users who both upload
    "resume.pdf" therefore get two files, nothing a user chooses becomes a path
    on the server, and the name identifies the owner without exposing their id (#116).
    """
    extension = browser_filename.rsplit(".", 1)[1].lower()
    owner = hashlib.sha256(str(user_id).encode("utf-8")).hexdigest()[:16]
    return f"{owner}-{uuid.uuid4().hex}.{extension}"


def valid_resume_file(filepath):
    try:
        extension = filepath.rsplit(".", 1)[1].lower()

        if extension == "pdf":
            reader = PdfReader(filepath)

            # Make sure the PDF can actually be read
            if len(reader.pages) == 0:
                return False

        elif extension == "docx":
            # Document() will raise an exception if the file is corrupted
            Document(filepath)

        else:
            return False

        return True

    except Exception:
        return False


@app.route("/api/version", methods=["GET"])
def get_version():
    return jsonify(f"v{importlib.metadata.version('jobrec')}")


@app.route("/upload", methods=["POST"])
@require_auth
def upload_file():
    user_id = get_user_id()
    # check if the post request has the file part
    if "resume" not in request.files:
        flash("No file part")
        return redirect(request.url)
    file = request.files["resume"]
    # If the user does not select a file, the browser submits an
    # empty file without a filename.
    if file.filename == "":
        flash("No selected file")
        return redirect(request.url)
    if file and allowed_file(file.filename):
        filename = upload_filename(user_id, file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        # Check that the uploaded file is actually a valid PDF/DOCX
        if not valid_resume_file(filepath):
            os.remove(filepath)
            return Response(status=400)
        # add empty user info to db if not already present
        with Session(engine) as session:
            stmt = select(UserInfoTable).where(UserInfoTable.user_id == user_id)
            try:
                user_info = session.scalars(stmt).one()
                user_info.done_processing = False
            except:
                user_info = UserInfoTable(
                    user_id=user_id, info={}, done_processing=False
                )
                session.add(user_info)
            session.commit()
            p = Thread(target=update_skill_db, args=[user_id, engine, filepath])
            p.start()
            logger.info("finished scheduling process")
            # change made so when resumes upload it goes to the profile
            # instead of default title page
            return Response(status=200)
    return Response(status=400)


if __name__ == "__main__":
    url = urlparse(env.get("APP_BASE_URL"))
    app.run(host=url.hostname, port=url.port or 5001, debug=True)
