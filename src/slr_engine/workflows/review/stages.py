"""Human review checkpoints for the research workflow."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from slr_engine.core.store import Store
from slr_engine.workflows.protocol import require_frozen

STAGES = (
    "protocol", "discovery", "v1", "v2", "snowball",
    "evidence", "crosscheck", "quality", "synthesis",
)


def record_review(db: Store, project_id: str, revision: str, stage: str, status: str, actor: str, note: str) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    if stage not in STAGES or status not in ("reviewing", "approved", "needs_changes"):
        raise ValueError("Trạng thái giai đoạn không hợp lệ.")
    if not actor.strip():
        raise ValueError("Cần tên người kiểm định.")
    record_id = str(uuid4())
    now_dt = datetime.now(timezone.utc)
    latest_in = _stage_input_timestamps(db, project_id, revision).get(stage, "")
    if latest_in:
        try:
            in_dt = datetime.fromisoformat(latest_in)
            if now_dt <= in_dt:
                now_dt = in_dt + timedelta(microseconds=1)
        except ValueError:
            pass
    with db.connection:
        db.connection.execute(
            "INSERT INTO stage_reviews VALUES (?,?,?,?,?,?,?,?)",
            (record_id, project_id, revision, stage, status, actor.strip(), note.strip(),
             now_dt.isoformat()),
        )
    return record_id


def latest_reviews(db: Store, project_id: str, revision: str) -> dict[str, dict]:
    rows = db.connection.execute(
        "SELECT stage,status,actor,note,created_at FROM stage_reviews WHERE project_id=? AND protocol_id=? ORDER BY rowid",
        (project_id, revision),
    ).fetchall()
    return {stage: {"status": status, "actor": actor, "note": note, "created_at": created_at}
            for stage, status, actor, note, created_at in rows}


def _stage_input_timestamps(db: Store, project_id: str, revision: str) -> dict[str, str]:
    def latest(sql, params=(project_id, revision)):
        return db.connection.execute(sql, params).fetchone()[0] or ""

    discovery = max(
        latest("SELECT MAX(created_at) FROM source_runs WHERE project_id=? AND protocol_id=? AND scope='official'"),
        latest("SELECT MAX(updated_at) FROM search_batches WHERE project_id=? AND protocol_id=? AND scope='official'"),
        latest("""SELECT MAX(COALESCE(e.resolved_at,e.created_at)) FROM source_errors e JOIN source_runs r ON r.id=e.run_id
                  WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official'"""),
        latest("""SELECT MAX(u.created_at) FROM paper_metadata_updates u JOIN source_records s ON s.id=u.source_record_id
                  JOIN source_runs r ON r.id=s.run_id WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official'"""),
        latest("""SELECT MAX(i.created_at) FROM source_integrity_reviews i JOIN source_runs r ON r.id=i.source_run_id
                  WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official'"""),
        latest("""SELECT MAX(COALESCE(c.resolved_at,c.created_at)) FROM dedup_candidates c WHERE c.project_id=?
                  AND EXISTS (SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                              WHERE r.protocol_id=? AND r.scope='official' AND s.paper_id IN (c.paper_a,c.paper_b))"""),
        latest("""SELECT MAX(a.created_at) FROM paper_aliases a JOIN papers p ON p.id=a.duplicate_id
                  WHERE p.project_id=?""", (project_id,)),
    )
    v1 = latest("SELECT MAX(created_at) FROM screening_decisions WHERE project_id=? AND protocol_id=? AND stage='V1'")
    v2 = latest("SELECT MAX(created_at) FROM screening_decisions WHERE project_id=? AND protocol_id=? AND stage='V2'")
    documents = latest("""SELECT MAX(d.created_at) FROM documents d JOIN papers p ON p.id=d.paper_id
        WHERE p.project_id=? AND EXISTS (SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                                        WHERE s.paper_id=p.id AND r.protocol_id=? AND r.scope='official')""")
    evidence = latest("""SELECT MAX(e.created_at) FROM evidence_values e JOIN papers p ON p.id=e.paper_id
                          WHERE p.project_id=? AND e.protocol_id=?""")
    rubric = latest("SELECT MAX(created_at) FROM rubric_assessments WHERE project_id=? AND protocol_id=?")
    snow = max(
        latest("SELECT MAX(created_at) FROM snowball_seeds WHERE project_id=? AND protocol_id=?"),
        latest("""SELECT MAX(r.created_at) FROM snowball_seed_reviews r JOIN snowball_seeds s ON s.id=r.seed_id
                  WHERE s.project_id=? AND s.protocol_id=?"""),
        latest("""SELECT MAX(r.created_at) FROM snowball_runs r JOIN snowball_seeds s ON s.id=r.seed_id
                  WHERE s.project_id=? AND s.protocol_id=?"""),
        latest("""SELECT MAX(b.updated_at) FROM citation_batches b JOIN snowball_runs r ON r.id=b.snowball_run_id
                  JOIN snowball_seeds s ON s.id=r.seed_id WHERE s.project_id=? AND s.protocol_id=?"""),
    )
    crosscheck = max(
        latest("""SELECT MAX(i.created_at) FROM independent_reviews i JOIN review_packets r ON r.id=i.packet_id
                  WHERE r.project_id=? AND r.protocol_id=?"""),
        latest("SELECT MAX(created_at) FROM evidence_reviews WHERE project_id=? AND protocol_id=?"),
        latest("SELECT MAX(created_at) FROM conflict_resolutions WHERE project_id=? AND protocol_id=?"),
    )
    synthesis = max(
        latest("SELECT MAX(created_at) FROM claims WHERE project_id=? AND protocol_id=?"),
        latest("""SELECT MAX(r.created_at) FROM claim_retractions r JOIN claims c ON c.id=r.claim_id
                  WHERE c.project_id=? AND c.protocol_id=?"""),
        latest("SELECT MAX(created_at) FROM research_gaps WHERE project_id=? AND protocol_id=?"),
        latest("SELECT MAX(created_at) FROM review_notes WHERE project_id=? AND protocol_id=?"),
        latest("SELECT MAX(created_at) FROM ai_graph_edges WHERE project_id=? AND protocol_id=?"),
        latest("""SELECT MAX(r.created_at) FROM ai_graph_reviews r JOIN ai_graph_edges e ON e.id=r.edge_id
                  WHERE e.project_id=? AND e.protocol_id=?"""),
        latest("""SELECT MAX(r.created_at) FROM ai_rag_runs r JOIN snapshots s ON s.id=r.snapshot_id
                  WHERE s.project_id=? AND s.protocol_id=?"""),
    )
    return {"discovery": discovery, "v1": max(discovery, v1), "v2": max(v1, v2, documents),
            "snowball": snow, "evidence": max(v1, v2, documents, evidence, rubric),
            "crosscheck": max(v1, v2, documents, evidence, crosscheck),
            "quality": max(v1, v2, documents, evidence, rubric),
            "synthesis": max(discovery, v1, v2, documents, evidence, synthesis)}


