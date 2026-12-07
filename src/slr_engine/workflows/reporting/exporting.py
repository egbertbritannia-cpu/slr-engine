"""Export deterministic snapshot packages for researcher review."""

import csv
import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.workflows.reporting.prisma_svg import records_to_bibtex, records_to_ris, render_prisma_svg
from slr_engine.workflows.reporting.quality import compute_prisma, current_evidence, effective_decisions, evidence_map, gap_report, latest_by, readiness
from slr_engine.workflows.reporting.snapshot import get_snapshot
from slr_engine.workflows.review.review_notes import CATEGORIES
from slr_engine.workflows.synthesis.meta_analysis import (
    extract_verified_meta_inputs,
    render_forest_svg,
    render_funnel_svg,
    run_meta_analysis,
)
from slr_engine.workflows.synthesis.rubric import render_stoplight_svg, rob_stoplight_summary_from_content


def _csv(columns: list[str], rows: list[dict]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8-sig")


def _json(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")


def _cell(value) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def _table(headers: list[str], rows: list[list]) -> str:
    return "\n".join(["| " + " | ".join(headers) + " |",
                      "| " + " | ".join("---" for _ in headers) + " |"]
                     + ["| " + " | ".join(_cell(cell) for cell in row) + " |" for row in rows])


def export_snapshot(db, snapshot_id: str, kind: str) -> bytes:
    if kind not in ("draft", "official"):
        raise ValueError("Loại hồ sơ không hợp lệ.")
    snapshot = get_snapshot(db, snapshot_id)
    content = snapshot["content"]
    state = readiness(content)
    if kind == "official" and not state["ready"]:
        raise ValueError("Chưa đủ điều kiện xuất chính thức: " + "; ".join(state["problems"]))
    sources = {row["id"]: row for row in content["source_runs"]}
    seeds = {row["id"]: row for row in content["seeds"]}
    papers = {row["id"]: row for row in content["papers"]}
    snow = {row["source_run_id"]: row for row in content["snowball_runs"]}
    snow_runs = {row["id"]: row for row in content["snowball_runs"]}
    citation_batches = {row["id"]: row for row in content.get("citation_batches", [])}
    for page in content.get("citation_pages", []):
        batch = citation_batches.get(page["batch_id"])
        if batch and batch["snowball_run_id"] in snow_runs:
            snow[page["source_run_id"]] = snow_runs[batch["snowball_run_id"]]
    decisions = effective_decisions(content)
    evidence = current_evidence(content)
    source_records = []
    for record in content["source_records"]:
        source = sources.get(record["run_id"])
        paper = papers.get(record["paper_id"])
        if not source or not paper:
            continue
        try:
            metadata = json.loads(record["raw"])
        except (ValueError, TypeError):
            metadata = {}
        branch = snow.get(record["run_id"])
        seed = seeds.get(branch["seed_id"]) if branch else None
        seed_paper = papers.get(seed["paper_id"]) if seed else None
        provenance = metadata.get("source_provenance") if source["source"].startswith("contribution:") else None
        source_kind = f"snowball-{branch['direction']}" if branch else "search"
        source_name, source_query, retrieved_date, seed_doi = source["source"], source["query"], source["created_at"], seed_paper["doi"] if seed_paper else ""
        if isinstance(provenance, list) and provenance:
            selected = next((item for item in provenance if isinstance(item, dict) and item.get("source") == "search"), None)
            selected = selected or next((item for item in provenance if isinstance(item, dict)), {})
            source_kind = selected.get("source", "search")
            source_name = selected.get("database") or source_name
            source_query = selected.get("query") or source_query
            retrieved_date = selected.get("retrieved_date") or retrieved_date
            seed_doi = selected.get("seed") or seed_doi
        source_records.append({
            "record_id": record["id"], "paper_id": paper["id"], "database": source_name,
            "source": source_kind, "source_run_id": record["run_id"],
            "title": paper["title"], "year": paper["year"], "doi": paper["doi"],
            "abstract": paper["abstract"], "authors": paper["authors"],
            "venue": (metadata.get("venue") or metadata.get("journal") or metadata.get("booktitle")
                      or metadata.get("Publication Title") or ""),
            "url": (metadata.get("url") or metadata.get("openalex_id")
                    or (f"https://doi.org/{paper['doi']}" if paper["doi"] else "")),
            "query": source_query, "retrieved_date": retrieved_date,
            "seed": seed_doi,
            "record_status": "usable", "record_reason": "",
        })
    for error in content.get("source_errors", []):
        source = sources.get(error["run_id"])
        if not source:
            continue
        branch = snow.get(error["run_id"])
        seed = seeds.get(branch["seed_id"]) if branch else None
        seed_paper = papers.get(seed["paper_id"]) if seed else None
        try:
            metadata = json.loads(error["raw"])
        except (ValueError, TypeError):
            metadata = {}
        source_records.append({
            "record_id": error["id"], "paper_id": "", "database": source["source"],
            "source": f"snowball-{branch['direction']}" if branch else "search",
            "source_run_id": error["run_id"],
            "title": metadata.get("title", ""), "year": metadata.get("year", ""),
            "doi": metadata.get("doi", ""), "abstract": metadata.get("abstract", ""),
            "authors": metadata.get("authors", ""), "venue": "", "url": "",
            "query": source["query"], "retrieved_date": source["created_at"],
            "seed": seed_paper["doi"] if seed_paper else "",
            "record_status": error["status"], "record_reason": error["resolution"] or error["reason"],
        })
    canonical = {}
    for record in source_records:
        if record["paper_id"]:
            existing = canonical.get(record["paper_id"])
            if not existing or (existing["source"] != "search" and record["source"] == "search"):
                canonical[record["paper_id"]] = record
    latest_documents = latest_by(content["documents"], "paper_id")
    v1_rows, v2_rows = [], []
    for paper_id, record in canonical.items():
        v1 = decisions.get((paper_id, "V1"))
        v2 = decisions.get((paper_id, "V2"))
        if v1:
            v1_rows.append({**record, "v1_decision": v1["label"], "v1_reason": v1["reason"]})
            if v1["label"] in ("INCLUDE", "Unsure") and v2 and v2["label"] in ("INCLUDE", "EXCLUDE"):
                v2_rows.append({**record, "v1_decision": v1["label"], "v1_reason": v1["reason"],
                                "v2_decision": v2["label"] if v2 else "", "v2_reason": v2["reason"] if v2 else "",
                                "near_rq": (" ".join(json.loads(v2["near_rq"]))
                                            if v2 and v2["label"] == "INCLUDE" and v2.get("near_rq") is not None
                                            else (evidence.get((paper_id, "Gần RQ"), {}).get("value", "")
                                                  if v2 and v2["label"] == "INCLUDE" else ""))})
    columns = ["record_id", "paper_id", "database", "source", "title", "year", "doi", "abstract",
               "authors", "venue", "url", "query", "retrieved_date", "seed", "record_status", "record_reason", "source_run_id"]
    evidence_rows = []
    configured_fields = content["protocol"]["content"].get("evidence_fields") or []
    fields = ([item["name"] for item in configured_fields] if configured_fields and content["protocol"]["content"].get("profile") != "SWT302 W7"
              else ["Paper", "Tool/LLM", "Dataset", "Metric", "Đối chứng", "Kết quả", "Code", "Hạn chế", "Gần RQ", "Tin cậy"])
    for paper_id in sorted({row["paper_id"] for row in v2_rows if row["v2_decision"] == "INCLUDE"}):
        row = {"paper_id": paper_id}
        for field in fields:
            entry = evidence.get((paper_id, field))
            row[field] = entry["value"] if entry else ""
            row[field + "_source"] = json.dumps(
                {"document_id": entry["document_id"], "page": entry["page"], "quote": entry["quote"]},
                ensure_ascii=False,
            ) if entry else ""
        evidence_rows.append(row)
    protocol = content["protocol"]["content"]
    label = "BẢN NHÁP" if kind == "draft" else "HỒ SƠ ĐÃ DUYỆT"
    review_text = "\n".join([
        "# Protocol", "", f"Trạng thái xuất: {label}", "", f"RQ: {protocol.get('rq', '')}",
        "", "## PICO", _table(["Yếu tố", "Nội dung"],
            [[key, value] for key, value in (protocol.get("pico") or {}).items()]),
        "", "## Tiêu chí chọn", *[f"- {_cell(value)}" for value in protocol.get("inclusion", [])],
        "", "## Tiêu chí loại", *[f"- {_cell(value)}" for value in protocol.get("exclusion", [])],
        "", "## Truy vấn theo nguồn", _table(["Nguồn", "Truy vấn"], list((protocol.get("source_queries") or {}).items())),
        "", f"Phiên bản hash: {content['protocol']['hash']}", "",
    ])
    snow_rows = []
    for run in content["snowball_runs"]:
        seed = seeds.get(run["seed_id"], {})
        seed_paper = papers.get(seed.get("paper_id"), {})
        run_ids = {source_id for source_id, item in snow.items() if item["id"] == run["id"]}
        matched = {paper_id for paper_id, record in canonical.items()
                   if record["source_run_id"] in run_ids and record["source"].startswith("snowball-")}
        included = sum(decisions.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")
                       and decisions.get((paper_id, "V2"), {}).get("label") == "INCLUDE" for paper_id in matched)
        snow_rows.append([seed_paper.get("doi", ""), seed.get("reviewer", ""), run["direction"],
                          run["scanned"], run["added"], included, run["filter"], run["status"]])
    log_text = "\n".join([
        "# Nhật ký tìm kiếm", "", f"Trạng thái xuất: {label}", "",
        f"Bộ lọc OpenAlex: năm xuất bản từ {protocol.get('min_year') or 'không giới hạn'}.",
        f"Ngày dừng tìm theo protocol: {protocol.get('end_date') or 'không ghi'}.", "",
        _table(["Nguồn", "Truy vấn thực thi", "Ngày", "Trạng thái", "Bản ghi"],
               [[run["source"], run["query"], run["created_at"], run["status"],
                 sum(record["run_id"] == run["id"] for record in content["source_records"])
                 + sum(error["run_id"] == run["id"] for error in content.get("source_errors", []))]
                for run in content["source_runs"]]),
        "", "## Lượt API", _table(["Query", "Số nguồn báo", "Đã nhận", "Trạng thái", "Lỗi"],
            [[row["query"], row["total_reported"], row["received"], row["status"], row["error"]]
             for row in content["search_batches"]]), "", "## Snowballing", "",
        _table(["DOI seed", "Người chọn", "Hướng", "Đã lướt", "Đã thêm", "Nhận cuối", "Bộ lọc", "Trạng thái"], snow_rows), "",
    ])
    prisma_rows = []
    for branch_name, branch in (("Phễu chính", state["prisma"]["main"]), ("Snowballing", state["prisma"]["snowball"])):
        for key, value in branch.items():
            prisma_rows.append([branch_name, key, value])
    prisma_text = "\n".join(["# PRISMA", "", f"Trạng thái xuất: {label}", "",
                             _table(["Nhánh", "Chỉ tiêu", "Số"], prisma_rows),
                             "", f"Tổng paper nhận cuối: {state['prisma']['included_total']}", "",
                             "## Nội dung còn cần xử lý",
                             *[f"- {_cell(problem)}" for problem in state["problems"]], ""])
    evidence_text = "\n".join(["# Bảng bằng chứng", "",
        _table(["Paper ID"] + fields, [[row["paper_id"]] + [row[field] for field in fields]
                                      for row in evidence_rows]),
        "", "Vị trí nguồn của từng ô nằm trong evidence.csv.", ""])
    cross_rows = [[row["paper_id"], row["label"], row["reviewer"], row["reason"]]
                  for row in content["independent_reviews"]]
    cross_text = "\n".join(["# Kiểm chéo", "", "## V1 độc lập", "",
                             _table(["Paper ID", "Nhãn", "Người kiểm", "Lý do"], cross_rows),
                             "", "## Phân xử", "",
                             _table(["Loại", "Mã kiểm", "Kết luận", "Lý do", "Người duyệt"],
                                    [[r["kind"], r["review_id"], r["decision"], r["reason"], r["reviewer"]]
                                     for r in content["resolutions"]]), ""])
    mapping = evidence_map(content)
    closest = max((row["count"] for row in mapping), default=None)
    comparison = ("Chưa đủ dữ liệu" if closest is None else "replication" if closest == 4
                  else "extension" if closest == 3 else "new trong phạm vi đã tìm")
    map_text = "\n".join(["# Bản đồ bằng chứng", "",
                           f"Mức khớp PICO cao nhất: {closest if closest is not None else 'chưa xác định'}/4; phân loại gợi ý: {comparison}.",
                           "Cần người nghiên cứu kiểm tra từng yếu tố và phạm vi tìm kiếm trước khi kết luận.", "",
                           _table(["Paper", "PICO khớp", "Ứng viên phản chứng", "Bằng chứng"],
                                  [[r["title"], ", ".join(r["factors"]), "Có" if r["counter_candidate"] else "",
                                    r["evidence_id"]] for r in mapping]), ""])
    claims = content["claims"]
    links = content.get("claim_links", [])
    latest_notes = latest_by(content.get("review_notes", []), "category")
    notes = [[CATEGORIES.get(category, category), row["note"], row["reviewer"]]
             for (category,), row in sorted(latest_notes.items())]
    unavailable = sum(state["prisma"][branch]["v2_unavailable"] for branch in ("main", "snowball"))
    agreement = state["crosscheck"]["v1"]["agreement"]
    agreement_text = f"{agreement:.1%}" if agreement is not None else "chưa có dữ liệu"
    limitations_text = "\n".join([
        "## Phạm vi và hạn chế của review", "",
        _table(["Loại", "Mô tả đã duyệt", "Người duyệt"], notes), "",
        f"Số bài không truy xuất được toàn văn: {unavailable}.",
        f"Tỷ lệ đồng thuận kiểm chéo V1: {agreement_text}.", "",
    ])
    claim_text = "\n".join(["# Tổng hợp và kiểm định RQ", "", f"Trạng thái xuất: {label}", "",
                            _table(["RQ", "Nhận định", "Bằng chứng", "Trái chiều", "Người duyệt"],
                                   [[claim["rq"], claim["claim"],
                                     ", ".join(link["evidence_id"] for link in links if link["claim_id"] == claim["id"] and link["role"] == "support"),
                                     ", ".join(link["evidence_id"] for link in links if link["claim_id"] == claim["id"] and link["role"] == "counter"),
                                     claim["reviewer"]] for claim in claims]), "",
                            "## Khoảng trống", "",
                            _table(["Loại", "Nhận định", "Nhóm tác giả", "Paper có hạn chế", "Cao/Vừa", "Nền yếu", "Trạng thái", "Khả thi"],
                                   [[row["gap_type"], row["statement"], row["distinct_author_groups"],
                                     row["papers_with_limitations"], row["supporting_high_or_medium"],
                                     "Có" if row["low_confidence_foundation"] else "", row["strength"], row["feasibility"]]
                                    for row in gap_report(content)]), "", limitations_text])
    team = state["prisma"]["team"]
    team_text = "\n".join(["# PRISMA nhóm", "",
                            _table(["Thành viên đóng góp", "Paper nhận"], list(team["by_member"].items())),
                            "", "## Paper nhận theo nguồn trước gộp nhóm",
                            _table(["Nguồn", "Paper nhận"], list(team["by_source_before_team_dedup"].items())),
                            "", f"Included từ snowballing (n5): {team['snowball_before_team_dedup']}",
                            "", f"Tổng trước khử trùng nhóm: {team['sum_before_team_dedup']}",
                            f"Paper duy nhất từ các thành viên đã nhập: {team['unique_across_imported_members']}",
                            f"Trùng giữa các thành viên đã nhập: {team['duplicates_between_imported_members']}", "",
                            "Phễu tổng hợp và các điều kiện còn mở được lưu trong prisma.json và quality.json.",
                            "", limitations_text])
    final_included_rows = (
        v2_rows if protocol.get("profile") == "SWT302 W7"
        else [row for row in v2_rows if row["v2_decision"] == "INCLUDE"]
    )
    members = {
        "protocol.json": _json(content["protocol"]),
        "search-log.json": _json({"searches": content["search_batches"], "runs": content["source_runs"],
                                   "authorizations": content.get("search_authorizations", []),
                                   "import_authorizations": content.get("source_run_authorizations", []),
                                   "source_integrity_reviews": content.get("source_integrity_reviews", []),
                                   "source_errors": content.get("source_errors", [])}),
        "dedup.json": _json({"links": content.get("dedup_links", []), "candidates": content.get("dedup_candidates", []),
                             "aliases": content.get("paper_aliases", []), "metadata_updates": content.get("metadata_updates", [])}),
        "01_all_records.csv": _csv(columns, list(canonical.values())),
        "audit/source-records.csv": _csv(columns, source_records),
        "audit/source-records.json": _json({"records": content["source_records"],
                                           "errors": content.get("source_errors", [])}),
        "02_after_screening_v1.csv": _csv(columns + ["v1_decision", "v1_reason"], v1_rows),
        "03_final_included.csv": _csv(columns + ["v1_decision", "v1_reason", "v2_decision", "v2_reason", "near_rq"],
                                      final_included_rows),
        "03_final_included.ris": records_to_ris(final_included_rows),
        "03_final_included.bib": records_to_bibtex(final_included_rows),
        "audit/03_fulltext_screened.csv": _csv(columns + ["v1_decision", "v1_reason", "v2_decision", "v2_reason", "near_rq"], v2_rows),
        "audit/screening-decisions.json": _json({"history": content["decisions"],
                                                  "current": list(decisions.values())}),
        "prisma.json": _json(state["prisma"]),
        "evidence.csv": _csv(["paper_id"] + [column for f in fields for column in (f, f + "_source")], evidence_rows),
        "document-sources.json": _json({
            "documents": [{key: document.get(key) for key in ("id", "paper_id", "sha256", "status", "integrity", "created_at")}
                          for document in content["documents"]],
            "origins": [origin for origin in content.get("document_origins", [])
                        if origin["document_id"] in {document["id"] for document in content["documents"]}],
            "manual_transcriptions": [item for item in content.get("document_transcriptions", [])
                                      if item["document_id"] in {document["id"] for document in content["documents"]}],
        }),
        "evidence-rubrics.json": _json(content.get("rubrics", [])),
        "crosscheck.json": _json({"summary": state["crosscheck"], "packets": content["packets"],
                                  "evidence_packets": content.get("evidence_packets", []), "v1": content["independent_reviews"],
                                  "evidence": content["evidence_reviews"], "resolutions": content["resolutions"]}),
        "contributions.json": _json({"members": content.get("contributions", []),
                                     "decisions": content.get("contribution_decisions", []),
                                     "evidence": content.get("contribution_evidence", [])}),
        "audit/agent_runs.json": _json({key: content.get(key, []) for key in (
            "screening_inputs", "screening_runs", "screening_proposals", "pilot_reference",
            "v2_runs", "v2_page_results", "extraction_runs", "extraction_proposals",
            "extraction_results", "critic_findings", "synthesis_runs", "synthesis_results",
            "synthesis_suggestions")}),
        "quality.json": _json(state),
        "rq-synthesis.json": _json({"claims": content["claims"], "links": content.get("claim_links", [])}),
        "review-limitations.json": _json({"current": list(latest_notes.values()),
                                          "history": content.get("review_notes", []),
                                          "fulltext_unavailable": unavailable,
                                          "v1_agreement": agreement}),
        "rq-evidence-map.json": _json(evidence_map(content)),
        "research-gaps.json": _json(gap_report(content)),
        "snowball.json": _json({"seeds": content["seeds"], "seed_reviews": content.get("seed_reviews", []), "runs": content["snowball_runs"]}),
        "review-protocol.md": review_text.encode("utf-8"),
        "ie_criteria.md": review_text.encode("utf-8"),
        "search-log.md": log_text.encode("utf-8"),
        "prisma-flow.md": prisma_text.encode("utf-8"),
        "prisma-flow.svg": render_prisma_svg(state["prisma"]).encode("utf-8"),
        "prisma-team.md": team_text.encode("utf-8"),
        "evidence-table.md": evidence_text.encode("utf-8"),
        "crosscheck.md": cross_text.encode("utf-8"),
        "rq-evidence-map.md": map_text.encode("utf-8"),
        "rq-validation.md": claim_text.encode("utf-8"),
    }
    if content.get("rubrics"):
        rob_rows = rob_stoplight_summary_from_content(content)
        active_framework = rob_rows[-1]["framework"] if rob_rows else "SWT302_4ITEM"
        members["rob-stoplight.svg"] = render_stoplight_svg(rob_rows, active_framework).encode("utf-8")
    meta_studies = extract_verified_meta_inputs(content)
    if len(meta_studies) >= 2:
        meta_cfg = protocol.get("meta_analysis") or {}
        measures = {item.get("measure") for item in meta_studies if item.get("measure")}
        default_measure = next(iter(measures)) if len(measures) == 1 else "MD"
        meta_measure = str(meta_cfg.get("measure") or default_measure).upper()
        if meta_measure not in ("OR", "RR", "MD", "SMD"):
            meta_measure = default_measure
        meta_model = str(meta_cfg.get("model") or "random").lower()
        if meta_model not in ("fixed", "random"):
            meta_model = "random"
        meta_result = run_meta_analysis(meta_studies, measure=meta_measure, model=meta_model)
        members["meta-analysis.json"] = _json(meta_result)
        members["forest-plot.svg"] = render_forest_svg(meta_result).encode("utf-8")
        members["funnel-plot.svg"] = render_funnel_svg(meta_result).encode("utf-8")
    member_manifest = []

    def member_files(prefix: str, records: list[dict], member_decisions: dict, *, local: bool) -> None:
        selected = {}
        for record in records:
            if not record["paper_id"]:
                continue
            old = selected.get(record["paper_id"])
            if not old or (old["source"] != "search" and record["source"] == "search"):
                selected[record["paper_id"]] = record
        screened, fulltext = [], []
        for paper_id, record in selected.items():
            v1 = member_decisions.get((paper_id, "V1"))
            v2 = member_decisions.get((paper_id, "V2"))
            if not v1:
                continue
            screened.append({**record, "v1_decision": v1["label"], "v1_reason": v1["reason"]})
            if v1["label"] not in ("INCLUDE", "Unsure") or not v2 or v2["label"] not in ("INCLUDE", "EXCLUDE"):
                continue
            if local and latest_documents.get((paper_id,), {}).get("status") != "parsed":
                continue
            fulltext.append({**record, "v1_decision": v1["label"], "v1_reason": v1["reason"],
                             "v2_decision": v2["label"] if v2 else "",
                             "v2_reason": v2["reason"] if v2 else "",
                             "near_rq": " ".join(json.loads(v2.get("near_rq") or "[]")) if v2 else ""})
        members[f"{prefix}/SLR/01_all_records.csv"] = _csv(columns, list(selected.values()))
        members[f"{prefix}/SLR/02_after_screening_v1.csv"] = _csv(columns + ["v1_decision", "v1_reason"], screened)
        members[f"{prefix}/SLR/03_final_included.csv"] = _csv(
            columns + ["v1_decision", "v1_reason", "v2_decision", "v2_reason", "near_rq"],
            fulltext if protocol.get("profile") == "SWT302 W7" else
            [row for row in fulltext if row["v2_decision"] == "INCLUDE"])
        if protocol.get("profile") != "SWT302 W7":
            members[f"{prefix}/SLR/03_fulltext_screened_audit.csv"] = _csv(
                columns + ["v1_decision", "v1_reason", "v2_decision", "v2_reason", "near_rq"], fulltext)
        run_ids = {record["source_run_id"] for record in records}
        member_content = dict(content)
        member_content["source_records"] = [row for row in content["source_records"] if row["run_id"] in run_ids]
        member_content["source_errors"] = [row for row in content.get("source_errors", []) if row["run_id"] in run_ids]
        member_content["decisions"] = list(member_decisions.values())
        member_content["member_reporting"] = not local
        member_prisma = compute_prisma(member_content)
        rows = [[branch_name, key, value] for branch_name in ("main", "snowball")
                for key, value in member_prisma[branch_name].items()]
        members[f"{prefix}/SLR/prisma-flow.md"] = (
            "# PRISMA cá nhân\n\n" + _table(["Nhánh", "Chỉ tiêu", "Số"], rows) + "\n"
        ).encode("utf-8")
        member_runs = [run for run in content["source_runs"] if run["id"] in run_ids]
        members[f"{prefix}/SLR/search-log.md"] = (
            "# Nhật ký tìm kiếm\n\n" + _table(["Nguồn", "Truy vấn", "Ngày", "Trạng thái"],
                [[run["source"], run["query"], run["created_at"], run["status"]] for run in member_runs]) + "\n"
        ).encode("utf-8")
        accepted_ids = {row["paper_id"] for row in fulltext if row["v2_decision"] == "INCLUDE"}
        if local:
            filtered_evidence = [row for row in evidence_rows if row["paper_id"] in accepted_ids]
            evidence_note = "Bảng hiển thị giá trị hiện hành sau gộp và phân xử."
        else:
            contribution_id = prefix.rsplit("/", 1)[-1]
            peer_values = latest_by(
                [row for row in content.get("contribution_evidence", [])
                 if row["contribution_id"] == contribution_id and row["status"] in ("accepted", "resolved_existing")],
                "paper_id", "field",
            )
            filtered_evidence = [
                {"paper_id": paper_id, **{field: peer_values.get((paper_id, field), {}).get("value", "") for field in fields}}
                for paper_id in sorted(accepted_ids)
            ]
            evidence_note = "Giá trị do thành viên nộp; quyết định gộp và phân xử lưu trong contributions.json."
        members[f"{prefix}/SLR/evidence-table.md"] = (
            "# Bằng chứng\n\n" + _table(["Paper ID"] + fields,
                [[row["paper_id"]] + [row[field] for field in fields] for row in filtered_evidence])
            + "\n\n" + evidence_note + "\n"
        ).encode("utf-8")
        checked = [row for row in content["independent_reviews"] if row["paper_id"] in selected]
        members[f"{prefix}/SLR/crosscheck.md"] = (
            "# Kiểm chéo V1\n\n" + _table(["Paper ID", "Nhãn", "Người kiểm", "Lý do"],
                [[row["paper_id"], row["label"], row["reviewer"], row["reason"]] for row in checked]) + "\n"
        ).encode("utf-8")

    imported_run_ids = {row["source_run_id"] for row in content.get("contributions", [])}
    local_records = [record for record in source_records if record["source_run_id"] not in imported_run_ids]
    member_files("members/owner", local_records, decisions, local=True)
    member_manifest.append({"directory": "members/owner", "member": content["protocol"].get("approved_by") or protocol.get("member")})
    for contribution in content.get("contributions", []):
        prefix = f"members/{contribution['id']}"
        records = [record for record in source_records if record["source_run_id"] == contribution["source_run_id"]]
        peer_decisions = latest_by(
            [row for row in content.get("contribution_decisions", [])
             if row["contribution_id"] == contribution["id"] and row["status"] in ("accepted", "resolved_existing")],
            "paper_id", "stage",
        )
        member_files(prefix, records, peer_decisions, local=False)
        member_manifest.append({"directory": prefix, "member": contribution["member"]})
    for name in ("ie_criteria.md", "prisma-team.md", "rq-evidence-map.md", "rq-validation.md"):
        members["team-synthesis/" + name] = members[name]
    members["team-synthesis/evidence-table-merged.md"] = members["evidence-table.md"]
    all_edges = content.get("ai_graph_edges", [])
    all_reviews = content.get("ai_graph_reviews", [])
    latest_graph_reviews = {review["edge_id"]: review for review in all_reviews}
    current_evidence_ids = {row["id"] for row in current_evidence(content).values()}
    approved_edges = [
        edge for edge in all_edges
        if latest_graph_reviews.get(edge["id"], {}).get("decision") == "approved"
        and edge["source_evidence_id"] in current_evidence_ids
        and edge["target_evidence_id"] in current_evidence_ids
    ]
    members["ai/relations.json"] = _json({
        "edges": approved_edges,
        "reviews": [latest_graph_reviews[edge["id"]] for edge in approved_edges],
    })
    members["audit/ai-relation-history.json"] = _json({"edges": all_edges, "reviews": all_reviews})
    members["ai/claims-and-passages.json"] = _json({
        "claim_traces": content.get("ai_claim_traces", []),
        "retracted_claims": content.get("retracted_claims", []),
        "claim_retractions": content.get("claim_retractions", []),
        "passages": content.get("ai_passages", []),
        "runs": content.get("ai_rag_runs", []),
        "assessments": content.get("ai_claim_assessments", []),
        "invalid_outputs": content.get("ai_invalid_outputs", []),
    })
    reports = content.get("ai_evaluation_reports", [])
    members["ai/evaluation.json"] = _json(reports)
    members["ai/retrieval-runs.json"] = _json(content.get("ai_retrieval_runs", []))
    members["ai/retrieval-batches.json"] = _json(content.get("ai_retrieval_batches", []))
    metric_rows = []
    for item in reports:
        report = json.loads(item["report"])
        for metric, value in report.get("metrics", {}).items():
            metric_rows.append({"report_id": item["id"], "metric": metric,
                                "value": value, "dataset_kind": report.get("dataset_kind"),
                                "verdict": report.get("verdict")})
    members["ai/evaluation.csv"] = _csv(
        ["report_id", "metric", "value", "dataset_kind", "verdict"], metric_rows
    )
    manifest = {"snapshot_id": snapshot_id, "snapshot_sha256": snapshot["sha256"], "kind": kind,
                "snapshot_created_at": snapshot["created_at"],
                "files": {name: hashlib.sha256(data).hexdigest() for name, data in members.items()},
                "members": member_manifest, "unresolved": state["problems"]}
    members["manifest.json"] = _json(manifest)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in members.items():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    result = buffer.getvalue()
    with db.connection:
        db.connection.execute("INSERT INTO export_runs VALUES (?,?,?,?,?)",
            (str(uuid4()), snapshot_id, kind, hashlib.sha256(result).hexdigest(),
             datetime.now(timezone.utc).isoformat()))
    return result
