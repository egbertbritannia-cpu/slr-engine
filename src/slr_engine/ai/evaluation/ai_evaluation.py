"""Evaluation reports tied to frozen references and research snapshots."""

import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.ai.active_learning import select_prioritized_order
from slr_engine.workflows.reporting.quality import current_evidence, effective_decisions, latest_by
from slr_engine.workflows.reporting.snapshot import get_snapshot


def compute_wss_at_recall(labels: list[str], target_recall: float = 0.95) -> float | None:
    """Compute Work Saved over Sampling at ``target_recall`` (Cohen et al., 2006)."""
    if not 0.0 < target_recall <= 1.0:
        raise ValueError("target_recall phải nằm trong khoảng (0, 1].")
    total = len(labels)
    relevant_total = sum(1 for label in labels if label == "INCLUDE")
    if total == 0 or relevant_total == 0:
        return None
    found = 0
    for idx, label in enumerate(labels, 1):
        if label == "INCLUDE":
            found += 1
        if found / relevant_total >= target_recall:
            return target_recall - (idx / total)
    return None


def compute_atd(labels: list[str]) -> float | None:
    """Compute Average Time to Discovery (1-indexed mean rank of relevant papers)."""
    positions = [idx for idx, label in enumerate(labels, 1) if label == "INCLUDE"]
    if not positions:
        return None
    return sum(positions) / len(positions)


def compute_al_loss(labels: list[str]) -> float | None:
    """Compute normalized ranking loss area between oracle and observed recall curve."""
    total = len(labels)
    positions = [idx for idx, label in enumerate(labels, 1) if label == "INCLUDE"]
    relevant_total = len(positions)
    if total == 0 or relevant_total == 0:
        return None
    if relevant_total == total:
        return 0.0
    min_rank_sum = relevant_total * (relevant_total + 1) / 2.0
    return (sum(positions) - min_rank_sum) / (relevant_total * (total - relevant_total))


def compute_recall_curve(labels: list[str]) -> list[float]:
    """Compute cumulative recall at each screening step."""
    relevant_total = sum(1 for label in labels if label == "INCLUDE")
    if not labels or relevant_total == 0:
        return []
    found = 0
    curve: list[float] = []
    for label in labels:
        if label == "INCLUDE":
            found += 1
        curve.append(found / relevant_total)
    return curve


def compute_erf_at_budget(labels: list[str], budget: int) -> float | None:
    """Compute Extra Relevant Found recall gain over random baseline at ``budget``."""
    total = len(labels)
    relevant_total = sum(1 for label in labels if label == "INCLUDE")
    if total == 0 or relevant_total == 0 or budget <= 0:
        return None
    effective_budget = min(budget, total)
    found_at_budget = sum(1 for label in labels[:effective_budget] if label == "INCLUDE")
    return (found_at_budget / relevant_total) - (effective_budget / total)