def review_freshness(db: Store, project_id: str, revision: str, reviews: dict | None = None) -> dict[str, bool]:
    """Mark approved checkpoints that predate changed inputs, using stored timestamps."""
    reviews = reviews if reviews is not None else latest_reviews(db, project_id, revision)
    if not any(review.get("status") == "approved" for review in reviews.values()):
        return {}
    inputs = _stage_input_timestamps(db, project_id, revision)
    # Windows clocks can assign identical timestamps to successive writes.
    # Treat equality conservatively as stale instead of overlooking new input.
    return {stage: bool(review.get("status") == "approved" and inputs.get(stage, "") and
                        inputs[stage] >= review.get("created_at", ""))
            for stage, review in reviews.items()}


def project_overview(db: Store, project_id: str, revision: str) -> dict:
    """Summarize the selected protocol without reading every paper into the UI."""
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    row = db.connection.execute("""
        WITH official AS (
            SELECT DISTINCT s.paper_id FROM source_records s JOIN source_runs r ON r.id=s.run_id
            WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official'
        ), last_v1 AS (
            SELECT d.* FROM screening_decisions d
            WHERE d.protocol_id=? AND d.stage='V1' AND d.rowid=(
                SELECT MAX(x.rowid) FROM screening_decisions x
                WHERE x.protocol_id=d.protocol_id AND x.paper_id=d.paper_id AND x.stage='V1')
        ), last_v2 AS (
            SELECT d.* FROM screening_decisions d
            WHERE d.protocol_id=? AND d.stage='V2' AND d.rowid=(
                SELECT MAX(x.rowid) FROM screening_decisions x
                WHERE x.protocol_id=d.protocol_id AND x.paper_id=d.paper_id AND x.stage='V2')
        ), last_document AS (
            SELECT d.* FROM documents d WHERE d.paper_id IN (SELECT paper_id FROM official) AND d.rowid=(
                SELECT MAX(x.rowid) FROM documents x WHERE x.paper_id=d.paper_id)
        ), rows AS (
            SELECT o.paper_id, v1.label AS v1_label, v2.label AS v2_label,
                   CASE WHEN v1.label IN ('INCLUDE','Unsure') AND v2.basis_v1_id=v1.id AND (
                       (v2.label IN ('INCLUDE','EXCLUDE') AND v2.document_id=doc.id AND doc.status='parsed') OR
                       (v2.label='UNAVAILABLE' AND (doc.created_at IS NULL OR doc.created_at<=v2.created_at))
                   ) THEN 1 ELSE 0 END AS v2_current
            FROM official o LEFT JOIN last_v1 v1 ON v1.paper_id=o.paper_id
            LEFT JOIN last_v2 v2 ON v2.paper_id=o.paper_id LEFT JOIN last_document doc ON doc.paper_id=o.paper_id
        )
        SELECT COUNT(*),
               COALESCE(SUM(v1_label IS NOT NULL),0),
               COALESCE(SUM(v1_label IN ('INCLUDE','Unsure')),0),
               COALESCE(SUM(v1_label='EXCLUDE'),0),
               COALESCE(SUM(v2_current),0),
               COALESCE(SUM(v2_current AND v2_label='INCLUDE'),0),
               COALESCE(SUM(v2_current AND v2_label='UNAVAILABLE'),0)
        FROM rows
    """, (project_id, revision, revision, revision)).fetchone()
    total, v1_done, eligible, excluded, v2_done, included, unavailable = row
    sources = db.connection.execute("""
        SELECT COUNT(*),COALESCE(SUM(status<>'complete'),0) FROM source_runs
        WHERE project_id=? AND protocol_id=? AND scope='official'
    """, (project_id, revision)).fetchone()
    search_pending = db.connection.execute("""
        SELECT COUNT(*) FROM search_batches WHERE project_id=? AND protocol_id=?
          AND scope='official' AND status<>'complete'
    """, (project_id, revision)).fetchone()[0]
    evidence_papers = db.connection.execute("""
        SELECT COUNT(DISTINCT e.paper_id) FROM evidence_values e JOIN papers p ON p.id=e.paper_id
        WHERE p.project_id=? AND e.protocol_id=? AND EXISTS (
            SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
            WHERE s.paper_id=e.paper_id AND r.protocol_id=e.protocol_id AND r.scope='official')
    """, (project_id, revision)).fetchone()[0]
    reviews = latest_reviews(db, project_id, revision)
    return {"papers": total, "sources": sources[0], "sources_pending": sources[1],
            "searches_pending": search_pending, "v1_decided": v1_done,
            "v1_pending": total - v1_done, "v1_retained": eligible, "v1_excluded": excluded,
            "v2_decided": v2_done, "v2_pending": eligible - v2_done,
            "v2_included": included, "v2_unavailable": unavailable,
            "papers_with_saved_evidence": evidence_papers, "reviews": reviews,
            "review_stale": review_freshness(db, project_id, revision, reviews)}


def retry_workflow_job(db: Store, job: dict) -> None:
    from slr_engine.core.jobs import resume_job
    from slr_engine.workflows.search.discovery import resume_search
    from slr_engine.workflows.search.snowball import set_citation_paused

    if job["kind"] in ("openalex_page", "semantic_scholar_page", "pubmed_page", "europepmc_page", "clinicaltrials_page"):
        resume_search(db, job["payload"]["batch_id"])
    elif job["kind"] == "snowball_page":
        set_citation_paused(db, job["payload"]["batch_id"], False)
    else:
        resume_job(db, job["id"])

