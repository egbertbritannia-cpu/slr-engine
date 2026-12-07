"""Synthetic acceptance coverage; never uses real research data."""

from pathlib import Path
import csv
import io
import json
import zipfile

import pytest

from slr_engine.core.backup import backup, restore
from slr_engine.core.store import create_project, list_projects, open_store
from slr_engine.workflows.screening.automation import (approve_pilot, create_screening_run, evaluate_assessment,
                                           freeze_screening_input, pilot_report, process_v1_paper,
                                           save_reference, start_pilot)
from slr_engine.workflows.screening.crosscheck import create_v1_packet, import_v1_reviews, resolve_conflict, save_evidence_review
from slr_engine.workflows.search.dedup import list_candidates, resolve_candidate
from slr_engine.workflows.search.discovery import import_records, list_papers, parse_import, search_openalex
from slr_engine.workflows.extraction.documents import attach_pdf, latest_document
from slr_engine.workflows.extraction.evidence import evidence_for, save_evidence
from slr_engine.workflows.reporting.exporting import export_snapshot
from slr_engine.workflows.protocol import amend_protocol, approve_protocol, get_protocol, save_draft
from slr_engine.workflows.reporting.quality import compute_prisma, quality_gates
from slr_engine.workflows.screening.screening import current_v2, decide, propose_v1
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.search.snowball import approve_seed, import_snowball
from slr_engine.workflows.review.stages import latest_reviews, record_review, review_freshness
from slr_engine.workflows.synthesis.synthesis import save_claim
from slr_engine.workflows.review.team_import import import_contribution

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "slr"
QUOTE = "Recall was 0.8 on the synthetic benchmark."


@pytest.fixture
def study(isolated_data_dir):
    content = {
        "profile": "Tùy chỉnh",
        "rq": "How does question answering support heritage?",
        "sources": ["Synthetic A", "Synthetic B"],
        "search_string": "heritage QA",
        "inclusion": ["Heritage or method study"],
        "exclusion": ["Agriculture"],
        "branches": [{"id": "B1", "description": "heritage QA"}, {"id": "B2", "description": "method"}],
    }
    with open_store(isolated_data_dir) as db:
        project = create_project(db, "Nghiên cứu tổng hợp")
        revision = save_draft(db, project, content)
        approve_protocol(db, revision, "researcher")
        yield db, project, revision, content


def import_csv(study):
    db, project, revision, _ = study
    raw = (FIXTURES / "records.csv").read_bytes()
    return import_records(db, project, revision, "Synthetic A", parse_import(raw, "csv"), raw=raw, query="heritage QA")


def included_paper(study):
    db, project, revision, _ = study
    import_csv(study)
    paper = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Museum question answering")
    decide(db, project, revision, paper, "V1", "INCLUDE", "Heritage", "Heritage question answering", "researcher")
    doc = attach_pdf(db, project, paper, (FIXTURES / "source.pdf").read_bytes())
    decide(db, project, revision, paper, "V2", "INCLUDE", "Full text", QUOTE, "researcher", page=1, near_rq=["P", "I", "O"])
    return paper, doc


def test_protocol_approval_versions_and_checkpoint(study):
    db, project, revision, content = study
    record_review(db, project, revision, "discovery", "approved", "researcher", "reviewed")
    assert latest_reviews(db, project, revision)["discovery"]["status"] == "approved"
    assert review_freshness(db, project, revision)["discovery"] is False
    import_csv(study)
    assert review_freshness(db, project, revision)["discovery"] is True
    checkpoint_time = latest_reviews(db, project, revision)["discovery"]["created_at"]
    with db.connection:
        db.connection.execute("UPDATE source_runs SET created_at=? WHERE project_id=? AND protocol_id=?",
                              (checkpoint_time, project, revision))
    assert review_freshness(db, project, revision)["discovery"] is True
    with pytest.raises(ValueError):
        amend_protocol(db, revision, content, "researcher", "")
    updated = amend_protocol(db, revision, {**content, "rq": "Updated question"}, "researcher", "Clarify scope")
    assert get_protocol(db, updated)["parent_id"] == revision
    assert get_protocol(db, revision)["content"]["rq"] == content["rq"]


