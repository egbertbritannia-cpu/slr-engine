"""SQLite schema and migrations for the local store."""

import sqlite3


def _ensure_column(connection: sqlite3.Connection, table: str, name: str, definition: str) -> None:
    columns = {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}
    if name in columns:
        return
    try:
        connection.execute(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")
    except sqlite3.OperationalError:
        # A second process can complete the same migration between inspection and ALTER.
        if name not in {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}:
            raise


def initialize_schema(connection: sqlite3.Connection) -> None:
    connection.execute(
        "CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, title TEXT NOT NULL)"
    )
    current_version = connection.execute("PRAGMA user_version").fetchone()[0]
    if current_version > 21:
        raise RuntimeError("Dữ liệu được tạo bằng phiên bản SLR Engine mới hơn.")
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS protocol_versions (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            content TEXT NOT NULL, status TEXT NOT NULL, content_hash TEXT,
            created_at TEXT NOT NULL, approved_by TEXT, approved_at TEXT,
            parent_id TEXT REFERENCES protocol_versions(id), reason TEXT
        );
        CREATE TABLE IF NOT EXISTS stage_reviews (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            stage TEXT NOT NULL, status TEXT NOT NULL, actor TEXT NOT NULL,
            note TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS source_runs (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id), source TEXT NOT NULL,
            query TEXT NOT NULL, status TEXT NOT NULL, raw_path TEXT,
            created_at TEXT NOT NULL, error TEXT
        );
        CREATE TABLE IF NOT EXISTS papers (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            title TEXT NOT NULL, abstract TEXT, doi TEXT, year TEXT,
            authors TEXT, metadata TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS source_records (
            id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES source_runs(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), raw TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS source_integrity_reviews (
            id TEXT PRIMARY KEY, source_run_id TEXT NOT NULL REFERENCES source_runs(id),
            sha256 TEXT NOT NULL, reviewer TEXT NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS source_errors (
            id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES source_runs(id),
            raw TEXT NOT NULL, reason TEXT NOT NULL, status TEXT NOT NULL,
            reviewer TEXT, resolution TEXT, created_at TEXT NOT NULL, resolved_at TEXT
        );
        CREATE TABLE IF NOT EXISTS dedup_links (
            id TEXT PRIMARY KEY, source_record_id TEXT NOT NULL REFERENCES source_records(id),
            original_paper_id TEXT REFERENCES papers(id), canonical_paper_id TEXT NOT NULL REFERENCES papers(id),
            reason TEXT NOT NULL, reviewer TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS paper_metadata_updates (
            id TEXT PRIMARY KEY, paper_id TEXT NOT NULL REFERENCES papers(id),
            source_record_id TEXT NOT NULL REFERENCES source_records(id),
            changed_fields TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS papers_project_doi ON papers(project_id, doi);
        CREATE INDEX IF NOT EXISTS papers_project_year ON papers(project_id, year);
        CREATE TABLE IF NOT EXISTS paper_search_index (
            paper_id TEXT PRIMARY KEY REFERENCES papers(id), project_id TEXT NOT NULL REFERENCES projects(id),
            year TEXT NOT NULL, title_norm TEXT NOT NULL, prefix TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS paper_search_lookup ON paper_search_index(project_id,year,prefix);
        CREATE TABLE IF NOT EXISTS dedup_candidates (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            paper_a TEXT NOT NULL REFERENCES papers(id), paper_b TEXT NOT NULL REFERENCES papers(id),
            reason TEXT NOT NULL, status TEXT NOT NULL, resolved_by TEXT, resolution TEXT,
            created_at TEXT NOT NULL, resolved_at TEXT, UNIQUE(paper_a, paper_b)
        );
        CREATE TABLE IF NOT EXISTS paper_aliases (
            duplicate_id TEXT PRIMARY KEY REFERENCES papers(id),
            canonical_id TEXT NOT NULL REFERENCES papers(id),
            candidate_id TEXT NOT NULL REFERENCES dedup_candidates(id), created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS screening_decisions (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), stage TEXT NOT NULL,
            label TEXT NOT NULL, reason TEXT NOT NULL, quote TEXT NOT NULL,
            reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY, paper_id TEXT NOT NULL REFERENCES papers(id),
            sha256 TEXT NOT NULL, path TEXT NOT NULL, status TEXT NOT NULL,
            pages TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS document_origins (
            document_id TEXT PRIMARY KEY REFERENCES documents(id),
            source TEXT NOT NULL, url TEXT, access_basis TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS document_transcriptions (
            document_id TEXT PRIMARY KEY REFERENCES documents(id),
            source_document_id TEXT NOT NULL REFERENCES documents(id),
            page INTEGER NOT NULL, reviewer TEXT NOT NULL, text_sha256 TEXT NOT NULL,
            page_count_verified INTEGER NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence_values (
            id TEXT PRIMARY KEY, paper_id TEXT NOT NULL REFERENCES papers(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            field TEXT NOT NULL, value TEXT NOT NULL, document_id TEXT REFERENCES documents(id),
            page INTEGER, quote TEXT NOT NULL, reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS rubric_assessments (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id), paper_id TEXT NOT NULL REFERENCES papers(id),
            evidence_id TEXT NOT NULL REFERENCES evidence_values(id), answers TEXT NOT NULL,
            reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL,
            key TEXT NOT NULL UNIQUE, status TEXT NOT NULL, result TEXT, error TEXT,
            attempts INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS resource_leases (
            name TEXT PRIMARY KEY, owner TEXT NOT NULL, lease_until TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS review_packets (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            seed INTEGER NOT NULL, items TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS independent_reviews (
            id TEXT PRIMARY KEY, packet_id TEXT NOT NULL REFERENCES review_packets(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), initial_decision_id TEXT NOT NULL,
            label TEXT NOT NULL, reason TEXT NOT NULL, reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS claims (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id), rq TEXT NOT NULL,
            claim TEXT NOT NULL, evidence_ids TEXT NOT NULL, reviewer TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS claim_links (
            claim_id TEXT NOT NULL REFERENCES claims(id), evidence_id TEXT NOT NULL REFERENCES evidence_values(id),
            role TEXT NOT NULL, PRIMARY KEY(claim_id,evidence_id,role)
        );
        CREATE TABLE IF NOT EXISTS synthesis_runs (
            id TEXT PRIMARY KEY, snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
            project_id TEXT NOT NULL REFERENCES projects(id), protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            model TEXT NOT NULL, model_digest TEXT NOT NULL, batches TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS synthesis_results (
            run_id TEXT NOT NULL REFERENCES synthesis_runs(id), batch_index INTEGER NOT NULL,
            raw_output TEXT NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(run_id,batch_index)
        );
        CREATE TABLE IF NOT EXISTS synthesis_suggestions (
            id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES synthesis_runs(id),
            batch_index INTEGER NOT NULL, claim TEXT NOT NULL, supporting TEXT NOT NULL,
            counter TEXT NOT NULL, gap_type TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS research_gaps (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            rq TEXT NOT NULL, statement TEXT NOT NULL, gap_type TEXT NOT NULL,
            supporting TEXT NOT NULL, counter TEXT NOT NULL, solved TEXT NOT NULL,
            feasibility TEXT NOT NULL, reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS review_notes (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id), category TEXT NOT NULL,
            note TEXT NOT NULL, reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS search_batches (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            query TEXT NOT NULL, cursor TEXT, total_reported INTEGER,
            received INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL,
            error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS search_authorizations (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id), query TEXT NOT NULL,
            purpose TEXT NOT NULL, reviewer TEXT NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS source_run_authorizations (
            source_run_id TEXT PRIMARY KEY REFERENCES source_runs(id),
            authorization_id TEXT NOT NULL REFERENCES search_authorizations(id)
        );
        CREATE TABLE IF NOT EXISTS search_pages (
            id TEXT PRIMARY KEY, batch_id TEXT NOT NULL REFERENCES search_batches(id),
            cursor TEXT NOT NULL, next_cursor TEXT, run_id TEXT NOT NULL REFERENCES source_runs(id),
            received INTEGER NOT NULL, UNIQUE(batch_id, cursor)
        );
        CREATE TABLE IF NOT EXISTS screening_runs (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id), mode TEXT NOT NULL,
            model TEXT NOT NULL, model_digest TEXT NOT NULL, prompt_hash TEXT NOT NULL,
            paper_ids TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL,
            approved_by TEXT, approved_at TEXT
        );
        CREATE TABLE IF NOT EXISTS screening_inputs (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            paper_ids TEXT NOT NULL, run_ids TEXT NOT NULL, content_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v2_runs (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), document_id TEXT NOT NULL REFERENCES documents(id),
            basis_v1_id TEXT NOT NULL REFERENCES screening_decisions(id),
            model TEXT NOT NULL, model_digest TEXT NOT NULL, tasks TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v2_page_results (
            run_id TEXT NOT NULL REFERENCES v2_runs(id), task_key TEXT NOT NULL,
            page INTEGER NOT NULL, assessment TEXT NOT NULL, raw_output TEXT NOT NULL,
            created_at TEXT NOT NULL, PRIMARY KEY(run_id,task_key)
        );
        CREATE TABLE IF NOT EXISTS screening_proposals (
            id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES screening_runs(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), label TEXT NOT NULL,
            reason TEXT NOT NULL, quote TEXT NOT NULL, details TEXT NOT NULL,
            needs_review INTEGER NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(run_id, paper_id)
        );
        CREATE TABLE IF NOT EXISTS pilot_reference (
            run_id TEXT NOT NULL REFERENCES screening_runs(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), label TEXT NOT NULL,
            reviewer TEXT NOT NULL, PRIMARY KEY(run_id, paper_id)
        );
        CREATE TABLE IF NOT EXISTS snapshots (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            content TEXT NOT NULL, sha256 TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS export_runs (
            id TEXT PRIMARY KEY, snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
            kind TEXT NOT NULL, sha256 TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS snowball_seeds (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), reviewer TEXT NOT NULL,
            pico_matches TEXT NOT NULL, citations INTEGER, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS snowball_seed_reviews (
            id TEXT PRIMARY KEY, seed_id TEXT NOT NULL REFERENCES snowball_seeds(id),
            previous_pico TEXT NOT NULL, current_pico TEXT NOT NULL, basis_v2_id TEXT NOT NULL REFERENCES screening_decisions(id),
            reviewer TEXT NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS snowball_runs (
            id TEXT PRIMARY KEY, seed_id TEXT NOT NULL REFERENCES snowball_seeds(id),
            direction TEXT NOT NULL, source_run_id TEXT REFERENCES source_runs(id),
            filter TEXT NOT NULL, scanned INTEGER NOT NULL, added INTEGER NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(seed_id, direction)
        );
        CREATE TABLE IF NOT EXISTS citation_batches (
            id TEXT PRIMARY KEY, snowball_run_id TEXT NOT NULL REFERENCES snowball_runs(id),
            work_id TEXT NOT NULL, cursor TEXT NOT NULL, reference_ids TEXT,
            status TEXT NOT NULL, error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS citation_pages (
            id TEXT PRIMARY KEY, batch_id TEXT NOT NULL REFERENCES citation_batches(id),
            cursor TEXT NOT NULL, next_cursor TEXT, source_run_id TEXT NOT NULL REFERENCES source_runs(id),
            scanned INTEGER NOT NULL, received INTEGER NOT NULL, UNIQUE(batch_id,cursor)
        );
        CREATE TABLE IF NOT EXISTS evidence_reviews (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), evidence_id TEXT NOT NULL REFERENCES evidence_values(id),
            reviewer TEXT NOT NULL, value TEXT NOT NULL, note TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS conflict_resolutions (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            kind TEXT NOT NULL, review_id TEXT NOT NULL, decision TEXT NOT NULL,
            reason TEXT NOT NULL, reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence_packets (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            seed INTEGER NOT NULL, items TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence_extraction_runs (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            paper_id TEXT NOT NULL REFERENCES papers(id),
            document_id TEXT NOT NULL REFERENCES documents(id), document_sha256 TEXT NOT NULL,
            model TEXT NOT NULL, model_digest TEXT NOT NULL, prompt_hash TEXT NOT NULL,
            task_keys TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence_proposals (
            id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES evidence_extraction_runs(id),
            task_key TEXT NOT NULL, field TEXT NOT NULL, value TEXT NOT NULL,
            page INTEGER NOT NULL, quote TEXT NOT NULL, status TEXT NOT NULL,
            details TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence_page_results (
            run_id TEXT NOT NULL REFERENCES evidence_extraction_runs(id), task_key TEXT NOT NULL,
            raw_output TEXT NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(run_id,task_key)
        );
        CREATE TABLE IF NOT EXISTS critic_findings (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            evidence_id TEXT NOT NULL REFERENCES evidence_values(id), model TEXT NOT NULL,
            model_digest TEXT NOT NULL, verdict TEXT NOT NULL, reason TEXT NOT NULL,
            raw_output TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS contributions (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            member TEXT NOT NULL, sha256 TEXT NOT NULL, source_run_id TEXT NOT NULL REFERENCES source_runs(id),
            created_at TEXT NOT NULL, UNIQUE(project_id, protocol_id, sha256)
        );
        CREATE TABLE IF NOT EXISTS contribution_items (
            contribution_id TEXT NOT NULL REFERENCES contributions(id),
            external_id TEXT NOT NULL, paper_id TEXT NOT NULL REFERENCES papers(id),
            PRIMARY KEY(contribution_id,external_id)
        );
        CREATE TABLE IF NOT EXISTS contribution_decisions (
            id TEXT PRIMARY KEY, contribution_id TEXT NOT NULL REFERENCES contributions(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), stage TEXT NOT NULL, label TEXT NOT NULL,
            reason TEXT NOT NULL, quote TEXT NOT NULL, reviewer TEXT NOT NULL, status TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS contribution_evidence (
            id TEXT PRIMARY KEY, contribution_id TEXT NOT NULL REFERENCES contributions(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), field TEXT NOT NULL, value TEXT NOT NULL,
            document_sha256 TEXT, page INTEGER, quote TEXT NOT NULL, reviewer TEXT NOT NULL, status TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_evaluation_sets (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            manifest TEXT NOT NULL, sha256 TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_evaluation_drafts (
            project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            manifest TEXT NOT NULL, updated_at TEXT NOT NULL,
            PRIMARY KEY(project_id,protocol_id)
        );
        CREATE TABLE IF NOT EXISTS ai_queue_orders (
            id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES screening_runs(id),
            decision_ids TEXT NOT NULL, paper_ids TEXT NOT NULL,
            algorithm TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_passages (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), document_id TEXT NOT NULL REFERENCES documents(id),
            text_hash TEXT NOT NULL, page INTEGER NOT NULL, start_offset INTEGER NOT NULL,
            end_offset INTEGER NOT NULL, text TEXT NOT NULL,
            UNIQUE(document_id, page, start_offset, end_offset, text_hash)
        );
        CREATE TABLE IF NOT EXISTS ai_embeddings (
            passage_id TEXT NOT NULL REFERENCES ai_passages(id), model TEXT NOT NULL,
            model_digest TEXT NOT NULL, vector TEXT NOT NULL,
            PRIMARY KEY(passage_id, model_digest)
        );
        CREATE TABLE IF NOT EXISTS ai_embedding_versions (
            passage_id TEXT NOT NULL REFERENCES ai_passages(id), model TEXT NOT NULL,
            model_digest TEXT NOT NULL, runtime TEXT NOT NULL, vector TEXT NOT NULL,
            PRIMARY KEY(passage_id, model_digest, runtime)
        );
        CREATE TABLE IF NOT EXISTS ai_document_indexes (
            document_id TEXT PRIMARY KEY REFERENCES documents(id),
            model TEXT NOT NULL, model_digest TEXT, lexical_ready INTEGER NOT NULL,
            semantic_ready INTEGER NOT NULL, error TEXT, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_rerank_runs (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            question TEXT NOT NULL, model TEXT NOT NULL, model_digest TEXT NOT NULL,
            prompt_hash TEXT NOT NULL, original_order TEXT NOT NULL, result_order TEXT NOT NULL,
            scores TEXT NOT NULL, fallback_reason TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_graph_edges (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
            source_passage_id TEXT NOT NULL REFERENCES ai_passages(id),
            target_passage_id TEXT NOT NULL REFERENCES ai_passages(id),
            source_evidence_id TEXT NOT NULL REFERENCES evidence_values(id),
            target_evidence_id TEXT NOT NULL REFERENCES evidence_values(id),
            relation TEXT NOT NULL, explanation TEXT NOT NULL, model TEXT NOT NULL,
            model_digest TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_graph_reviews (
            id TEXT PRIMARY KEY, edge_id TEXT NOT NULL REFERENCES ai_graph_edges(id),
            decision TEXT NOT NULL, reviewer TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_graph_pair_results (
            job_key TEXT PRIMARY KEY, edge_id TEXT REFERENCES ai_graph_edges(id),
            relation TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_rag_runs (
            id TEXT PRIMARY KEY, snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
            question TEXT NOT NULL, model TEXT NOT NULL, model_digest TEXT NOT NULL,
            prompt_hash TEXT NOT NULL, passage_ids TEXT NOT NULL,
            result TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_claim_traces (
            claim_id TEXT PRIMARY KEY REFERENCES claims(id),
            rag_run_id TEXT NOT NULL REFERENCES ai_rag_runs(id),
            citations TEXT NOT NULL, edge_ids TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS claim_retractions (
            id TEXT PRIMARY KEY, claim_id TEXT NOT NULL REFERENCES claims(id),
            reviewer TEXT NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(claim_id)
        );
        CREATE TABLE IF NOT EXISTS ai_claim_assessments (
            id TEXT PRIMARY KEY, rag_run_id TEXT NOT NULL REFERENCES ai_rag_runs(id),
            claim_index INTEGER NOT NULL, supported INTEGER NOT NULL,
            reviewer TEXT NOT NULL, note TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_evaluation_reports (
            id TEXT PRIMARY KEY, snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
            evaluation_set_id TEXT NOT NULL REFERENCES ai_evaluation_sets(id),
            report TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_retrieval_runs (
            id TEXT PRIMARY KEY, snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
            evaluation_set_id TEXT NOT NULL REFERENCES ai_evaluation_sets(id),
            question TEXT NOT NULL, model TEXT NOT NULL, model_digest TEXT NOT NULL,
            runtime TEXT NOT NULL, result TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_retrieval_batches (
            id TEXT PRIMARY KEY, snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
            evaluation_set_id TEXT NOT NULL REFERENCES ai_evaluation_sets(id),
            model TEXT NOT NULL, model_digest TEXT NOT NULL, runtime TEXT NOT NULL,
            k INTEGER NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_protocol_suggestions (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            topic TEXT NOT NULL, model TEXT NOT NULL, model_digest TEXT NOT NULL,
            runtime TEXT NOT NULL, prompt_hash TEXT NOT NULL, output TEXT,
            status TEXT NOT NULL, error TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_pdf_attempts (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            paper_id TEXT NOT NULL REFERENCES papers(id), source TEXT NOT NULL,
            url TEXT NOT NULL, status TEXT NOT NULL, error TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_invalid_outputs (
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id), kind TEXT NOT NULL,
            run_id TEXT NOT NULL, task_key TEXT NOT NULL, raw_output TEXT NOT NULL,
            error TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_passage_distillations (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL REFERENCES projects(id),
            question TEXT NOT NULL,
            passage_id TEXT NOT NULL REFERENCES ai_passages(id),
            model_digest TEXT NOT NULL,
            prompt_hash TEXT NOT NULL,
            score INTEGER NOT NULL,
            fact TEXT NOT NULL,
            quote TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(project_id, question, passage_id, model_digest, prompt_hash)
        );
        CREATE TABLE IF NOT EXISTS studies (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL REFERENCES projects(id),
            protocol_id TEXT NOT NULL REFERENCES protocol_versions(id),
            label TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS study_papers (
            study_id TEXT NOT NULL REFERENCES studies(id),
            paper_id TEXT NOT NULL REFERENCES papers(id),
            role TEXT NOT NULL DEFAULT 'primary',
            created_at TEXT NOT NULL,
            PRIMARY KEY(study_id, paper_id)
        );
        CREATE TABLE IF NOT EXISTS source_usage_policies (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL REFERENCES projects(id),
            issn TEXT NOT NULL,
            publisher TEXT,
            ai_allowed INTEGER NOT NULL DEFAULT 1,
            note TEXT NOT NULL DEFAULT '',
            reviewer TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(project_id, issn)
        );
    """)
    for table, name, definition in (
        ("jobs", "lease_until", "TEXT"),
        ("jobs", "available_at", "TEXT"),
        ("jobs", "worker_pid", "INTEGER"),
        ("source_runs", "scope", "TEXT NOT NULL DEFAULT 'official'"),
        ("source_runs", "raw_sha256", "TEXT"),
        ("search_batches", "scope", "TEXT NOT NULL DEFAULT 'official'"),
        ("search_batches", "source", "TEXT NOT NULL DEFAULT 'OpenAlex'"),
        ("search_batches", "executed_query", "TEXT"),
        ("search_batches", "authorization_id", "TEXT REFERENCES search_authorizations(id)"),
        ("screening_runs", "input_id", "TEXT REFERENCES screening_inputs(id)"),
        ("screening_runs", "pilot_run_id", "TEXT REFERENCES screening_runs(id)"),
        ("screening_runs", "sampling_seed", "INTEGER"),
        ("screening_inputs", "paper_metadata", "TEXT NOT NULL DEFAULT '{}'"),
        ("screening_inputs", "is_exploratory", "INTEGER NOT NULL DEFAULT 0"),
        ("screening_decisions", "basis_v1_id", "TEXT REFERENCES screening_decisions(id)"),
        ("screening_decisions", "document_id", "TEXT REFERENCES documents(id)"),
        ("screening_decisions", "document_page", "INTEGER"),
        ("screening_decisions", "near_rq", "TEXT"),
        ("screening_decisions", "proposal_id", "TEXT REFERENCES screening_proposals(id)"),
        ("claims", "suggestion_id", "TEXT REFERENCES synthesis_suggestions(id)"),
        ("contribution_decisions", "near_rq", "TEXT"),
        ("contribution_decisions", "document_page", "INTEGER"),
        ("contribution_evidence", "numeric_result_verified", "INTEGER NOT NULL DEFAULT 0"),
        ("contribution_evidence", "specific_metric_verified", "INTEGER NOT NULL DEFAULT 0"),
        ("evidence_values", "numeric_result_verified", "INTEGER NOT NULL DEFAULT 0"),
        ("evidence_values", "specific_metric_verified", "INTEGER NOT NULL DEFAULT 0"),
        ("evidence_values", "proposal_id", "TEXT REFERENCES evidence_proposals(id)"),
        ("screening_runs", "ollama_version", "TEXT"),
        ("screening_runs", "inference_options", "TEXT"),
        ("v2_runs", "ollama_version", "TEXT"),
        ("v2_runs", "prompt_hash", "TEXT"),
        ("evidence_extraction_runs", "ollama_version", "TEXT"),
        ("evidence_extraction_runs", "basis_v2_id", "TEXT REFERENCES screening_decisions(id)"),
        ("snowball_seeds", "basis_v2_id", "TEXT REFERENCES screening_decisions(id)"),
        ("synthesis_runs", "ollama_version", "TEXT"),
        ("synthesis_runs", "prompt_hash", "TEXT"),
        ("critic_findings", "ollama_version", "TEXT"),
        ("critic_findings", "prompt_hash", "TEXT"),
        ("ai_rag_runs", "runtime", "TEXT"),
        ("ai_graph_edges", "parent_edge_id", "TEXT REFERENCES ai_graph_edges(id)"),
        ("ai_graph_edges", "prompt_hash", "TEXT"),
        ("ai_graph_edges", "runtime", "TEXT"),
        ("ai_claim_traces", "claim_index", "INTEGER"),
        ("ai_retrieval_runs", "batch_id", "TEXT"),
        ("ai_document_indexes", "runtime", "TEXT"),
        ("papers", "retraction_status", "TEXT NOT NULL DEFAULT 'unknown'"),
        ("papers", "retraction_source", "TEXT"),
        ("dedup_candidates", "confidence_score", "REAL"),
        ("dedup_candidates", "confidence_tier", "TEXT"),
        ("evidence_values", "bbox_json", "TEXT"),
        ("evidence_proposals", "bbox_json", "TEXT"),
        ("rubric_assessments", "framework", "TEXT NOT NULL DEFAULT 'SWT302_4ITEM'"),
        ("rubric_assessments", "domain_judgments", "TEXT"),
        ("evidence_values", "study_id", "TEXT REFERENCES studies(id)"),
        ("evidence_values", "parent_row_id", "TEXT REFERENCES evidence_values(id)"),
        ("evidence_values", "arm_label", "TEXT"),
        ("evidence_values", "timepoint_label", "TEXT"),
        ("evidence_values", "repeat_index", "INTEGER"),
    ):
        _ensure_column(connection, table, name, definition)
    connection.executescript("""
        CREATE INDEX IF NOT EXISTS source_runs_scope_lookup
            ON source_runs(project_id,protocol_id,scope);
        CREATE INDEX IF NOT EXISTS source_records_run_paper
            ON source_records(run_id,paper_id);
        CREATE INDEX IF NOT EXISTS source_records_paper_run
            ON source_records(paper_id,run_id);
        CREATE INDEX IF NOT EXISTS screening_decisions_lookup
            ON screening_decisions(protocol_id,paper_id,stage);
        CREATE INDEX IF NOT EXISTS documents_paper_lookup ON documents(paper_id);
        CREATE INDEX IF NOT EXISTS evidence_values_lookup
            ON evidence_values(protocol_id,paper_id,field);
        CREATE INDEX IF NOT EXISTS jobs_pending_lookup ON jobs(status,available_at);
        CREATE INDEX IF NOT EXISTS stage_reviews_lookup
            ON stage_reviews(project_id,protocol_id,stage);
        CREATE INDEX IF NOT EXISTS ai_distillations_lookup
            ON ai_passage_distillations(project_id, question, model_digest, prompt_hash);
        CREATE INDEX IF NOT EXISTS studies_project_protocol
            ON studies(project_id, protocol_id);
        CREATE INDEX IF NOT EXISTS evidence_study_lookup
            ON evidence_values(study_id, protocol_id, field);
    """)
    if current_version < 6:
        connection.execute("""
            UPDATE paper_search_index SET year=substr(year,1,4)
            WHERE length(year)>4 AND substr(year,1,4) GLOB '[12][0-9][0-9][0-9]'
              AND substr(year,5,1) NOT GLOB '[0-9]'
        """)
    connection.execute("PRAGMA user_version = 21")
    connection.commit()
