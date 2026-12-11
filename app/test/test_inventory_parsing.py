"""REQ-001/003. Exercise real PDF, schema, retrieval and DB code offline."""

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from sqlalchemy import select
from sqlalchemy.orm import Session

from jobrec import openaiapi as api, skill_detection as sd
from jobrec.job_store import JobListingTable
from jobrec.listing_skill_extractor import extract_pending_listing_skills


def seed(engine, names):
    sd.persist_discovered_skills(engine, [
        sd.DiscoveredSkill(skill_name=name, proficiency_level=1) for name in names
    ])
    assert set(sd.get_skill_catalog(engine)) == set(names)


def provider(monkeypatch, known, document):
    """Replace only the Responses API. Validate answers against the actual schema."""
    def parse(*, text_format, input, **kwargs):
        assert document in input[0]["content"]
        new = text_format is sd.UnconstrainedSkillResult
        answers = [
            {"skill_name": name, "proficiency_level": level}
            for name, level in [("Python", 4), ("SQL", 3)]
            if (name not in known) == new
        ]
        return SimpleNamespace(
            output_parsed=text_format.model_validate({"skills": answers}), usage=None
        )

    monkeypatch.setattr(sd, "_client", SimpleNamespace(responses=SimpleNamespace(parse=parse)))


@pytest.mark.parametrize("known", [["Python", "SQL"], ["Python"]], ids=["TC-001", "TC-002"])
def test_listing_catalog(engine, monkeypatch, known):
    description = "Requires expert Python and professional SQL."
    seed(engine, known)
    provider(monkeypatch, known, description)
    now = datetime.now(timezone.utc)
    with Session(engine) as session:
        session.add(JobListingTable(
            dedupe_key="test-228", source="fixture", title="Developer",
            company_name="Example", application_url="https://example.org/jobs/1",
            description=description, scraped_at=now, first_seen_at=now,
            last_seen_at=now, updated_at=now, skills_pending=True,
        ))
        session.commit()

    result = extract_pending_listing_skills(engine)
    assert (result.processed, result.failed, result.pending) == (1, 0, 0)
    assert sorted(sd.get_skill_catalog(engine)) == ["Python", "SQL"]
    with Session(engine) as session:
        rows = session.execute(
            select(sd.CanonicalSkillTable.skill_name, sd.ListingSkillTable.proficiency_level)
            .join(sd.ListingSkillTable).join(JobListingTable)
            .where(JobListingTable.dedupe_key == "test-228")
        )
        assert sorted(tuple(row) for row in rows) == [("Python", 4), ("SQL", 3)]


@pytest.mark.parametrize("description", ["", "  \n\t"])
def test_tc003_empty_listing(monkeypatch, description):
    client = MagicMock()
    monkeypatch.setattr(sd, "_client", client)
    with pytest.raises(ValueError, match="listing description is empty"):
        sd.detect_document_skills(description, ["Python"], document_type="job listing")
    client.responses.parse.assert_not_called()


def pdf(tmp_path, text):
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})
    })
    stream = DecodedStreamObject()
    stream.set_data(f"BT /F1 12 Tf 50 700 Td ({text}) Tj ET".encode("ascii"))
    page[NameObject("/Contents")] = writer._add_object(stream)
    path = str(tmp_path / "document.pdf")
    writer.write(path)
    assert text in sd.extract_resume_text(path)
    return path


def assessment(monkeypatch, is_resume):
    client = MagicMock()
    client.files.create.return_value.id = "fixture"
    client.responses.parse.return_value.output_parsed = api.ResumeAssessment(
        is_resume=is_resume, skills=[], projects=[], education=[], socials=[],
        employment_history=[],
    )
    monkeypatch.setattr(api, "client", client)
    return client


def test_tc006_known_resume_skills(engine, tmp_path, monkeypatch):
    text = "Alex Example - Resume - Experience: Python and SQL"
    path = pdf(tmp_path, text)
    known = ["Python", "SQL"]
    seed(engine, known)
    provider(monkeypatch, known, text)
    assessment(monkeypatch, True)
    profile = api.parse_resume(path, engine)
    assert sorted((s.skill_name, s.proficiency_level) for s in profile.skills) == [
        ("Python", 4), ("SQL", 3)
    ]
    assert "is_resume" not in profile.model_dump()
    assert sorted(sd.get_skill_catalog(engine)) == known


def test_tc008_non_resume_pdf(engine, tmp_path, monkeypatch):
    path = pdf(tmp_path, "Grocery receipt - Apples 2.00 - Total 2.00")
    client = assessment(monkeypatch, False)
    detector = MagicMock()
    monkeypatch.setattr(api, "detect_document_skills", detector)
    with pytest.raises(ValueError, match="not a resume"):
        api.parse_resume(path, engine)
    assert client.responses.parse.call_args.kwargs["text_format"] is api.ResumeAssessment
    client.files.delete.assert_called_once_with("fixture")
    detector.assert_not_called()
    assert sd.get_skill_catalog(engine) == []


@pytest.mark.parametrize("limit", [2, 3], ids=["full-blank-batch", "mixed-batch"])
def test_blank_descriptions_do_not_block_later_listings(engine, monkeypatch, limit):
    """#256: blank entries finish locally, even if they fill the first batch."""
    now = datetime.now(timezone.utc)
    with Session(engine) as session:
        for i, description in enumerate(["", "  \t\n", "Python required"]):
            session.add(JobListingTable(
                dedupe_key=f"queue-{i}", source="fixture", title="Developer",
                company_name="Example", application_url=f"https://example.org/{i}",
                description=description, scraped_at=now, first_seen_at=now,
                last_seen_at=now, updated_at=now, skills_pending=True,
            ))
            session.flush()
        session.commit()

    detect = MagicMock(return_value=([], [
        sd.DiscoveredSkill(skill_name="Python", proficiency_level=3)
    ]))
    monkeypatch.setattr("jobrec.listing_skill_extractor.detect_document_skills", detect)
    first = extract_pending_listing_skills(engine, limit=limit)
    assert (first.processed, first.failed, first.pending) == (limit, 0, 3 - limit)
    if limit == 2:
        detect.assert_not_called()
        second = extract_pending_listing_skills(engine, limit=limit)
        assert (second.processed, second.failed, second.pending) == (1, 0, 0)
    detect.assert_called_once()
    assert detect.call_args.args[0] == "Python required"
    with Session(engine) as session:
        keys = session.scalars(
            select(JobListingTable.dedupe_key).join(sd.ListingSkillTable)
        ).all()
        assert keys == ["queue-2"]