def test_import_formats_dedup_and_conflict(study):
    db, project, revision, _ = study
    csv_run = import_csv(study)
    raw = (FIXTURES / "records.ris").read_bytes()
    ris_run = import_records(db, project, revision, "Synthetic B", parse_import(raw, "ris"), raw=raw)
    assert csv_run["received"] == 4
    assert ris_run["received"] == 2
    assert ris_run["duplicates"] == 1
    assert len(list_papers(db, project, revision)) == 5
    assert db.connection.execute("SELECT COUNT(*) FROM dedup_candidates WHERE status='open'").fetchone()[0] >= 1
    bib = parse_import((FIXTURES / "snowball.bib").read_bytes(), "bibtex")
    assert len(bib) == 1 and bib[0]["record_id"] == "BIB-01"


def test_v1_rules_keep_missing_and_invalid_quotes_for_review():
    branches = [{"id": "B1"}, {"id": "B2"}]
    exclusions = [{"id": "E1"}]
    assert evaluate_assessment(branches, exclusions, {}, "Title", "")["label"] == "Unsure"
    assessment = {"branches": [{"id": "B1", "answer": "YES", "quote": "not in source"}, {"id": "B2", "answer": "UNKNOWN", "quote": ""}],
                  "exclusions": [{"id": "E1", "answer": "NO", "quote": "source"}]}
    result = evaluate_assessment(branches, exclusions, assessment, "Title", "source")
    assert result["label"] == "Unsure" and result["invalid_output"]


def test_v2_evidence_and_stale_pdf(study):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    saved = save_evidence(db, project, revision, paper, "Kết quả", "0.8", document, 1, QUOTE, "researcher", numeric_result_verified=True)
    assert evidence_for(db, paper, revision)[0]["id"] == saved
    with pytest.raises(ValueError):
        save_evidence(db, project, revision, paper, "Kết quả", "0.8", document, 1, "invented quote", "researcher")
    attach_pdf(db, project, paper, (FIXTURES / "source.pdf").read_bytes())
    assert current_v2(db, paper, revision) is None


def test_corrupt_pdf_and_missing_abstract(study):
    db, project, revision, _ = study
    import_csv(study)
    paper = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Museum dialogue evaluation")
    assert propose_v1("Museum dialogue evaluation", "", {}, "synthetic")["label"] == "Unsure"
    decide(db, project, revision, paper, "V1", "Unsure", "No abstract", "", "researcher")
    attach_pdf(db, project, paper, (FIXTURES / "corrupt.pdf").read_bytes())
    assert latest_document(db, paper)["status"] == "parse_failed"
    with pytest.raises(ValueError):
        decide(db, project, revision, paper, "V2", "INCLUDE", "Full text", QUOTE, "researcher", page=1)
    decide(db, project, revision, paper, "V2", "UNAVAILABLE", "Cannot retrieve", "", "researcher")
    assert current_v2(db, paper, revision)["label"] == "UNAVAILABLE"
    attach_pdf(db, project, paper, (FIXTURES / "source.pdf").read_bytes())
    assert current_v2(db, paper, revision) is None


def test_unavailable_v2_requires_review_when_new_pdf_has_same_timestamp(study):
    db, project, revision, _ = study
    import_csv(study)
    paper = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Museum dialogue evaluation")
    decide(db, project, revision, paper, "V1", "Unsure", "No abstract", "", "researcher")
    decide(db, project, revision, paper, "V2", "UNAVAILABLE", "Cannot retrieve", "", "researcher")
    v2_time = db.connection.execute("SELECT created_at FROM screening_decisions WHERE paper_id=? AND stage='V2'", (paper,)).fetchone()[0]
    document = attach_pdf(db, project, paper, (FIXTURES / "source.pdf").read_bytes())
    with db.connection:
        db.connection.execute("UPDATE documents SET created_at=? WHERE id=?", (v2_time, document))
    assert current_v2(db, paper, revision) is None
    snapshot = get_snapshot(db, create_snapshot(db, revision))
    assert compute_prisma(snapshot["content"])["main"]["v2_pending"] == 1


def test_snowball_and_blind_review(study):
    db, project, revision, _ = study
    paper, _ = included_paper(study)
    seed = approve_seed(db, project, revision, paper, "researcher", ["P", "I", "O"], 15)
    raw = (FIXTURES / "snowball.bib").read_bytes()
    result = import_snowball(db, seed, "back", raw, "bibtex", 1, "")
    assert db.connection.execute("SELECT added FROM snowball_runs WHERE id=?", (result,)).fetchone()[0] == 1
    assert any(p["title"] == "Methods for Heritage Question Answering" for p in list_papers(db, project, revision))
    _, packet = create_v1_packet(db, project, revision, seed=12, ratio=1.0)
    text = packet.decode("utf-8-sig")
    for row in csv.DictReader(io.StringIO(text)):
        assert row["label"] == row["reason"] == row["reviewer"] == ""


