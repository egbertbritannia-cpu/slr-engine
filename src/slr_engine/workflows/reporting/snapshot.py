"""Freeze the research record for review and export."""

import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.workflows.protocol import require_frozen
from slr_engine.workflows.extraction.documents import document_integrity


def _rows(db, sql: str, params: tuple) -> list[dict]:
    cursor = db.connection.execute(sql, params)
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _strip_defaults(rows: list[dict], defaults: dict[str, object]) -> list[dict]:
    if not rows:
        return rows
    cleaned = []
    for row in rows:
        item = dict(row)
        for key, default_val in defaults.items():
            if key in item and item[key] == default_val:
                del item[key]
        cleaned.append(item)
    return cleaned


def create_snapshot(db, revision: str) -> str:
    protocol = require_frozen(db, revision)
    project_id = protocol["project_id"]
    # A deferred read transaction gives every query the same SQLite view.
    db.connection.execute("BEGIN")
    try:
        content = {
            "protocol": protocol,
            "papers": _rows(db, "SELECT * FROM papers WHERE project_id=? ORDER BY id", (project_id,)),
            "source_runs": _rows(db, "SELECT * FROM source_runs WHERE project_id=? AND protocol_id=? AND scope='official' ORDER BY id", (project_id, revision)),
            "source_integrity_reviews": _rows(db, "SELECT i.* FROM source_integrity_reviews i JOIN source_runs r ON r.id=i.source_run_id WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY i.rowid", (project_id, revision)),
            "source_records": _rows(db, "SELECT s.* FROM source_records s JOIN source_runs r ON r.id=s.run_id WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY s.rowid", (project_id, revision)),
            "source_errors": _rows(db, "SELECT e.* FROM source_errors e JOIN source_runs r ON r.id=e.run_id WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY e.rowid", (project_id, revision)),
            "dedup_links": _rows(db, "SELECT d.* FROM dedup_links d JOIN source_records s ON s.id=d.source_record_id JOIN source_runs r ON r.id=s.run_id WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY d.rowid", (project_id, revision)),
            "metadata_updates": _rows(db, "SELECT u.* FROM paper_metadata_updates u JOIN source_records s ON s.id=u.source_record_id JOIN source_runs r ON r.id=s.run_id WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY u.rowid", (project_id, revision)),
            "dedup_candidates": _rows(db, "SELECT * FROM dedup_candidates WHERE project_id=? ORDER BY rowid", (project_id,)),
            "paper_aliases": _rows(db, "SELECT a.* FROM paper_aliases a JOIN papers p ON p.id=a.duplicate_id WHERE p.project_id=? ORDER BY a.duplicate_id", (project_id,)),
            "search_batches": _rows(db, "SELECT * FROM search_batches WHERE project_id=? AND protocol_id=? AND scope='official' ORDER BY id", (project_id, revision)),
            "search_authorizations": _rows(db, "SELECT * FROM search_authorizations WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "source_run_authorizations": _rows(db, "SELECT a.* FROM source_run_authorizations a JOIN source_runs r ON r.id=a.source_run_id WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official' ORDER BY a.source_run_id", (project_id, revision)),
            "screening_inputs": _rows(db, "SELECT * FROM screening_inputs WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "screening_runs": _rows(db, "SELECT * FROM screening_runs WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "screening_proposals": _rows(db, "SELECT p.* FROM screening_proposals p JOIN screening_runs r ON r.id=p.run_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY p.rowid", (project_id, revision)),
            "pilot_reference": _rows(db, "SELECT p.* FROM pilot_reference p JOIN screening_runs r ON r.id=p.run_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY p.run_id,p.paper_id", (project_id, revision)),
            "v2_runs": _rows(db, "SELECT * FROM v2_runs WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "v2_page_results": _rows(db, "SELECT p.* FROM v2_page_results p JOIN v2_runs r ON r.id=p.run_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY p.run_id,p.task_key", (project_id, revision)),
            "extraction_runs": _rows(db, "SELECT * FROM evidence_extraction_runs WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "extraction_proposals": _rows(db, "SELECT p.* FROM evidence_proposals p JOIN evidence_extraction_runs r ON r.id=p.run_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY p.rowid", (project_id, revision)),
            "extraction_results": _rows(db, "SELECT p.* FROM evidence_page_results p JOIN evidence_extraction_runs r ON r.id=p.run_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY p.run_id,p.task_key", (project_id, revision)),
            "synthesis_runs": _rows(db, "SELECT * FROM synthesis_runs WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "synthesis_results": _rows(db, "SELECT p.* FROM synthesis_results p JOIN synthesis_runs r ON r.id=p.run_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY p.run_id,p.batch_index", (project_id, revision)),
            "synthesis_suggestions": _rows(db, "SELECT p.* FROM synthesis_suggestions p JOIN synthesis_runs r ON r.id=p.run_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY p.rowid", (project_id, revision)),
            "decisions": _rows(db, "SELECT * FROM screening_decisions WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "documents": _rows(db, "SELECT d.id,d.paper_id,d.sha256,d.path,d.status,d.pages,d.created_at FROM documents d JOIN papers p ON p.id=d.paper_id WHERE p.project_id=? ORDER BY d.rowid", (project_id,)),
            "document_origins": _rows(db, "SELECT o.* FROM document_origins o JOIN documents d ON d.id=o.document_id JOIN papers p ON p.id=d.paper_id WHERE p.project_id=? ORDER BY o.document_id", (project_id,)),
            "document_transcriptions": _rows(db, "SELECT t.* FROM document_transcriptions t JOIN documents d ON d.id=t.document_id JOIN papers p ON p.id=d.paper_id WHERE p.project_id=? ORDER BY t.created_at,t.document_id", (project_id,)),
            "evidence": _rows(db, "SELECT e.* FROM evidence_values e JOIN papers p ON p.id=e.paper_id WHERE p.project_id=? AND e.protocol_id=? ORDER BY e.rowid", (project_id, revision)),
            "rubrics": _rows(db, "SELECT * FROM rubric_assessments WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "claims": _rows(db, "SELECT * FROM claims WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "claim_retractions": _rows(db, "SELECT r.* FROM claim_retractions r JOIN claims c ON c.id=r.claim_id WHERE c.project_id=? AND c.protocol_id=? ORDER BY r.rowid", (project_id, revision)),
            "claim_links": _rows(db, "SELECT l.* FROM claim_links l JOIN claims c ON c.id=l.claim_id WHERE c.project_id=? AND c.protocol_id=? ORDER BY l.claim_id,l.role,l.evidence_id", (project_id, revision)),
            "research_gaps": _rows(db, "SELECT * FROM research_gaps WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "review_notes": _rows(db, "SELECT * FROM review_notes WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "stage_reviews": _rows(db, "SELECT * FROM stage_reviews WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "packets": _rows(db, "SELECT * FROM review_packets WHERE project_id=? AND protocol_id=? ORDER BY id", (project_id, revision)),
            "evidence_packets": _rows(db, "SELECT * FROM evidence_packets WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "independent_reviews": _rows(db, "SELECT i.* FROM independent_reviews i JOIN review_packets r ON r.id=i.packet_id WHERE r.project_id=? AND r.protocol_id=? ORDER BY i.rowid", (project_id, revision)),
            "evidence_reviews": _rows(db, "SELECT * FROM evidence_reviews WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "critic_findings": _rows(db, "SELECT * FROM critic_findings WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "resolutions": _rows(db, "SELECT * FROM conflict_resolutions WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "seeds": _rows(db, "SELECT * FROM snowball_seeds WHERE project_id=? AND protocol_id=? ORDER BY id", (project_id, revision)),
            "seed_reviews": _rows(db, "SELECT r.* FROM snowball_seed_reviews r JOIN snowball_seeds s ON s.id=r.seed_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY r.rowid", (project_id, revision)),
            "snowball_runs": _rows(db, "SELECT s.* FROM snowball_runs s JOIN snowball_seeds a ON a.id=s.seed_id WHERE a.project_id=? AND a.protocol_id=? ORDER BY s.id", (project_id, revision)),
            "citation_batches": _rows(db, "SELECT b.* FROM citation_batches b JOIN snowball_runs r ON r.id=b.snowball_run_id JOIN snowball_seeds s ON s.id=r.seed_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY b.id", (project_id, revision)),
            "citation_pages": _rows(db, "SELECT p.* FROM citation_pages p JOIN citation_batches b ON b.id=p.batch_id JOIN snowball_runs r ON r.id=b.snowball_run_id JOIN snowball_seeds s ON s.id=r.seed_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY p.id", (project_id, revision)),
            "contributions": _rows(db, "SELECT * FROM contributions WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "contribution_items": _rows(db, "SELECT i.* FROM contribution_items i JOIN contributions c ON c.id=i.contribution_id WHERE c.project_id=? AND c.protocol_id=? ORDER BY i.contribution_id,i.external_id", (project_id, revision)),
            "contribution_decisions": _rows(db, "SELECT d.* FROM contribution_decisions d JOIN contributions c ON c.id=d.contribution_id WHERE c.project_id=? AND c.protocol_id=? ORDER BY d.rowid", (project_id, revision)),
            "contribution_evidence": _rows(db, "SELECT e.* FROM contribution_evidence e JOIN contributions c ON c.id=e.contribution_id WHERE c.project_id=? AND c.protocol_id=? ORDER BY e.rowid", (project_id, revision)),
            "ai_graph_edges": _rows(db, "SELECT * FROM ai_graph_edges WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "ai_passages": _rows(db, "SELECT * FROM ai_passages WHERE project_id=? ORDER BY rowid", (project_id,)),
            "ai_document_indexes": _rows(db, "SELECT i.* FROM ai_document_indexes i JOIN documents d ON d.id=i.document_id JOIN papers p ON p.id=d.paper_id WHERE p.project_id=? ORDER BY i.updated_at DESC", (project_id,)),
            "ai_graph_reviews": _rows(db, "SELECT r.* FROM ai_graph_reviews r JOIN ai_graph_edges e ON e.id=r.edge_id WHERE e.project_id=? AND e.protocol_id=? ORDER BY r.rowid", (project_id, revision)),
            "ai_rag_runs": _rows(db, "SELECT r.* FROM ai_rag_runs r JOIN snapshots s ON s.id=r.snapshot_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY r.rowid", (project_id, revision)),
            "ai_retrieval_runs": _rows(db, "SELECT r.* FROM ai_retrieval_runs r JOIN snapshots s ON s.id=r.snapshot_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY r.rowid", (project_id, revision)),
            "ai_retrieval_batches": _rows(db, "SELECT b.* FROM ai_retrieval_batches b JOIN snapshots s ON s.id=b.snapshot_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY b.rowid", (project_id, revision)),
            "ai_claim_traces": _rows(db, "SELECT t.* FROM ai_claim_traces t JOIN claims c ON c.id=t.claim_id WHERE c.project_id=? AND c.protocol_id=? ORDER BY t.rowid", (project_id, revision)),
            "ai_claim_assessments": _rows(db, "SELECT a.* FROM ai_claim_assessments a JOIN ai_rag_runs r ON r.id=a.rag_run_id JOIN snapshots s ON s.id=r.snapshot_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY a.rowid", (project_id, revision)),
            "ai_evaluation_reports": _rows(db, "SELECT r.* FROM ai_evaluation_reports r JOIN snapshots s ON s.id=r.snapshot_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY r.rowid", (project_id, revision)),
            "ai_pdf_attempts": _rows(db, "SELECT * FROM ai_pdf_attempts WHERE project_id=? ORDER BY rowid", (project_id,)),
            "ai_evaluation_sets": _rows(db, "SELECT * FROM ai_evaluation_sets WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
            "ai_invalid_outputs": _rows(db, "SELECT * FROM ai_invalid_outputs WHERE project_id=? AND protocol_id=? ORDER BY rowid", (project_id, revision)),
        }
        retracted_claim_ids = {row["claim_id"] for row in content["claim_retractions"]}
        content["retracted_claims"] = [claim for claim in content["claims"] if claim["id"] in retracted_claim_ids]
        content["claims"] = [claim for claim in content["claims"] if claim["id"] not in retracted_claim_ids]
        content["claim_links"] = [link for link in content["claim_links"] if link["claim_id"] not in retracted_claim_ids]
        content["ai_claim_traces"] = [trace for trace in content["ai_claim_traces"]
                                      if trace["claim_id"] not in retracted_claim_ids]
        # Exploration is available for pilots but cannot silently enter the formal record.
        official_ids = {row["paper_id"] for row in content["source_records"]}
        for key in ("papers", "decisions", "documents", "evidence", "rubrics", "independent_reviews", "evidence_reviews"):
            field = "id" if key == "papers" else "paper_id"
            content[key] = [row for row in content[key] if row.get(field) in official_ids]
        for runs_key, dependent_keys in (("v2_runs", ("v2_page_results",)),
                                         ("extraction_runs", ("extraction_proposals", "extraction_results"))):
            content[runs_key] = [row for row in content[runs_key] if row["paper_id"] in official_ids]
            run_ids = {row["id"] for row in content[runs_key]}
            for key in dependent_keys:
                content[key] = [row for row in content[key] if row["run_id"] in run_ids]
        extraction_run_ids = {row["id"] for row in content["extraction_runs"]}
        content["ai_invalid_outputs"] = [
            row for row in content["ai_invalid_outputs"]
            if row["kind"] != "extraction" or row["run_id"] in extraction_run_ids
        ]
        evidence_ids = {row["id"] for row in content["evidence"]}
        content["ai_graph_edges"] = [edge for edge in content["ai_graph_edges"]
                                    if edge["source_evidence_id"] in evidence_ids
                                    and edge["target_evidence_id"] in evidence_ids]
        edge_ids = {edge["id"] for edge in content["ai_graph_edges"]}
        content["ai_graph_reviews"] = [review for review in content["ai_graph_reviews"]
                                       if review["edge_id"] in edge_ids]
        content["ai_passages"] = [passage for passage in content["ai_passages"]
                                  if passage["paper_id"] in official_ids]
        official_documents = {row["id"] for row in content["documents"]}
        content["ai_document_indexes"] = [index for index in content["ai_document_indexes"]
                                           if index["document_id"] in official_documents]
        content["ai_pdf_attempts"] = [attempt for attempt in content["ai_pdf_attempts"]
                                      if attempt["paper_id"] in official_ids]
        content["critic_findings"] = [row for row in content["critic_findings"] if row["evidence_id"] in evidence_ids]
        content["dedup_candidates"] = [row for row in content["dedup_candidates"]
                                       if row["paper_a"] in official_ids or row["paper_b"] in official_ids]
        content["papers"] = _strip_defaults(
            content["papers"],
            {"retraction_status": "unknown", "retraction_source": None},
        )
        content["dedup_candidates"] = _strip_defaults(
            content["dedup_candidates"],
            {"confidence_score": None, "confidence_tier": None},
        )
        content["extraction_proposals"] = _strip_defaults(
            content["extraction_proposals"],
            {"bbox_json": None},
        )
        content["evidence"] = _strip_defaults(
            content["evidence"],
            {
                "bbox_json": None,
                "study_id": None,
                "parent_row_id": None,
                "arm_label": None,
                "timepoint_label": None,
                "repeat_index": None,
            },
        )
        content["rubrics"] = _strip_defaults(
            content["rubrics"],
            {"framework": "SWT302_4ITEM", "domain_judgments": None},
        )
        studies = _rows(
            db,
            "SELECT * FROM studies WHERE project_id=? AND protocol_id=? ORDER BY id",
            (project_id, revision),
        )
        study_papers = [
            row for row in _rows(
                db,
                "SELECT sp.* FROM study_papers sp JOIN studies s ON s.id=sp.study_id WHERE s.project_id=? AND s.protocol_id=? ORDER BY sp.study_id, sp.paper_id",
                (project_id, revision),
            )
            if row["paper_id"] in official_ids
        ]
        source_usage_policies = _rows(
            db,
            "SELECT * FROM source_usage_policies WHERE project_id=? ORDER BY issn, id",
            (project_id,),
        )
        if studies:
            content["studies"] = studies
        if study_papers:
            content["study_papers"] = study_papers
        if source_usage_policies:
            content["source_usage_policies"] = source_usage_policies
        for source in content["source_runs"]:
            source["integrity"] = (document_integrity(source["raw_path"], source["raw_sha256"])
                                   if source.get("raw_path") and source.get("raw_sha256") else "unverified")
        for document in content["documents"]:
            document["integrity"] = document_integrity(document["path"], document["sha256"])
            if document["integrity"] != "verified":
                document["status"] = "file_" + document["integrity"]
        text = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        snapshot_id = str(uuid4())
        # End the consistent read view before writing. In WAL mode upgrading a
        # long-lived read transaction can fail if a worker committed meanwhile.
        db.connection.commit()
        with db.connection:
            db.connection.execute("INSERT INTO snapshots VALUES (?,?,?,?,?,?)",
                (snapshot_id, project_id, revision, text, hashlib.sha256(text.encode()).hexdigest(),
                 datetime.now(timezone.utc).isoformat()))
    except Exception:
        db.connection.rollback()
        raise
    return snapshot_id


def get_snapshot(db, snapshot_id: str) -> dict:
    row = db.connection.execute("SELECT content,sha256,created_at FROM snapshots WHERE id=?", (snapshot_id,)).fetchone()
    if not row or hashlib.sha256(row[0].encode()).hexdigest() != row[1]:
        raise ValueError("Snapshot không tồn tại hoặc bị thay đổi.")
    return {"id": snapshot_id, "content": json.loads(row[0]), "sha256": row[1], "created_at": row[2]}
