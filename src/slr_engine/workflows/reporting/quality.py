"""Quality gates and PRISMA counts derived from a frozen snapshot."""

import hashlib
import math
import json
import re

def latest_by(rows: list[dict], *fields: str) -> dict:
    result = {}
    for row in rows:
        result[tuple(row.get(field) for field in fields)] = row
    return result


def effective_decisions(content: dict) -> dict:
    """Do not count a V2 decision after its V1 decision or source PDF changes."""
    decisions = latest_by(content["decisions"], "paper_id", "stage")
    documents = latest_by(content["documents"], "paper_id")
    for (paper_id, stage), decision in list(decisions.items()):
        if stage != "V2":
            continue
        v1 = decisions.get((paper_id, "V1"), {})
        document = documents.get((paper_id,), {})
        stale = (v1.get("label") not in ("INCLUDE", "Unsure")
                 or not decision.get("basis_v1_id") or decision["basis_v1_id"] != v1.get("id"))
        if decision.get("label") in ("INCLUDE", "EXCLUDE"):
            stale = (stale or not decision.get("document_id") or decision["document_id"] != document.get("id")
                     or document.get("status") != "parsed" or document.get("integrity", "unverified") != "verified")
        elif decision.get("label") == "UNAVAILABLE":
            previous_id = decision.get("document_id")
            if previous_id:
                stale = stale or previous_id != document.get("id")
            elif document and document.get("created_at", "") >= decision.get("created_at", ""):
                stale = True
        if stale:
            decisions[(paper_id, stage)] = {**decision, "label": "Unsure", "stale_label": decision.get("label"),
                                             "reason": "Quyết định V2 cần duyệt lại vì V1 hoặc PDF thay đổi."}
    return decisions


def is_snow_record(record: dict, runs: dict, snowball_ids: set) -> bool:
    if record["run_id"] in snowball_ids:
        return True
    source = runs.get(record["run_id"], {}).get("source", "")
    if not source.startswith("contribution:"):
        return False
    try:
        provenance = json.loads(record["raw"]).get("source_provenance", [])
    except (TypeError, ValueError, AttributeError):
        return False
    kinds = [item.get("source", "search") for item in provenance if isinstance(item, dict)]
    return bool(kinds) and not any(kind == "search" for kind in kinds) and any(kind.startswith("snowball-") for kind in kinds)