def test_snapshot_draft_is_repeatable_and_official_is_blocked(study):
    db, project, revision, _ = study
    included_paper(study)
    snapshot = create_snapshot(db, revision)
    first = export_snapshot(db, snapshot, "draft")
    second = export_snapshot(db, snapshot, "draft")
    with zipfile.ZipFile(io.BytesIO(first)) as a, zipfile.ZipFile(io.BytesIO(second)) as b:
        assert set(a.namelist()) == set(b.namelist())
        for name in a.namelist():
            if "manifest" not in name:
                assert a.read(name) == b.read(name)
    with pytest.raises(ValueError, match="Chưa đủ điều kiện"):
        export_snapshot(db, snapshot, "official")


def test_backup_restore_with_unicode_paths(study, isolated_data_dir, tmp_path):
    db, project, revision, _ = study
    paper, _ = included_paper(study)
    archive = tmp_path / "sao lưu.zip"
    target = tmp_path / "khôi phục dữ liệu"
    backup(isolated_data_dir, archive)
    restore(archive, target)
    with open_store(target) as recovered:
        assert list_projects(recovered)[0].id == project
        assert latest_document(recovered, paper)["status"] == "parsed"
        assert Path(latest_document(recovered, paper)["path"]).is_file()


def test_pdf_survives_long_path_backup_and_restore(study, isolated_data_dir, tmp_path):
    paper, _ = included_paper(study)
    archive = tmp_path / "papers.zip"
    backup(isolated_data_dir, archive)
    target = tmp_path / ("research-" * 12) / ("archive-" * 12)
    restore(archive, target)
    with open_store(target) as recovered:
        path = Path(latest_document(recovered, paper)["path"])
        assert len(str(path)) > 260
        assert path.read_bytes() == (FIXTURES / "source.pdf").read_bytes()


def test_openalex_success_and_429_offline(fake_services):
    fake_services.enqueue("GET", "/works", {"json": {"meta": {"count": 1}, "results": []}},
                          {"status": 429, "headers": {"Retry-After": "1"}, "json": {}})
    assert search_openalex("heritage")["meta"]["count"] == 1
    from slr_engine.core.jobs import RetryLater
    with pytest.raises(RetryLater):
        search_openalex("heritage")
    assert len(fake_services.requests) == 2


def test_crosscheck_is_blind_independent_and_adjudicated(study):
    db, project, revision, _ = study
    paper, doc = included_paper(study)
    evidence = save_evidence(db, project, revision, paper, "Kết quả", "0.8", doc, 1, QUOTE, "researcher")
    packet_id, raw = create_v1_packet(db, project, revision, 42, ratio=1)
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    assert len(rows) == 1 and rows[0]["label"] == rows[0]["reason"] == ""
    rows[0].update(label="EXCLUDE", reason="Synthetic disagreement", reviewer="researcher")
    def packet_bytes():
        out = io.StringIO(newline="")
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        return out.getvalue().encode("utf-8")
    with pytest.raises(ValueError, match="khác"):
        import_v1_reviews(db, packet_id, packet_bytes())
    rows[0]["reviewer"] = "synthetic-independent-reviewer"
    assert import_v1_reviews(db, packet_id, packet_bytes()) == 1
    review = db.connection.execute("SELECT id FROM independent_reviews WHERE packet_id=?", (packet_id,)).fetchone()[0]
    assert resolve_conflict(db, project, revision, "v1", review, "INCLUDE", "Review source", "researcher")
    with pytest.raises(ValueError, match="khác"):
        save_evidence_review(db, project, revision, evidence, "researcher", "0.4", "self review")
    evidence_review = save_evidence_review(db, project, revision, evidence, "synthetic-independent-reviewer", "0.4", "disagreement")
    assert resolve_conflict(db, project, revision, "evidence", evidence_review, "0.8", "Source checked", "researcher")