def _replay_active_learning(manifest: dict, content: dict, budget: int) -> dict:

    papers = {paper["id"]: paper for paper in content["papers"]}
    aliases = {row["duplicate_id"]: row["canonical_id"] for row in content.get("paper_aliases", [])}

    def canonical(paper_id):
        visited = set()
        while paper_id in aliases:
            if paper_id in visited:
                raise ValueError("Chuỗi bài trùng trong snapshot chứa vòng lặp.")
            visited.add(paper_id)
            paper_id = aliases[paper_id]
        return paper_id

    train_ids = {canonical(row["paper_id"]) for row in manifest.get("train", [])}
    replay_ids = {canonical(row["paper_id"]) for row in manifest.get("replay", [])}
    holdout_ids = {canonical(row["paper_id"]) for row in manifest.get("holdout", [])}
    if train_ids & holdout_ids or train_ids & replay_ids or replay_ids & holdout_ids:
        return {"status": "unmeasured", "reason": "Bài trùng làm giao nhau các tập train, replay và holdout."}
    if any(canonical(row["paper_id"]) != row["paper_id"]
           for split in ("train", "replay", "holdout") for row in manifest.get(split, [])):
        return {"status": "unmeasured", "reason": "Bí danh bài đã thay đổi sau khi khóa tham chiếu. Cần tạo bộ mới."}
    train = [row for row in manifest.get("train", [])
             if row.get("paper_id") in papers and row.get("label") in ("INCLUDE", "EXCLUDE")]
    replay = [row for row in manifest.get("replay", [])
              if row.get("paper_id") in papers and row.get("label") in ("INCLUDE", "EXCLUDE")]
    if not replay or {row["label"] for row in train} != {"INCLUDE", "EXCLUDE"}:
        return {"status": "unmeasured", "reason": "Cần nhãn khởi tạo đủ hai lớp và tập replay có nhãn."}
    inputs = [item for item in content.get("screening_inputs", []) if not item.get("is_exploratory")]
    if not inputs:
        return {"status": "unmeasured", "reason": "Cần tập V1 chính thức đã đóng băng cho mô phỏng."}
    frozen_metadata = json.loads(inputs[-1].get("paper_metadata") or "{}")
    original_ids = json.loads(inputs[-1]["paper_ids"])
    positions = {paper_id: index for index, paper_id in enumerate(original_ids)}
    if any(row["paper_id"] not in positions for row in train + replay):
        return {"status": "unmeasured", "reason": "Bài train hoặc replay không thuộc tập V1 đã đóng băng."}
    train.sort(key=lambda row: positions[row["paper_id"]])
    replay.sort(key=lambda row: positions[row["paper_id"]])

    def text(row):
        paper = frozen_metadata.get(row["paper_id"], papers[row["paper_id"]])
        return str(paper.get("title") or "") + " " + str(paper.get("abstract") or "")

    al_config = (content.get("protocol", {}).get("content", {}).get("active_learning") or {})
    algorithm = al_config.get("algorithm", "elas_hybrid")
    hybrid_ratio = float(al_config.get("hybrid_ratio", 0.95))
    seed = int(al_config.get("seed", 42))

    baseline = sum(row["label"] == "INCLUDE" for row in replay[:budget])
    remaining = list(replay)
    observed = list(train)
    full_read = []
    while remaining:
        order, _ = select_prioritized_order(
            [text(row) for row in observed],
            [row["label"] for row in observed],
            [text(row) for row in remaining],
            algorithm=algorithm,
            hybrid_ratio=hybrid_ratio,
            seed=seed + len(full_read),
        )
        selected = order[0]
        item = remaining.pop(selected)
        full_read.append(item)
        observed.append(item)
    read = full_read[:max(0, budget)]
    full_labels = [row["label"] for row in full_read]
    return {
        "status": "measured",
        "budget": budget,
        "baseline_found": baseline,
        "active_found": sum(row["label"] == "INCLUDE" for row in read),
        "relevant_total": sum(row["label"] == "INCLUDE" for row in replay),
        "read_ids": [row["paper_id"] for row in read],
        "wss_95": compute_wss_at_recall(full_labels, 0.95),
        "atd": compute_atd(full_labels),
        "loss": compute_al_loss(full_labels),
        "erf_at_budget": compute_erf_at_budget(full_labels, budget),
        "recall_curve": compute_recall_curve(full_labels),
    }


def assess_claim(db, trace_id: str, claim_index: int, supported: bool,
                 reviewer: str, note: str = "") -> str:
    row = db.connection.execute("SELECT result FROM ai_rag_runs WHERE id=?", (trace_id,)).fetchone()
    if not row or not reviewer.strip() or type(supported) is not bool:
        raise ValueError("Cần lượt trả lời, kết luận và người đánh giá hợp lệ.")
    claims = json.loads(row[0]).get("claims", [])
    if type(claim_index) is not int or not 0 <= claim_index < len(claims):
        raise ValueError("Không tìm thấy nhận định cần đánh giá.")
    assessment_id = str(uuid4())
    with db.connection:
        db.connection.execute(
            "INSERT INTO ai_claim_assessments VALUES (?,?,?,?,?,?,?)",
            (assessment_id, trace_id, claim_index, int(supported), reviewer.strip(), note.strip(),
             datetime.now(timezone.utc).isoformat()),
        )
    return assessment_id