def compute_prisma(content: dict) -> dict:
    runs = {run["id"]: run for run in content["source_runs"]}
    snowball_ids = {item["source_run_id"] for item in content["snowball_runs"]}
    snowball_ids.update(item["source_run_id"] for item in content.get("citation_pages", []))
    main_records = [r for r in content["source_records"] if r["run_id"] in runs and not is_snow_record(r, runs, snowball_ids)]
    snow_records = [r for r in content["source_records"] if r["run_id"] in runs and is_snow_record(r, runs, snowball_ids)]
    errors = content.get("source_errors", [])
    main_errors = [row for row in errors if row["run_id"] in runs and row["run_id"] not in snowball_ids]
    snow_errors = [row for row in errors if row["run_id"] in snowball_ids]
    main_papers = {r["paper_id"] for r in main_records}
    snow_papers = {r["paper_id"] for r in snow_records} - main_papers
    decisions = (latest_by(content["decisions"], "paper_id", "stage") if content.get("member_reporting")
                 else effective_decisions(content))

    def branch(record_count, ids):
        v1 = [decisions.get((paper_id, "V1"), {}).get("label") for paper_id in ids]
        eligible = {paper_id for paper_id in ids if decisions.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")}
        v2 = [decisions.get((paper_id, "V2"), {}).get("label") for paper_id in eligible]
        return {"identified": record_count, "after_dedup": len(ids),
                "v1_excluded": v1.count("EXCLUDE"), "v1_pending": v1.count(None),
                "v2_eligible": len(eligible), "v2_included": v2.count("INCLUDE"),
                "v2_excluded": v2.count("EXCLUDE"), "v2_unavailable": v2.count("UNAVAILABLE"),
                "v2_fulltext_read": v2.count("INCLUDE") + v2.count("EXCLUDE"),
                "v2_pending": v2.count(None) + v2.count("Unsure")}
    members = {}
    member_origins = {}
    imported_run_ids = {row["source_run_id"] for row in content.get("contributions", [])}
    local_ids = {record["paper_id"] for record in content["source_records"]
                 if record["run_id"] not in imported_run_ids}
    records_by_paper = {}
    records_by_run_paper = {}
    for record in content["source_records"]:
        records_by_paper.setdefault(record["paper_id"], []).append(record)
        records_by_run_paper.setdefault((record["run_id"], record["paper_id"]), []).append(record)
    local_member = (content["protocol"].get("approved_by")
                    or content["protocol"]["content"].get("member") or "").strip()
    if local_member:
        members[local_member] = {
            paper_id for paper_id in local_ids
            if decisions.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")
            and decisions.get((paper_id, "V2"), {}).get("label") == "INCLUDE"
        }
        for paper_id in members[local_member]:
            records = [record for record in records_by_paper.get(paper_id, []) if record["run_id"] not in imported_run_ids]
            ordered = sorted(records, key=lambda record: (is_snow_record(record, runs, snowball_ids), record["run_id"]))
            if ordered:
                record = ordered[0]
                member_origins[(local_member, paper_id)] = (
                    "snowball" if is_snow_record(record, runs, snowball_ids)
                    else runs.get(record["run_id"], {}).get("source", "unknown")
                )
    for contribution in content.get("contributions", []):
        member = contribution["member"]
        member_decisions = [d for d in content.get("contribution_decisions", [])
                            if d["contribution_id"] == contribution["id"] and d["status"] in ("accepted", "resolved_existing")]
        latest = latest_by(member_decisions, "paper_id", "stage")
        included = {key[0] for key, decision in latest.items()
                    if key[1] == "V2" and decision["label"] == "INCLUDE"
                    and latest.get((key[0], "V1"), {}).get("label") in ("INCLUDE", "Unsure")}
        members.setdefault(member, set()).update(included)
        for paper_id in included:
            records = records_by_run_paper.get((contribution["source_run_id"], paper_id), [])
            origins = []
            for record in records:
                try:
                    provenance = json.loads(record["raw"]).get("source_provenance", [])
                except (TypeError, ValueError, AttributeError):
                    provenance = []
                for item in provenance:
                    if isinstance(item, dict):
                        origins.append(("snowball" if item.get("source", "search").startswith("snowball-")
                                        else item.get("database") or "unknown"))
            if origins:
                # Main search is assigned first when the same paper also appears via snowballing.
                member_origins.setdefault((member, paper_id), sorted(origins, key=lambda x: (x == "snowball", x))[0])
    member_sets = list(members.values())
    merged_team = set().union(*member_sets) if member_sets else set()
    by_source = {}
    for member, ids in members.items():
        for paper_id in ids:
            origin = member_origins.get((member, paper_id), "unknown")
            by_source[origin] = by_source.get(origin, 0) + 1
    main = branch(len(main_records) + len(main_errors), main_papers)
    main["unusable_before_v1"] = len(main_errors)
    snowball = branch(len(snow_records) + len(snow_errors), snow_papers)
    snowball["unusable_before_v1"] = len(snow_errors)
    return {"main": main, "snowball": snowball,
            "included_total": sum(
                1 for paper_id in main_papers | snow_papers
                if decisions.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")
                and decisions.get((paper_id, "V2"), {}).get("label") == "INCLUDE"
            ),
            "team": {"by_member": {name: len(ids) for name, ids in members.items()},
                     "by_source_before_team_dedup": by_source,
                     "snowball_before_team_dedup": by_source.get("snowball", 0),
                     "sum_before_team_dedup": sum(map(len, member_sets)),
                     "unique_across_imported_members": len(merged_team),
                     "duplicates_between_imported_members": sum(map(len, member_sets)) - len(merged_team)}}


def current_evidence(content: dict) -> dict:
    documents = latest_by(content["documents"], "paper_id")
    decisions = latest_by(content["decisions"], "paper_id", "stage")
    values = latest_by(content["evidence"], "paper_id", "field")
    result = {}
    for key, row in values.items():
        document = documents.get((row["paper_id"],), {})
        v1 = decisions.get((row["paper_id"], "V1"), {})
        v2 = decisions.get((row["paper_id"], "V2"), {})
        if row["field"] == "Gần RQ" and v2.get("near_rq") is not None:
            try:
                factors = set(json.loads(v2["near_rq"]))
            except (TypeError, ValueError):
                continue
            extracted = set(re.findall(r"(?<![A-Za-z])[PICO](?![A-Za-z])", row["value"].upper()))
            if factors != extracted:
                continue
        if (v1.get("label") in ("INCLUDE", "Unsure") and v2.get("label") == "INCLUDE"
                and v2.get("basis_v1_id") == v1.get("id") and v2.get("document_id") == document.get("id")
                and document.get("status") == "parsed" and document.get("integrity", "unverified") == "verified"
                and (row["value"].upper() == "N/A" or document.get("id") == row["document_id"])):
            result[key] = row
    return result


def quality_gates(content: dict) -> dict:
    decisions = effective_decisions(content)
    included = {
        key[0] for key, row in decisions.items() if key[1] == "V2" and row["label"] == "INCLUDE"
        and decisions.get((key[0], "V1"), {}).get("label") in ("INCLUDE", "Unsure")
    }
    evidence = current_evidence(content)
    total = len(included)
    config = content["protocol"]["content"].get("quality_gates") or {
        "min_papers": 12, "tool_ratio": .9, "numeric_ratio": .5,
        "limitations_ratio": .5, "require_metric": True,
    }
    if content["protocol"]["content"].get("profile") == "SWT302 W7":
        config = {"min_papers": 12, "tool_ratio": .9, "numeric_ratio": .5,
                  "limitations_ratio": .5, "require_metric": True}

    def present(paper_id, field):
        value = evidence.get((paper_id, field), {}).get("value", "").strip()
        return bool(value and value.upper() != "N/A")

    tool_field = config.get("tool_field", "Tool/LLM")
    result_field = config.get("result_field", "Kết quả")
    limitations_field = config.get("limitations_field", "Hạn chế")
    metric_field = config.get("metric_field", "Metric")
    tool = sum(present(p, tool_field) for p in included)
    numeric = sum(present(p, result_field) and bool(evidence[(p, result_field)].get("numeric_result_verified")) for p in included)
    limits = sum(present(p, limitations_field) for p in included)
    metrics = sum(present(p, metric_field) and bool(evidence[(p, metric_field)].get("specific_metric_verified")) for p in included)
    return {
        "P1": {"numerator": total, "denominator": total, "pass": total >= int(config["min_papers"])},
        "P2": {"numerator": tool, "denominator": total, "pass": total > 0 and tool / total >= float(config["tool_ratio"])},
        "P3": {"numerator": numeric, "denominator": total, "pass": total > 0 and numeric / total >= float(config["numeric_ratio"]),
               "requires_review": True},
        "P4": {"numerator": limits, "denominator": total, "pass": total > 0 and limits / total >= float(config["limitations_ratio"])},
        "P5": {"numerator": metrics, "denominator": total, "pass": not config["require_metric"] or (total > 0 and metrics == total),
               "requires_review": True},
    }


def evidence_map(content: dict) -> list[dict]:
    evidence = current_evidence(content)
    papers = {paper["id"]: paper for paper in content["papers"]}
    decisions = latest_by(content["decisions"], "paper_id", "stage")
    result = []
    for (paper_id, field), entry in evidence.items():
        if field != "Gần RQ" or decisions.get((paper_id, "V2"), {}).get("label") != "INCLUDE":
            continue
        factors = sorted(set(re.findall(r"(?<![A-Za-z])[PICO](?![A-Za-z])", entry["value"].upper())))
        result.append({"paper_id": paper_id, "title": papers.get(paper_id, {}).get("title", ""),
                       "factors": factors, "count": len(factors), "counter_candidate": len(factors) >= 3,
                       "evidence_id": entry["id"]})
    return result


def gap_report(content: dict) -> list[dict]:
    current = current_evidence(content)
    evidence = {row["id"]: row for row in current.values()}
    papers = {paper["id"]: paper for paper in content["papers"]}
    gates_cfg = content["protocol"]["content"].get("quality_gates") or {}
    limitation_field = gates_cfg.get("limitations_field", "Hạn chế")
    result_field = gates_cfg.get("result_field", "Kết quả")
    limitation_papers = {paper_id for (paper_id, field), row in current.items()
                         if field == limitation_field and row["value"].strip().upper() != "N/A"}
    reports = []
    for gap in content.get("research_gaps", []):
        support_ids = json.loads(gap["supporting"])
        counter_ids = json.loads(gap["counter"])
        solved_ids = json.loads(gap["solved"])
        supporting = [evidence[item_id] for item_id in support_ids if item_id in evidence]
        paper_ids = {entry["paper_id"] for entry in supporting}
        author_groups = set()
        missing_authors = 0
        for paper_id in paper_ids:
            author_text = papers.get(paper_id, {}).get("authors", "") or ""
            group = tuple(sorted(part.strip().casefold() for part in re.split(r",|;", author_text) if part.strip()))
            if group:
                author_groups.add(group)
            else:
                missing_authors += 1
        count = len(author_groups)
        ratings = [current.get((paper_id, "Tin cậy"), {}).get("value", "").strip().casefold() for paper_id in paper_ids]
        high_or_medium = sum(value in ("cao", "vừa") for value in ratings)
        verified_solved, unverified_solved = [], []
        for item_id in solved_ids:
            entry = evidence.get(item_id)
            if not entry:
                continue
            pid = entry["paper_id"]
            conf = current.get((pid, "Tin cậy"), {}).get("value", "").strip().casefold()
            res_cell = current.get((pid, result_field), {})
            has_num = bool(entry.get("numeric_result_verified") or res_cell.get("numeric_result_verified"))
            if conf in ("cao", "vừa") and has_num:
                verified_solved.append(item_id)
            else:
                unverified_solved.append(item_id)
        low_conf = bool(count >= 3 and ratings and all(value == "thấp" for value in ratings))
        gap_warnings = []
        if low_conf:
            gap_warnings.append("Nền yếu: toàn bộ bài ủng hộ khoảng trống có độ tin cậy Thấp.")
        if unverified_solved:
            gap_warnings.append("Có bằng chứng giải quyết gap chưa đạt Tin cậy >= Vừa hoặc chưa xác minh kết quả số.")
        reports.append({"id": gap["id"], "rq": gap["rq"], "statement": gap["statement"],
                        "gap_type": gap["gap_type"], "supporting_papers": len(paper_ids),
                        "distinct_author_groups": count, "authors_missing": missing_authors,
                        "papers_with_limitations": len(limitation_papers),
                        "supporting_high_or_medium": high_or_medium,
                        "low_confidence_foundation": low_conf,
                        "strength": "strong_candidate" if count >= 3 and not verified_solved else "weak_or_needs_review",
                        "counter_evidence_ids": counter_ids, "solved_evidence_ids": solved_ids,
                        "verified_solved_evidence_ids": verified_solved,
                        "unverified_solved_evidence_ids": unverified_solved,
                        "warnings": gap_warnings,
                        "stale_evidence_ids": [item for item in support_ids + counter_ids + solved_ids if item not in evidence],
                        "feasibility": gap["feasibility"], "reviewer": gap["reviewer"]})
    return reports


def crosscheck_report(content: dict) -> dict:
    latest_v1 = latest_by([row for row in content["decisions"] if row["stage"] == "V1"], "paper_id")
    decisions_by_id = {row["id"]: row for row in content["decisions"]}
    current_v1_reviews = latest_by(
        [row for row in content["independent_reviews"]
         if latest_v1.get((row["paper_id"],), {}).get("id") == row["initial_decision_id"]],
        "paper_id",
    )
    pairs = [(decisions_by_id[row["initial_decision_id"]]["label"], row["label"])
             for row in current_v1_reviews.values() if row["initial_decision_id"] in decisions_by_id]
    total = len(pairs)
    agreements = sum(first == second for first, second in pairs)
    agreement = agreements / total if total else None
    labels = ("INCLUDE", "EXCLUDE", "Unsure")
    expected = (sum(sum(first == label for first, _ in pairs) * sum(second == label for _, second in pairs)
                    for label in labels) / (total * total)) if total else None
    kappa = ((agreement - expected) / (1 - expected)) if total and expected is not None and expected < 1 else None
    current = {entry["id"]: entry for entry in current_evidence(content).values()}
    cell_reviews = latest_by([row for row in content["evidence_reviews"] if row["evidence_id"] in current], "evidence_id")
    checked = len(cell_reviews)
    disagreements = sum(current[row["evidence_id"]]["value"] != row["value"] for row in cell_reviews.values())
    cell_ratio = disagreements / checked if checked else None
    profile = content["protocol"]["content"]
    threshold = .10 if profile.get("profile") == "SWT302 W7" else float(
        (profile.get("crosscheck") or {}).get("max_cell_disagreement", .10)
    )
    return {"v1": {"n": total, "agreement_count": agreements, "agreement": agreement,
                   "kappa": kappa, "labels": list(labels)},
            "evidence": {"cells_checked": checked, "cells_disagree": disagreements,
                         "disagreement_ratio": cell_ratio, "threshold": threshold,
                         "requires_full_recheck": cell_ratio is not None and cell_ratio > threshold}}


def readiness(content: dict) -> dict:
    problems = []
    prisma = compute_prisma(content)
    for branch in ("main", "snowball"):
        part = prisma[branch]
        if part["v1_pending"] or part["v2_pending"]:
            problems.append(f"{branch}: còn quyết định sàng lọc đang chờ.")
    if any(row["status"] != "complete" for row in content["search_batches"]):
        problems.append("Có lượt tìm kiếm chưa hoàn tất.")
    if any(row["status"] != "complete" for row in content["source_runs"]):
        problems.append("Có nguồn nhập chưa hoàn tất hoặc còn lỗi.")
    for source in content["source_runs"]:
        if source.get("integrity", "unverified") != "verified":
            problems.append(f"Nguồn {source['id']} thiếu tệp gốc, hash gốc hoặc có tệp đã thay đổi.")
    if any(row["status"] == "pending" for row in content.get("source_errors", [])):
        problems.append("Có bản ghi nguồn bị lỗi chưa phân xử.")
    if any(row["status"] == "open" for row in content.get("dedup_candidates", [])):
        problems.append("Có ứng viên trùng chưa phân xử.")
    imported_runs = {row["source_run_id"] for row in content.get("contributions", [])}
    if any(row["source"].startswith("contribution:") and row["id"] not in imported_runs for row in content["source_runs"]):
        problems.append("Có gói đóng góp chưa được nhập đầy đủ.")
    if any(row["status"] == "pending" for row in content.get("contribution_decisions", []) + content.get("contribution_evidence", [])):
        problems.append("Có đóng góp nhóm chưa được duyệt hoặc phân xử.")
    if any(row["status"] == "pending" and row["verdict"] in ("CONFLICT", "UNCERTAIN")
           for row in content.get("critic_findings", [])):
        problems.append("Có nhận xét critic cần người dùng xử lý.")
    if any(row["status"] != "complete" for row in content["snowball_runs"]):
        problems.append("Có lượt snowballing chưa hoàn tất.")
    if any(row["status"] != "complete" for row in content.get("citation_batches", [])):
        problems.append("Có lượt truy xuất trích dẫn chưa hoàn tất.")
    latest_reviews = latest_by(content["stage_reviews"], "stage")
    latest_decisions = latest_by(content["decisions"], "paper_id", "stage")
    latest_docs = latest_by(content["documents"], "paper_id")
    for (paper_id, stage), decision in latest_decisions.items():
        if stage != "V2":
            continue
        current_v1 = latest_decisions.get((paper_id, "V1"), {})
        if not decision.get("basis_v1_id") or decision["basis_v1_id"] != current_v1.get("id"):
            problems.append(f"V2 của {paper_id} cần duyệt lại vì quyết định V1 thay đổi.")
        if decision["label"] in ("INCLUDE", "EXCLUDE") and decision.get("document_id") != latest_docs.get((paper_id,), {}).get("id"):
            problems.append(f"V2 của {paper_id} cần duyệt lại vì PDF thay đổi hoặc chưa lưu nguồn.")
        if decision["label"] in ("INCLUDE", "EXCLUDE") and latest_docs.get((paper_id,), {}).get("integrity", "unverified") != "verified":
            problems.append(f"PDF của {paper_id} bị thiếu hoặc thay đổi so với bản đã lưu; cần nhập và duyệt lại.")
        if (decision["label"] == "UNAVAILABLE" and
                latest_docs.get((paper_id,), {}).get("created_at", "") > decision.get("created_at", "")):
            problems.append(f"V2 của {paper_id} cần duyệt lại vì có PDF mới sau khi ghi không truy xuất được.")
    required_stages = ["discovery", "v1", "v2", "evidence", "crosscheck", "synthesis"]
    if (content["protocol"]["content"].get("profile") == "SWT302 W7"
            or content["protocol"]["content"].get("snowballing", {}).get("enabled", True)):
        required_stages.append("snowball")
    for stage in required_stages:
        if latest_reviews.get((stage,), {}).get("status") != "approved":
            problems.append(f"Giai đoạn {stage} chưa được kiểm định.")
    discovery_inputs = (content["source_runs"] + content["search_batches"] + content.get("source_errors", []) + content.get("metadata_updates", []) + content.get("source_integrity_reviews", [])
                        + content.get("dedup_candidates", []) + content.get("paper_aliases", []))
    v1_inputs = [d for d in content["decisions"] if d["stage"] == "V1"]
    v2_inputs = [d for d in content["decisions"] if d["stage"] == "V2"] + content["documents"]
    inputs = {
        "discovery": discovery_inputs,
        "v1": discovery_inputs + v1_inputs,
        "v2": v1_inputs + v2_inputs,
        "snowball": content["seeds"] + content.get("seed_reviews", []) + content["snowball_runs"] + content.get("citation_batches", []) + content.get("citation_pages", []),
        "evidence": v1_inputs + v2_inputs + content["evidence"] + content.get("rubrics", []),
        "crosscheck": v1_inputs + v2_inputs + content["evidence"] + content["independent_reviews"] + content["evidence_reviews"] + content["resolutions"],
        "quality": v1_inputs + v2_inputs + content["evidence"] + content.get("rubrics", []),
        "synthesis": discovery_inputs + v1_inputs + v2_inputs + content["claims"] + content.get("research_gaps", [])
                     + content.get("review_notes", []) + content["evidence"]
                     + content.get("claim_retractions", [])
                     + content.get("ai_graph_edges", []) + content.get("ai_graph_reviews", [])
                     + content.get("ai_rag_runs", []),
    }
    for stage, rows in inputs.items():
        review = latest_reviews.get((stage,), {})
        if review.get("status") == "approved" and any(
            max(r.get("created_at") or "", r.get("updated_at") or "", r.get("resolved_at") or "") >= review["created_at"]
            for r in rows
        ):
            problems.append(f"{stage}: dữ liệu đã thay đổi sau lần kiểm định.")
    gates = quality_gates(content)
    protocol_content = content["protocol"]["content"]
    effective = effective_decisions(content)
    retraction_overrides = [
        (note.get("note") or "").casefold()
        for note in content.get("review_notes", [])
        if note.get("category") == "retraction_override"
    ]
    for paper in content.get("papers", []):
        paper_id = paper["id"]
        if (paper.get("retraction_status") == "retracted"
                and effective.get((paper_id, "V2"), {}).get("label") == "INCLUDE"
                and effective.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")):
            doi_norm = re.sub(
                r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)",
                "",
                (paper.get("doi") or "").strip(),
                flags=re.I,
            ).casefold()
            pid_lower = paper_id.casefold()
            if not any(pid_lower in text or (doi_norm and doi_norm in text) for text in retraction_overrides):
                problems.append(f"Paper {paper_id} đã bị rút bài (retracted); cần ghi chú xử lý hoặc loại khỏi V2 INCLUDE.")
    for seed in content["seeds"]:
        decision = effective.get((seed["paper_id"], "V2"), {})
        if decision.get("label") != "INCLUDE":
            problems.append("Có seed không còn được duyệt INCLUDE ở V2 hiện hành.")
            continue
        if not seed.get("basis_v2_id") or seed["basis_v2_id"] != decision.get("id"):
            problems.append("Quyết định V2 của seed đã thay đổi; cần xác nhận lại seed và lượt snowballing.")
        try:
            seed_factors = set(json.loads(seed["pico_matches"]))
            current_factors = set(json.loads(decision.get("near_rq") or "[]"))
        except (TypeError, ValueError):
            seed_factors, current_factors = set(), set()
        if seed_factors != current_factors:
            problems.append("PICO của seed đã thay đổi; cần xác nhận lại seed và lượt snowballing.")
        if protocol_content.get("profile") == "SWT302 W7" and len(seed_factors) < 3:
            problems.append("Seed SWT302 chưa khớp đủ ba yếu tố PICO.")
    custom_fields = protocol_content.get("evidence_fields") or []
    if protocol_content.get("profile") != "SWT302 W7":
        current = current_evidence(content)
        expected_fields = ([field["name"] for field in custom_fields] if custom_fields else
                           ["Paper", "Tool/LLM", "Dataset", "Metric", "Đối chứng", "Kết quả", "Code", "Hạn chế", "Gần RQ", "Tin cậy"])
        final_ids = {paper_id for (paper_id, stage), decision in latest_decisions.items()
                     if stage == "V2" and decision["label"] == "INCLUDE"
                     and latest_decisions.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")}
        for paper_id in final_ids:
            missing = [field for field in expected_fields if (paper_id, field) not in current]
            if missing:
                problems.append(f"Paper {paper_id} chưa có bằng chứng hiện hành cho: {', '.join(missing)}.")
    if content["protocol"]["content"].get("profile") == "SWT302 W7":
        note_categories = {note["category"] for note in content.get("review_notes", [])}
        if {"coverage", "language", "publication_bias"} - note_categories:
            problems.append("Cần ghi hạn chế review về độ phủ, ngôn ngữ và thiên lệch công bố.")
        local_name = (content["protocol"].get("approved_by") or content["protocol"]["content"].get("member") or "").strip()
        imported_ids = {item["source_run_id"] for item in content.get("contributions", [])}
        has_local = any(row["run_id"] not in imported_ids for row in content["source_records"])
        member_names = {local_name.casefold()} if local_name and has_local else set()
        member_names.update(item["member"].strip().casefold() for item in content.get("contributions", [])
                            if item["member"].strip() and any(row["run_id"] == item["source_run_id"]
                                                               for row in content["source_records"]))
        if len(member_names) < 3:
            problems.append("Mẫu SWT302 cần ít nhất ba thành viên; khi làm độc lập hãy dùng protocol tùy chỉnh hoặc xuất nháp.")
        seed_reviewers = {seed["reviewer"].strip().casefold() for seed in content["seeds"] if seed.get("reviewer")}
        if member_names - seed_reviewers:
            problems.append("Chưa có seed được ghi cho từng thành viên trong mẫu SWT302.")
        sources = {r["source"] for r in content["source_runs"]
                   if not r["source"].startswith(("snowball-", "contribution:"))}
        contribution_run_ids = {r["source_run_id"] for r in content.get("contributions", [])}
        for row in content["source_records"]:
            if row["run_id"] not in contribution_run_ids:
                continue
            try:
                metadata = json.loads(row["raw"])
            except (TypeError, ValueError):
                continue
            for source in metadata.get("source_provenance", []):
                name = source.get("database", "") if isinstance(source, dict) else ""
                if name and not name.startswith(("snowball-", "contribution:")):
                    sources.add(name)
        if len(sources) < 3:
            problems.append("Mẫu SWT302 cần ít nhất ba nguồn.")
        if not content["seeds"]:
            problems.append("Chưa có seed snowballing được duyệt.")
        for seed in content["seeds"]:
            directions = {run["direction"] for run in content["snowball_runs"]
                          if run["seed_id"] == seed["id"] and run["status"] == "complete"}
            if directions != {"back", "fwd"}:
                problems.append("Mỗi seed cần hoàn tất một lượt backward và forward.")
                break
        w7_fields = ("Paper", "Tool/LLM", "Dataset", "Metric", "Đối chứng",
                     "Kết quả", "Code", "Hạn chế", "Gần RQ", "Tin cậy")
        evidence = current_evidence(content)
        current_decisions = latest_by(content["decisions"], "paper_id", "stage")
        papers_by_id = {item["id"]: item for item in content["papers"]}
        final_ids = {paper_id for (paper_id, stage), decision in current_decisions.items()
                     if stage == "V2" and decision["label"] == "INCLUDE"
                     and current_decisions.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")}
        for paper_id in final_ids:
            if any((paper_id, field) not in evidence for field in w7_fields):
                problems.append(f"Paper {paper_id} chưa đủ 10 trường bằng chứng đã duyệt.")
            if current_decisions[(paper_id, "V2")].get("near_rq") is None:
                problems.append(f"Paper {paper_id} chưa ghi PICO tại V2.")
            paper = papers_by_id.get(paper_id)
            if paper and not paper.get("doi"):
                try:
                    meta = json.loads(paper.get("metadata") or "{}")
                except ValueError:
                    meta = {}
                if not (meta.get("url") or meta.get("openalex_id")):
                    problems.append(f"Paper {paper_id} thiếu DOI hoặc URL kiểm chứng.")
        rubrics = latest_by(content.get("rubrics", []), "paper_id")
        current_ids = {row["id"] for row in evidence.values()}
        for paper_id in final_ids:
            rating = evidence.get((paper_id, "Tin cậy"))
            rubric = rubrics.get((paper_id,))
            if not rubric or not rating or rubric["evidence_id"] != rating["id"]:
                problems.append(f"Paper {paper_id} chưa có rubric Tin cậy hiện hành.")
                continue
            answers = json.loads(rubric["answers"])
            if any(source not in current_ids for answer in answers.values() for source in answer.get("evidence_ids", [])):
                problems.append(f"Rubric của {paper_id} dùng bằng chứng đã thay đổi.")
    crosscheck = content["protocol"]["content"].get("crosscheck") or {
        "v1_ratio": .2, "evidence_ratio": .2, "evidence_min_papers": 3,
    }
    if content["protocol"]["content"].get("profile") == "SWT302 W7":
        crosscheck = {"v1_ratio": .2, "evidence_ratio": .2, "evidence_min_papers": 3}
    decisions = {d["id"]: d for d in content["decisions"]}
    latest_v1 = latest_by([d for d in content["decisions"] if d["stage"] == "V1"], "paper_id")
    reviewed = {r["paper_id"] for r in content["independent_reviews"]
                if latest_v1.get((r["paper_id"],), {}).get("id") == r["initial_decision_id"]}
    minimum = math.ceil(len(latest_v1) * float(crosscheck["v1_ratio"]))
    if len(reviewed) < minimum or (float(crosscheck["v1_ratio"]) > 0 and not latest_v1):
        problems.append(f"Mẫu kiểm chéo V1 chưa đủ {minimum} quyết định hiện tại.")
    if content["protocol"]["content"].get("profile") == "SWT302 W7":
        populations = {"retained" if decision["label"] in ("INCLUDE", "Unsure") else "excluded"
                       for decision in latest_v1.values()}
        sampled = {"retained" if latest_v1[(paper_id,)]["label"] in ("INCLUDE", "Unsure") else "excluded"
                   for paper_id in reviewed if (paper_id,) in latest_v1}
        if populations == {"retained", "excluded"} and sampled != populations:
            problems.append("Mẫu kiểm chéo V1 cần có cả bài giữ lại và bài bị loại.")
    included = prisma["included_total"]
    current = current_evidence(content)
    by_paper = {}
    for (paper_id, _), entry in current.items():
        by_paper.setdefault(paper_id, set()).add(entry["id"])
    reviewed_ids = {review["evidence_id"] for review in content["evidence_reviews"]}
    included_ids = {paper_id for (paper_id, stage), decision in latest_decisions.items()
                    if stage == "V2" and decision["label"] == "INCLUDE"
                    and latest_decisions.get((paper_id, "V1"), {}).get("label") in ("INCLUDE", "Unsure")}
    evidence_sample = {paper_id for paper_id, ids in by_paper.items()
                       if paper_id in included_ids and ids and ids.issubset(reviewed_ids)}
    required = min(included, max(int(crosscheck["evidence_min_papers"]),
                                 math.ceil(included * float(crosscheck["evidence_ratio"])))) if included else 0
    if len(evidence_sample) < required:
        problems.append(f"Mẫu kiểm chéo bằng chứng chưa đủ {required} paper.")
    resolutions = {(r["kind"], r["review_id"]) for r in content["resolutions"]}
    for review in content["independent_reviews"]:
        initial = decisions.get(review["initial_decision_id"])
        if initial and initial["label"] != review["label"] and ("v1", review["id"]) not in resolutions:
            problems.append("Có bất đồng V1 chưa phân xử.")
            break
    evidence_values = {e["id"]: e for e in content["evidence"]}
    for review in content["evidence_reviews"]:
        original = evidence_values.get(review["evidence_id"])
        if original and original["value"] != review["value"] and ("evidence", review["id"]) not in resolutions:
            problems.append("Có bất đồng bằng chứng chưa phân xử.")
            break
    for name, gate in gates.items():
        if not gate["pass"]:
            problems.append(f"{name} chưa đạt.")
    if latest_reviews.get(("quality",), {}).get("status") != "approved":
        problems.append("Các cổng chất lượng cần được kiểm định.")
    if not content["claims"]:
        problems.append("Chưa có nhận định tổng hợp đã duyệt.")
    current_ids = {row["id"] for row in current_evidence(content).values()}
    if any(link["evidence_id"] not in current_ids for link in content.get("claim_links", [])):
        problems.append("Có nhận định dùng bằng chứng đã thay đổi.")
    edge_reviews = {review["edge_id"]: review for review in content.get("ai_graph_reviews", [])}
    graph_edges = {edge["id"]: edge for edge in content.get("ai_graph_edges", [])}
    passages = {passage["id"]: passage for passage in content.get("ai_passages", [])}
    evidence_rows = {row["id"]: row for row in current_evidence(content).values()}
    rag_runs = {run["id"] for run in content.get("ai_rag_runs", [])}
    claim_support = {}
    for link in content.get("claim_links", []):
        if link["role"] == "support":
            claim_support.setdefault(link["claim_id"], set()).add(link["evidence_id"])
    for trace in content.get("ai_claim_traces", []):
        try:
            edge_ids = json.loads(trace["edge_ids"])
            citations = json.loads(trace["citations"])
        except (KeyError, TypeError, ValueError):
            problems.append("Nhận định AI có thông tin nguồn không hợp lệ.")
            continue
        if not isinstance(edge_ids, list) or any(not isinstance(edge_id, str) for edge_id in edge_ids) or not isinstance(citations, list) or any(
            not isinstance(citation, dict) or not isinstance(citation.get("evidence_id"), str)
            or not isinstance(citation.get("passage_id"), str) for citation in citations
        ):
            problems.append("Nhận định AI có thông tin nguồn không hợp lệ.")
            continue
        if trace.get("rag_run_id") not in rag_runs:
            problems.append("Nhận định AI thiếu lượt tổng hợp nguồn.")
        if {citation.get("evidence_id") for citation in citations} != claim_support.get(trace["claim_id"], set()):
            problems.append("Nhận định AI có liên kết bằng chứng không khớp đoạn dẫn.")
        for citation in citations:
            passage = passages.get(citation.get("passage_id"))
            evidence = evidence_rows.get(citation.get("evidence_id"))
            quote = citation.get("quote")
            if (not passage or not evidence or not isinstance(quote, str) or not quote.strip()
                    or quote not in passage["text"] or passage["paper_id"] != evidence["paper_id"]
                    or passage["document_id"] != evidence["document_id"] or passage["page"] != evidence["page"]
                    or quote not in evidence.get("quote", "")):
                problems.append("Nhận định AI có đoạn dẫn hoặc bằng chứng đã thay đổi.")
                break
        for edge_id in edge_ids:
            edge = graph_edges.get(edge_id)
            if (not edge or edge_reviews.get(edge_id, {}).get("decision") != "approved"
                    or edge["source_evidence_id"] not in current_ids
                    or edge["target_evidence_id"] not in current_ids):
                problems.append("Nhận định AI dùng quan hệ đã thay đổi hoặc bị thu hồi.")
                break
    if any(gap["stale_evidence_ids"] for gap in gap_report(content)):
        problems.append("Có gap dùng bằng chứng đã thay đổi.")
    crosscheck = crosscheck_report(content)
    if crosscheck["evidence"]["requires_full_recheck"]:
        last_review = latest_reviews.get(("evidence",), {})
        latest_check = max((row.get("created_at", "") for row in content["evidence_reviews"]), default="")
        if last_review.get("status") != "approved" or last_review.get("created_at", "") <= latest_check:
            problems.append("Tỷ lệ ô lệch vượt ngưỡng; cần rà lại toàn bảng rồi xác nhận lại giai đoạn bằng chứng.")
    requires_counter = (content["protocol"]["content"].get("profile") == "SWT302 W7"
                        or content["protocol"]["content"].get("synthesis", {}).get("require_counter_search", True))
    if requires_counter:
        authorizations = {row["id"] for row in content.get("search_authorizations", []) if row["purpose"] == "counter"}
        source_runs = {run["id"]: run for run in content["source_runs"]}
        imported_counter = any(link["authorization_id"] in authorizations
                               and source_runs.get(link["source_run_id"], {}).get("status") == "complete"
                               for link in content.get("source_run_authorizations", []))
        if not imported_counter and not any(batch.get("authorization_id") in authorizations and batch["status"] == "complete"
                                            for batch in content["search_batches"]):
            problems.append("Chưa hoàn tất lượt tìm phản chứng được phê duyệt.")
    return {"ready": not problems, "problems": problems, "prisma": prisma, "gates": gates, "crosscheck": crosscheck}


def living_review_delta(db, project_id: str, revision: str, pinned_snapshot_id: str) -> dict:
    row = db.connection.execute(
        "SELECT project_id, protocol_id, content, sha256, created_at FROM snapshots WHERE id=?",
        (pinned_snapshot_id,),
    ).fetchone()
    if not row or row[0] != project_id or row[1] != revision:
        raise ValueError("Snapshot không tồn tại hoặc không thuộc protocol.")
    if hashlib.sha256(row[2].encode()).hexdigest() != row[3]:
        raise ValueError("Snapshot không tồn tại hoặc bị thay đổi.")
    pinned_created_at = row[4]
    pinned_content = json.loads(row[2])
    pinned_paper_ids = {item["id"] for item in pinned_content.get("papers", [])}
    pinned_decision_ids = {item["id"] for item in pinned_content.get("decisions", [])}
    pinned_document_ids = {item["id"] for item in pinned_content.get("documents", [])}

    paper_rows = db.connection.execute(
        """SELECT DISTINCT s.paper_id
           FROM source_records s
           JOIN source_runs r ON r.id=s.run_id
           JOIN papers p ON p.id=s.paper_id
           WHERE r.project_id=? AND r.protocol_id=? AND r.scope='official'
             AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)
             AND r.created_at > ?""",
        (project_id, revision, pinned_created_at),
    ).fetchall()
    new_papers = sum(1 for (paper_id,) in paper_rows if paper_id not in pinned_paper_ids)

    v1_rows = db.connection.execute(
        """SELECT id FROM screening_decisions
           WHERE project_id=? AND protocol_id=? AND stage='V1' AND created_at > ?""",
        (project_id, revision, pinned_created_at),
    ).fetchall()
    new_v1_decisions = sum(1 for (decision_id,) in v1_rows if decision_id not in pinned_decision_ids)

    v2_rows = db.connection.execute(
        """SELECT id FROM screening_decisions
           WHERE project_id=? AND protocol_id=? AND stage='V2' AND created_at > ?""",
        (project_id, revision, pinned_created_at),
    ).fetchall()
    new_v2_decisions = sum(1 for (decision_id,) in v2_rows if decision_id not in pinned_decision_ids)

    doc_rows = db.connection.execute(
        """SELECT d.id FROM documents d
           JOIN papers p ON p.id=d.paper_id
           WHERE p.project_id=? AND d.created_at > ?
             AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)
             AND EXISTS (
                 SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
                 WHERE s.paper_id=p.id AND r.project_id=? AND r.protocol_id=? AND r.scope='official'
             )""",
        (project_id, pinned_created_at, project_id, revision),
    ).fetchall()
    new_documents = sum(1 for (document_id,) in doc_rows if document_id not in pinned_document_ids)

    has_updates = bool(new_papers or new_v1_decisions or new_v2_decisions or new_documents)
    return {
        "pinned_snapshot_id": pinned_snapshot_id,
        "pinned_created_at": pinned_created_at,
        "new_papers": new_papers,
        "new_v1_decisions": new_v1_decisions,
        "new_v2_decisions": new_v2_decisions,
        "new_documents": new_documents,
        "has_updates": has_updates,
    }