def test_contributions_duplicate_and_synthesis_provenance(study):
    db, project, revision, _ = study
    paper, document = included_paper(study)
    digest = get_protocol(db, revision)["hash"]
    ids = []
    for name in ("contribution-a.json", "contribution-b.json"):
        bundle = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
        bundle["protocol_hash"] = digest
        ids.append(import_contribution(db, project, revision, json.dumps(bundle).encode()))
    assert len(set(ids)) == 2
    mapped = db.connection.execute("SELECT paper_id FROM contribution_items WHERE contribution_id IN (?,?)", ids).fetchall()
    assert [row[0] for row in mapped] == [paper, paper]
    labels = {r[0] for r in db.connection.execute("SELECT label FROM contribution_decisions WHERE contribution_id IN (?,?)", ids)}
    assert labels == {"INCLUDE", "EXCLUDE"}
    evidence = save_evidence(db, project, revision, paper, "Kết quả", "0.8", document, 1, QUOTE, "researcher")
    counter = save_evidence(db, project, revision, paper, "Hạn chế", "0.4", document, 3,
                            "Counter-evidence: recall fell to 0.4 on a second synthetic dataset.", "researcher")
    claim = save_claim(db, project, revision, "RQ1", "The result varies by synthetic dataset.", [evidence], "researcher", [counter])
    roles = {r[0] for r in db.connection.execute("SELECT role FROM claim_links WHERE claim_id=?", (claim,))}
    assert roles == {"support", "counter"}


def test_prisma_main_and_snowball_reconcile(study):
    db, project, revision, _ = study
    main, _ = included_paper(study)
    raw = (FIXTURES / "records.ris").read_bytes()
    import_records(db, project, revision, "Synthetic B", parse_import(raw, "ris"), raw=raw)
    for candidate in list_candidates(db, project):
        if candidate["status"] == "open":
            resolve_candidate(db, project, candidate["id"], "keep_both", "researcher")
    papers = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
    absent = papers["Museum dialogue evaluation"]
    other = papers["Heritage language models"]
    excluded = papers["Agricultural machinery"]
    conflict = papers["A conflicting title using the same identifier"]
    decide(db, project, revision, absent, "V1", "Unsure", "Missing abstract", "", "researcher")
    decide(db, project, revision, absent, "V2", "UNAVAILABLE", "Missing PDF", "", "researcher")
    decide(db, project, revision, other, "V1", "INCLUDE", "Method", "", "researcher")
    decide(db, project, revision, other, "V2", "UNAVAILABLE", "Missing PDF", "", "researcher")
    decide(db, project, revision, excluded, "V1", "EXCLUDE", "Agriculture", "tractors", "researcher")
    decide(db, project, revision, conflict, "V1", "Unsure", "Need full text", "", "researcher")
    attach_pdf(db, project, conflict, (FIXTURES / "source.pdf").read_bytes())
    decide(db, project, revision, conflict, "V2", "EXCLUDE", "Out of scope", QUOTE, "researcher", page=1)
    seed = approve_seed(db, project, revision, main, "researcher", ["P", "I", "O"], 15)
    raw = (FIXTURES / "snowball.bib").read_bytes()
    import_snowball(db, seed, "back", raw, "bibtex", 1, "")
    snow = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Methods for Heritage Question Answering")
    decide(db, project, revision, snow, "V1", "INCLUDE", "Method", "synthetic method", "researcher")
    attach_pdf(db, project, snow, (FIXTURES / "source.pdf").read_bytes())
    decide(db, project, revision, snow, "V2", "INCLUDE", "Full text", QUOTE, "researcher", page=1)
    snapshot = get_snapshot(db, create_snapshot(db, revision))
    prisma = compute_prisma(snapshot["content"])
    assert prisma["main"]["identified"] == 6 and prisma["main"]["after_dedup"] == 5
    assert prisma["main"]["v1_excluded"] == 1
    assert prisma["main"]["v2_eligible"] == 4
    assert prisma["main"]["v2_included"] == 1 and prisma["main"]["v2_excluded"] == 1
    assert prisma["main"]["v2_unavailable"] == 2
    assert prisma["snowball"]["identified"] == prisma["snowball"]["v2_included"] == 1
    assert prisma["included_total"] == 2