def evaluate_ai(db, snapshot_id: str, eval_set_id: str) -> dict:
    snapshot = get_snapshot(db, snapshot_id)
    content = snapshot["content"]
    project, revision = content["protocol"]["project_id"], content["protocol"]["id"]
    reference = next((row for row in content.get("ai_evaluation_sets", [])
                      if row["id"] == eval_set_id), None)
    if not reference:
        raise ValueError("Bộ tham chiếu không thuộc snapshot này.")
    if hashlib.sha256(reference["manifest"].encode("utf-8")).hexdigest() != reference["sha256"]:
        raise ValueError("Nội dung bộ tham chiếu không khớp hash đã khóa.")
    manifest = json.loads(reference["manifest"])
    config = content["protocol"]["content"].get("ai_evaluation") or {}
    k = int(config.get("k", 5))
    runs = content.get("ai_rag_runs", [])
    retrieval_results = {}
    selected_runs = {}
    requested_questions = {query.get("question") for query in manifest.get("retrieval_queries", [])}
    for run in runs:
        run_snapshot = get_snapshot(db, run["snapshot_id"])["content"]
        if (run["question"] in requested_questions
                and any(item["id"] == eval_set_id for item in run_snapshot.get("ai_evaluation_sets", []))):
            selected_runs[run["question"]] = run
    runs = list(selected_runs.values())
    retrieval_runs = {}
    benchmark_runs = [run for run in content.get("ai_retrieval_runs", [])
                      if run["evaluation_set_id"] == eval_set_id and run.get("batch_id")]
    batches = [batch for batch in content.get("ai_retrieval_batches", [])
               if batch["evaluation_set_id"] == eval_set_id]
    latest_batch = batches[-1]["id"] if batches else None
    for run in benchmark_runs:
        if run["batch_id"] == latest_batch and run["question"] in requested_questions:
            retrieval_runs[run["question"]] = run
            retrieval_results[run["question"]] = json.loads(run["result"])
    queries = manifest.get("retrieval_queries", [])
    recall_values, recall_before, recall_lexical, recall_semantic = [], [], [], []
    ranks_before, ranks_after, examples = [], [], []
    for query in queries:
        expected = set(query.get("passage_ids") or [])
        result = retrieval_results.get(query.get("question"))
        if not expected or not result:
            continue
        before = result.get("retrieval_order", [])
        after = result.get("reranked_order", [])
        found = expected.intersection(after[:k])
        recall_values.append(len(found) / len(expected))
        retrieval = result.get("retrieval", {})
        mode = retrieval.get("mode")
        if mode == "hybrid" and not retrieval.get("warnings"):
            recall_before.append(len(expected.intersection(before[:k])) / len(expected))
        if mode in ("hybrid", "lexical"):
            recall_lexical.append(len(expected.intersection(retrieval.get("lexical_order", [])[:k])) / len(expected))
        if mode in ("hybrid", "semantic"):
            recall_semantic.append(len(expected.intersection(retrieval.get("semantic_order", [])[:k])) / len(expected))
        if result.get("reranking", {}).get("run_id") and not result["reranking"].get("fallback_reason"):
            rerank_before = result["reranking"].get("original_order", [])
            rerank_after = result["reranking"].get("passage_ids", [])
            for order, target in ((rerank_before, ranks_before), (rerank_after, ranks_after)):
                positions = [i for i, passage_id in enumerate(order[:k], 1) if passage_id in expected]
                target.append(1 / min(positions) if positions else 0.0)
        if found != expected:
            examples.append({"question": query["question"], "missing_passage_ids": sorted(expected - found)})
    expected_cells = manifest.get("extraction", [])
    current = current_evidence(content)
    documents = latest_by(content.get("documents", []), "paper_id")
    decisions = effective_decisions(content)
    latest_runs = {}
    for extraction_run in content.get("extraction_runs", []):
        if extraction_run["created_at"] >= reference["created_at"]:
            latest_runs[extraction_run["paper_id"]] = extraction_run
    selected_run_ids = {run["id"] for run in latest_runs.values()}
    proposals_by_field = {}
    for proposal in content.get("extraction_proposals", []):
        if proposal["run_id"] in selected_run_ids:
            key = (proposal["run_id"], proposal["field"])
            proposals_by_field.setdefault(key, []).append(proposal)
    correct = 0
    approved_correct = 0
    measured_cells = 0
    missing_proposals = 0
    missing_runs = 0
    for reference_cell in expected_cells:
        if not all(key in reference_cell for key in ("paper_id", "field", "value")):
            continue
        paper_id, field = reference_cell["paper_id"], reference_cell["field"]
        run = latest_runs.get(paper_id)
        document = documents.get((paper_id,), {})
        v2 = decisions.get((paper_id, "V2"), {})
        if (not run or run["status"] != "completed" or run["document_id"] != document.get("id")
                or document.get("integrity") != "verified" or v2.get("label") != "INCLUDE"
                or run.get("basis_v2_id") != v2.get("id")):
            missing_runs += 1
            examples.append({"paper_id": paper_id, "field": field,
                             "expected": reference_cell["value"],
                             "run_id": run["id"] if run else None,
                             "reason": "Chưa có lượt trích xuất đã hoàn tất sau khi khóa tham chiếu."})
            continue
        measured_cells += 1
        predictions = proposals_by_field.get((run["id"], field), []) if run else []
        observed = current.get((paper_id, field))
        expected_value = str(reference_cell["value"]).strip()
        expected_norm = " ".join(expected_value.split()).casefold()
        matched_prediction = next(
            (p for p in predictions
             if p["status"] != "invalid_quote" and " ".join(str(p["value"]).split()).casefold() == expected_norm),
            None,
        )
        prediction = matched_prediction or (predictions[0] if predictions else None)
        valid_prediction = matched_prediction is not None
        if valid_prediction:
            correct += 1
        if observed and " ".join(str(observed["value"]).split()).casefold() == expected_norm:
            approved_correct += 1
        if not prediction:
            missing_proposals += 1
        if not valid_prediction:
            examples.append({"paper_id": paper_id, "field": field,
                             "expected": reference_cell["value"],
                             "ai_proposal": prediction["value"] if prediction else None,
                             "proposal_status": prediction["status"] if prediction else "missing",
                             "proposal_id": prediction["id"] if prediction else None,
                             "run_id": run["id"] if run else None,
                             "approved_value": observed["value"] if observed else None})
    assessments = {}
    included_runs = {run["id"] for run in runs}
    for row in content.get("ai_claim_assessments", []):
        run_id, index, supported = row["rag_run_id"], row["claim_index"], row["supported"]
        if run_id in included_runs:
            assessments[(run_id, index)] = bool(supported)
    claim_total = sum(len(json.loads(run["result"]).get("claims", [])) for run in runs)
    supported = sum(assessments.values())
    holdout_labels = {row["paper_id"]: row["label"] for row in manifest.get("holdout", [])}
    aliases = {row["duplicate_id"]: row["canonical_id"] for row in content.get("paper_aliases", [])}
    duplicate_ids = set(aliases)
    def canonical_id(paper_id):
        seen = set()
        while paper_id in aliases:
            if paper_id in seen:
                raise ValueError("Chuỗi bài trùng trong snapshot chứa vòng lặp.")
            seen.add(paper_id)
            paper_id = aliases[paper_id]
        return paper_id
    reference_stale = bool(duplicate_ids.intersection(
        row["paper_id"] for split in ("train", "replay", "holdout") for row in manifest.get(split, [])
    ))
    candidates = [
        run for run in content.get("screening_runs", [])
        if not reference_stale and run["mode"] == "full" and run["created_at"] >= reference["created_at"]
        and set(holdout_labels).issubset(set(json.loads(run["paper_ids"])))
    ]
    selected_pilot_id = candidates[-1].get("pilot_run_id") if candidates else None
    pilot_runs = [run for run in content.get("screening_runs", [])
                  if run["mode"] == "pilot" and run["id"] == selected_pilot_id]
    pilot = {}
    if pilot_runs:
        run_id = pilot_runs[-1]["id"]
        references = {row["paper_id"]: row["label"] for row in content.get("pilot_reference", [])
                      if row["run_id"] == run_id}
        proposals = [row for row in content.get("screening_proposals", []) if row["run_id"] == run_id]
        relevant = sum(label in ("INCLUDE", "Unsure") for label in references.values())
        retained = sum(references.get(row["paper_id"]) in ("INCLUDE", "Unsure")
                       and row["label"] in ("INCLUDE", "Unsure") for row in proposals)
        retrieved = sum(row["paper_id"] in references and row["label"] in ("INCLUDE", "Unsure")
                        for row in proposals)
        invalid_outputs = 0
        for proposal in proposals:
            details = json.loads(proposal.get("details") or "{}")
            if details.get("invalid_output") or (not details.get("assessment") and details.get("raw_output")):
                invalid_outputs += 1
        pilot = {"run_id": run_id, "references": len(references), "completed": len(proposals),
                 "false_exclusions": [row["paper_id"] for row in proposals
                                      if row["label"] == "EXCLUDE"
                                      and references.get(row["paper_id"]) in ("INCLUDE", "Unsure")],
                 "retain_recall": retained / relevant if relevant else None,
                 "retain_precision": retained / retrieved if retrieved else None,
                 "invalid_outputs": invalid_outputs,
                 "holdout_overlap": sorted({canonical_id(item) for item in references}.intersection(
                     canonical_id(item) for item in holdout_labels
                 ))}
    screening_holdout = {}
    if holdout_labels and candidates:
        holdout_run = candidates[-1]
        predictions = {
            row["paper_id"]: row for row in content.get("screening_proposals", [])
            if row["run_id"] == holdout_run["id"] and row["paper_id"] in holdout_labels
        }
        relevant = sum(label == "INCLUDE" for label in holdout_labels.values())
        retained = sum(holdout_labels[paper_id] == "INCLUDE" and row["label"] in ("INCLUDE", "Unsure")
                       for paper_id, row in predictions.items())
        retrieved = sum(row["label"] in ("INCLUDE", "Unsure") for row in predictions.values())
        invalid_holdout = []
        for paper_id, row in predictions.items():
            details = json.loads(row.get("details") or "{}")
            if details.get("invalid_output") or (not details.get("assessment") and details.get("raw_output")):
                invalid_holdout.append(paper_id)
        screening_holdout = {
            "run_id": holdout_run["id"], "expected": len(holdout_labels), "completed": len(predictions),
            "model_digest": holdout_run["model_digest"], "prompt_hash": holdout_run["prompt_hash"],
            "retain_recall": retained / relevant if relevant else None,
            "retain_precision": retained / retrieved if retrieved else None,
            "false_exclusions": [paper_id for paper_id, row in predictions.items()
                                 if holdout_labels[paper_id] == "INCLUDE" and row["label"] == "EXCLUDE"],
            "invalid_outputs": invalid_holdout,
        }
    replay = _replay_active_learning(manifest, content, int(config.get("reading_budget", 20)))
    metrics = {
        "retain_recall": screening_holdout.get("retain_recall"),
        "retain_precision": screening_holdout.get("retain_precision"),
        "recall_at_k": sum(recall_values) / len(recall_values) if recall_values else None,
        "hybrid_recall_at_k": sum(recall_before) / len(recall_before) if recall_before else None,
        "lexical_recall_at_k": sum(recall_lexical) / len(recall_lexical) if recall_lexical else None,
        "semantic_recall_at_k": sum(recall_semantic) / len(recall_semantic) if recall_semantic else None,
        "mrr_before": sum(ranks_before) / len(ranks_before) if ranks_before else None,
        "mrr_after": sum(ranks_after) / len(ranks_after) if ranks_after else None,
        "extraction_accuracy": correct / measured_cells if measured_cells else None,
        "approved_extraction_accuracy": approved_correct / measured_cells if measured_cells else None,
        "claim_support": supported / len(assessments) if assessments else None,
        "active_recall_at_budget": (replay["active_found"] / replay["relevant_total"]
                                    if replay.get("relevant_total") else None),
        "wss_95": replay.get("wss_95"),
        "atd": replay.get("atd"),
        "al_loss": replay.get("loss"),
    }
    denominators = {"retrieval_queries": len(recall_values), "reranked_queries": len(ranks_after),
                    "hybrid_queries": len(recall_before),
                    "lexical_queries": len(recall_lexical), "semantic_queries": len(recall_semantic),
                    "extraction_cells": measured_cells,
                    "missing_extraction_proposals": missing_proposals,
                    "cells_without_completed_extraction": missing_runs,
                    "claims_assessed": len(assessments), "claims_total": claim_total,
                    "pilot_references": pilot.get("references", 0)}
    denominators["screening_holdout_expected"] = screening_holdout.get("expected", len(holdout_labels))
    denominators["screening_holdout_completed"] = screening_holdout.get("completed", 0)
    thresholds = config.get("thresholds") or {}
    incomplete = any(value is None for name, value in metrics.items() if name in thresholds)
    required_metrics = {"retain_recall", "retain_precision", "recall_at_k", "mrr_after",
                        "extraction_accuracy", "claim_support", "active_recall_at_budget"}
    incomplete = (incomplete or not required_metrics.issubset(thresholds)
                  or any(metrics[name] is None for name in required_metrics)
                  or len(assessments) < claim_total or len(recall_values) < len(queries)
                  or len(recall_before) < len(queries) or len(ranks_after) < len(queries)
                  or missing_runs > 0
                  or screening_holdout.get("completed", 0) < len(holdout_labels)
                  or bool(pilot.get("holdout_overlap"))
                  or pilot.get("completed", 0) < pilot.get("references", 0)
                  or pilot.get("references", 0) < content["protocol"]["content"].get("pilot", {}).get("min_reference", 1))
    verdict = "unmeasured" if incomplete else (
        "passed" if all(metrics[name] >= threshold for name, threshold in thresholds.items()
                        if name in metrics) else "failed"
    )
    if any(name not in metrics for name in thresholds):
        verdict = "unmeasured"
    invalid_rag_claims = sum(json.loads(run["result"]).get("invalid_claims", 0) for run in runs)
    invalid_rag_limit = config.get("max_invalid_rag_outputs")
    if invalid_rag_claims and invalid_rag_limit is None and verdict != "failed":
        verdict = "unmeasured"
    elif invalid_rag_limit is not None and invalid_rag_claims > invalid_rag_limit and verdict != "unmeasured":
        verdict = "failed"
    invalid_screening = len(screening_holdout.get("invalid_outputs", []))
    screening_limit = config.get("max_invalid_screening_outputs")
    if invalid_screening and screening_limit is None and verdict != "failed":
        verdict = "unmeasured"
    elif screening_limit is not None and invalid_screening > screening_limit and verdict != "unmeasured":
        verdict = "failed"
    pilot_rules = content["protocol"]["content"].get("pilot", {})
    if verdict != "unmeasured" and (
        len(pilot.get("false_exclusions", [])) > int(pilot_rules.get("max_false_exclusions", 0))
        or pilot.get("invalid_outputs", 0) > int(pilot_rules.get("max_invalid_outputs", 0))
    ):
        verdict = "failed"
    report = {"dataset_kind": manifest["dataset_kind"], "metrics": metrics, "denominators": denominators,
              "pilot": pilot, "screening_holdout": screening_holdout,
              "examples": examples, "thresholds": thresholds, "verdict": verdict,
              "quality_scope": "real_reference" if manifest["dataset_kind"] == "real" else "synthetic_only",
              "reference_stale": reference_stale,
              "active_learning": replay,
              "invalid_rag_claims": invalid_rag_claims,
              "reference_sha256": reference["sha256"], "snapshot_sha256": snapshot["sha256"],
              "protocol_sha256": content["protocol"].get("hash"),
              "models": sorted({run["model_digest"] for run in runs}),
              "embedding_models": sorted({value for run in runs
                                          if (value := json.loads(run["result"]).get("retrieval", {}).get("model_digest"))}),
              "prompts": sorted({run["prompt_hash"] for run in runs}),
              "extraction_models": sorted({run["model_digest"] for run in latest_runs.values()}),
              "extraction_selection": "first proposal per field from latest run created after the reference set",
              "extraction_comparison": "exact string after trimming leading and trailing whitespace",
              "retrieval_scope": "all indexed passages from current official library documents in each source snapshot",
              "retrieval_run_ids": [run["id"] for run in retrieval_runs.values()],
              "retrieval_models": sorted({run["model_digest"] for run in retrieval_runs.values()}),
              "retrieval_embedding_models": sorted({value for result in retrieval_results.values()
                                                    if (value := result.get("retrieval", {}).get("model_digest"))}),
              "retrieval_runtimes": sorted({run["runtime"] for run in retrieval_runs.values()}),
              "runtimes": sorted({run.get("runtime") for run in runs if run.get("runtime")})}
    with db.connection:
        db.connection.execute(
            "INSERT INTO ai_evaluation_reports VALUES (?,?,?,?,?)",
            (str(uuid4()), snapshot_id, eval_set_id, json.dumps(report, ensure_ascii=False),
             datetime.now(timezone.utc).isoformat()),
        )
    return report