def test_pilot_requires_reference_and_approval_before_full_run(study, fake_services):
    db, project, revision, _ = study
    import_csv(study)
    paper = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Museum question answering")
    frozen = freeze_screening_input(db, project, revision)
    all_papers = [p["id"] for p in list_papers(db, project, revision)]
    tags = {"json": {"models": [{"name": "synthetic-model", "digest": "synthetic-digest"}]}}
    version = {"json": {"version": "synthetic-1"}}
    fake_services.enqueue("GET", "/api/tags", *([tags] * 5))
    fake_services.enqueue("GET", "/api/version", *([version] * 5))
    pilot = create_screening_run(db, project, revision, "pilot", "synthetic-model", [paper], frozen, 42)
    with pytest.raises(ValueError, match="nhãn tham chiếu"):
        start_pilot(db, pilot)
    with pytest.raises(ValueError, match="pilot"):
        create_screening_run(db, project, revision, "full", "synthetic-model", all_papers, frozen)
    save_reference(db, pilot, paper, "INCLUDE", "synthetic-reviewer")
    start_pilot(db, pilot)
    assessment = {"branches": [{"id": "B1", "answer": "YES", "quote": "Heritage question answering"},
                                {"id": "B2", "answer": "UNKNOWN", "quote": ""}],
                  "exclusions": [{"id": "E1", "answer": "NO", "quote": "recall to 0.8"}]}
    fake_services.enqueue("POST", "/api/generate", {"json": {"response": json.dumps(assessment)}})
    process_v1_paper(db, {"run_id": pilot, "paper_id": paper})
    assert pilot_report(db, pilot)["retain_recall"] == 1.0
    approve_pilot(db, pilot, "researcher")
    run = create_screening_run(db, project, revision, "full", "synthetic-model", all_papers, frozen)
    assert db.connection.execute("SELECT pilot_run_id FROM screening_runs WHERE id=?", (run,)).fetchone()[0] == pilot


@pytest.mark.parametrize(("count", "expected"), [(11, False), (12, True)])
def test_w7_p1_boundary(count, expected):
    decisions, documents = [], []
    for i in range(count):
        pid, v1id, docid = f"paper-{i}", f"v1-{i}", f"doc-{i}"
        decisions.extend([{"paper_id": pid, "stage": "V1", "id": v1id, "label": "INCLUDE"},
                          {"paper_id": pid, "stage": "V2", "id": f"v2-{i}", "label": "INCLUDE",
                           "basis_v1_id": v1id, "document_id": docid}])
        documents.append({"paper_id": pid, "id": docid, "status": "parsed", "integrity": "verified"})
    content = {"decisions": decisions, "documents": documents, "evidence": [],
               "protocol": {"content": {"profile": "SWT302 W7"}}}
    assert quality_gates(content)["P1"]["pass"] is expected


def test_w7_p2_p5_thresholds_and_verification_flags():
    decisions, documents, evidence = [], [], []
    for i in range(10):
        pid, v1id, docid = f"paper-{i}", f"v1-{i}", f"doc-{i}"
        decisions.extend([{"paper_id": pid, "stage": "V1", "id": v1id, "label": "INCLUDE"},
                          {"paper_id": pid, "stage": "V2", "id": f"v2-{i}", "label": "INCLUDE",
                           "basis_v1_id": v1id, "document_id": docid}])
        documents.append({"paper_id": pid, "id": docid, "status": "parsed", "integrity": "verified"})
        for field, value, present in (("Tool/LLM", "model", i < 9), ("Kết quả", "0.8", i < 5),
                                      ("Hạn chế", "small sample", i < 5), ("Metric", "recall@10", True)):
            if present:
                evidence.append({"paper_id": pid, "document_id": docid, "field": field, "value": value,
                                 "numeric_result_verified": field == "Kết quả",
                                 "specific_metric_verified": field == "Metric"})
    content = {"decisions": decisions, "documents": documents, "evidence": evidence,
               "protocol": {"content": {"profile": "SWT302 W7"}}}
    gates = quality_gates(content)
    assert not gates["P1"]["pass"]
    assert all(gates[key]["pass"] for key in ("P2", "P3", "P4", "P5"))
    evidence[:] = [row for row in evidence if not (
        (row["field"] == "Tool/LLM" and row["paper_id"] == "paper-0") or
        (row["field"] == "Hạn chế" and row["paper_id"] == "paper-0"))]
    for row in evidence:
        if row["paper_id"] == "paper-0" and row["field"] == "Kết quả":
            row["numeric_result_verified"] = False
        if row["paper_id"] == "paper-0" and row["field"] == "Metric":
            row["specific_metric_verified"] = False
    gates = quality_gates(content)
    assert all(not gates[key]["pass"] for key in ("P2", "P3", "P4", "P5"))


def test_propose_v1_rejects_credential_host_confusion(monkeypatch):
    monkeypatch.setattr("slr_engine.workflows.screening.screening.httpx.post",
                        lambda *a, **kw: (_ for _ in ()).throw(AssertionError("Network must not be called")))
    with pytest.raises(ValueError):
        propose_v1("Title", "Abstract text", {}, "model", base_url="http://127.0.0.1:11434@evil.example")

