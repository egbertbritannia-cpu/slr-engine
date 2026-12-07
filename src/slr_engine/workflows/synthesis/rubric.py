"""Risk-of-bias and research quality rubric frameworks with stoplight summary."""

from __future__ import annotations

from datetime import datetime, timezone
import html
import json
import math
from uuid import uuid4

from slr_engine.workflows.protocol import get_protocol, require_frozen
from slr_engine.workflows.synthesis.synthesis import validate_evidence

QUESTIONS = {
    "design": "Nêu rõ thiết kế, các phép so sánh và số lần chạy?",
    "dataset": "Nêu rõ dataset và cỡ mẫu?",
    "baseline": "Có baseline hoặc đối chứng?",
    "metric": "Metric có định nghĩa và cách đo?",
}

RUBRIC_FRAMEWORKS: dict[str, dict] = {
    "SWT302_4ITEM": {
        "id": "SWT302_4ITEM",
        "label": "SWT302 W7 (4-item)",
        "kind": "binary_rating",
        "domains": dict(QUESTIONS),
        "options": ("YES", "NO"),
    },
    "ROB2": {
        "id": "ROB2",
        "label": "Cochrane RoB 2",
        "kind": "domain_rating",
        "domains": {
            "D1_randomization": "Domain 1: Randomization process",
            "D2_deviations": "Domain 2: Deviations from intended interventions",
            "D3_missing_data": "Domain 3: Missing outcome data",
            "D4_measurement": "Domain 4: Measurement of the outcome",
            "D5_selection": "Domain 5: Selection of the reported result",
        },
        "options": ("LOW", "SOME_CONCERNS", "HIGH"),
    },
    "ROBINS_I": {
        "id": "ROBINS_I",
        "label": "ROBINS-I",
        "kind": "domain_rating",
        "domains": {
            "D1_confounding": "Domain 1: Confounding",
            "D2_selection": "Domain 2: Selection of participants",
            "D3_classification": "Domain 3: Classification of interventions",
            "D4_deviations": "Domain 4: Deviations from intended interventions",
            "D5_missing_data": "Domain 5: Missing data",
            "D6_measurement": "Domain 6: Measurement of outcomes",
            "D7_selection_reported": "Domain 7: Selection of the reported result",
        },
        "options": ("LOW", "MODERATE", "SERIOUS", "CRITICAL"),
    },
    "NOS": {
        "id": "NOS",
        "label": "Newcastle-Ottawa Scale (NOS)",
        "kind": "star_scale",
        "domains": {
            "selection": "Selection (0-4 stars)",
            "comparability": "Comparability (0-2 stars)",
            "outcome_exposure": "Outcome / Exposure (0-3 stars)",
        },
        "max_stars": {
            "selection": 4,
            "comparability": 2,
            "outcome_exposure": 3,
        },
        "total_max_stars": 9,
    },
    "JBI": {
        "id": "JBI",
        "label": "JBI Critical Appraisal (8-item)",
        "kind": "checklist",
        "domains": {
            "Q1_inclusion_criteria": "Q1: Inclusion criteria clearly defined",
            "Q2_subjects_setting": "Q2: Subjects and setting described in detail",
            "Q3_exposure_measurement": "Q3: Exposure measured validly and reliably",
            "Q4_standard_criteria": "Q4: Objective standard criteria for condition",
            "Q5_confounding_identified": "Q5: Confounding factors identified",
            "Q6_confounding_strategies": "Q6: Strategies for confounding stated",
            "Q7_outcome_measurement": "Q7: Outcomes measured validly and reliably",
            "Q8_statistical_analysis": "Q8: Appropriate statistical analysis used",
        },
        "options": ("YES", "NO", "UNCLEAR", "N/A"),
    },
    "CUSTOM_CUTOFF": {
        "id": "CUSTOM_CUTOFF",
        "label": "Custom Weighted QA Cutoff",
        "kind": "weighted_cutoff",
        "domains": {},
        "options": ("YES", "PARTIAL", "NO", "N/A"),
    },
}

_ROB2_RANK = {"LOW": 0, "SOME_CONCERNS": 1, "HIGH": 2}
_ROBINS_RANK = {"LOW": 0, "MODERATE": 1, "SERIOUS": 2, "CRITICAL": 3}


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _parse_custom_cutoff_config(protocol_content: dict) -> tuple[dict[str, float], dict[str, str], float | None, float | None]:
    raw = protocol_content.get("rubric_weights")
    if not isinstance(raw, dict) or not raw:
        raise ValueError("Protocol cần cấu hình rubric_weights hợp lệ cho CUSTOM_CUTOFF.")
    cutoff = protocol_content.get("rubric_cutoff")
    cutoff_ratio = protocol_content.get("rubric_cutoff_ratio")
    if "weights" in raw and isinstance(raw["weights"], dict):
        weights_map = raw["weights"]
        if "cutoff" in raw:
            cutoff = raw["cutoff"]
        if "cutoff_ratio" in raw:
            cutoff_ratio = raw["cutoff_ratio"]
    else:
        weights_map = raw
    if not isinstance(weights_map, dict) or not weights_map:
        raise ValueError("Protocol cần cấu hình rubric_weights hợp lệ cho CUSTOM_CUTOFF.")
    weights: dict[str, float] = {}
    labels: dict[str, str] = {}
    for key, spec in weights_map.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Tên tiêu chí trong rubric_weights không hợp lệ.")
        name = key.strip()
        if isinstance(spec, dict):
            w_val = spec.get("weight")
            labels[name] = str(spec.get("label") or name)
        else:
            w_val = spec
            labels[name] = name
        if isinstance(w_val, bool) or not isinstance(w_val, (int, float)) or not math.isfinite(float(w_val)) or float(w_val) <= 0:
            raise ValueError(f"Trọng số tiêu chí {name} phải là số dương.")
        weights[name] = float(w_val)
    parsed_cutoff: float | None = None
    if cutoff is not None:
        if isinstance(cutoff, bool) or not isinstance(cutoff, (int, float)) or not math.isfinite(float(cutoff)) or float(cutoff) < 0:
            raise ValueError("Ngưỡng điểm rubric_cutoff không hợp lệ.")
        parsed_cutoff = float(cutoff)
    parsed_ratio: float | None = None
    if cutoff_ratio is not None:
        if isinstance(cutoff_ratio, bool) or not isinstance(cutoff_ratio, (int, float)) or not 0 <= float(cutoff_ratio) <= 1:
            raise ValueError("Ngưỡng tỷ lệ rubric_cutoff_ratio phải nằm trong [0, 1].")
        parsed_ratio = float(cutoff_ratio)
    return weights, labels, parsed_cutoff, parsed_ratio


def _validate_evidence_list(sources: object, domain_key: str) -> list[str]:
    if not isinstance(sources, list) or not sources or not all(isinstance(v, str) and v.strip() for v in sources):
        raise ValueError(f"Domain {domain_key} cần ít nhất một bằng chứng hỗ trợ.")
    return [v.strip() for v in sources]


def _normalize_judgment_entry(
    framework: str,
    domain_key: str,
    entry: object,
    *,
    custom_weights: dict[str, float] | None = None,
) -> dict:
    if not isinstance(entry, dict):
        raise ValueError(f"Đánh giá domain {domain_key} phải là object.")
    sources = _validate_evidence_list(entry.get("evidence_ids"), domain_key)
    normalized: dict = {"evidence_ids": sources}
    if isinstance(entry.get("rationale"), str) and entry["rationale"].strip():
        normalized["rationale"] = entry["rationale"].strip()
    if isinstance(entry.get("quote"), str) and entry["quote"].strip():
        normalized["quote"] = entry["quote"].strip()

    if framework in ("ROB2", "ROBINS_I", "JBI"):
        allowed = RUBRIC_FRAMEWORKS[framework]["options"]
        raw_val = entry.get("judgment") if "judgment" in entry else entry.get("answer")
        if not isinstance(raw_val, str) or raw_val.strip().upper() not in allowed:
            raise ValueError(f"Domain {domain_key} cần giá trị thuộc {allowed}.")
        normalized["judgment"] = raw_val.strip().upper()
    elif framework == "NOS":
        max_stars = RUBRIC_FRAMEWORKS["NOS"]["max_stars"][domain_key]
        raw_stars = (
            entry.get("stars")
            if "stars" in entry
            else entry.get("score")
            if "score" in entry
            else entry.get("judgment")
        )
        if isinstance(raw_stars, str) and raw_stars.strip().isdigit():
            stars = int(raw_stars.strip())
        elif isinstance(raw_stars, int) and not isinstance(raw_stars, bool):
            stars = raw_stars
        else:
            raise ValueError(f"Domain {domain_key} của NOS cần số sao nguyên (0..{max_stars}).")
        if not 0 <= stars <= max_stars:
            raise ValueError(f"Domain {domain_key} của NOS phải nằm trong 0..{max_stars}.")
        normalized["stars"] = stars
        normalized["judgment"] = stars
    elif framework == "CUSTOM_CUTOFF":
        assert custom_weights is not None
        weight = custom_weights[domain_key]
        if "score" in entry and entry["score"] is not None:
            raw_score = entry["score"]
            if isinstance(raw_score, bool) or not isinstance(raw_score, (int, float)) or not math.isfinite(float(raw_score)):
                raise ValueError(f"Domain {domain_key} cần điểm số hợp lệ.")
            score_val = float(raw_score)
            if not 0 <= score_val <= weight:
                raise ValueError(f"Điểm của {domain_key} phải nằm trong [0, {weight}].")
            normalized["score"] = score_val
            if score_val >= weight:
                normalized["judgment"] = "YES"
            elif score_val > 0:
                normalized["judgment"] = "PARTIAL"
            else:
                normalized["judgment"] = "NO"
        else:
            allowed = RUBRIC_FRAMEWORKS["CUSTOM_CUTOFF"]["options"]
            raw_val = entry.get("judgment") if "judgment" in entry else entry.get("answer")
            if not isinstance(raw_val, str) or raw_val.strip().upper() not in allowed:
                raise ValueError(f"Domain {domain_key} cần giá trị thuộc {allowed}.")
            choice = raw_val.strip().upper()
            normalized["judgment"] = choice
            if choice == "YES":
                normalized["score"] = weight
            elif choice == "PARTIAL":
                normalized["score"] = weight * 0.5
            elif choice == "NO":
                normalized["score"] = 0.0
            else:
                normalized["score"] = None
    return normalized


def _compute_overall(
    framework: str,
    judgments: dict,
    protocol_content: dict | None = None,
) -> dict:
    if framework == "SWT302_4ITEM":
        score = sum(1 for key in QUESTIONS if isinstance(judgments.get(key), dict) and judgments[key].get("answer") == "YES")
        overall = "Cao" if score >= 3 else "Vừa" if score == 2 else "Thấp"
        tier = "LOW" if overall == "Cao" else "SOME_CONCERNS" if overall == "Vừa" else "HIGH"
        return {"overall": overall, "overall_tier": tier, "score": score, "max_score": len(QUESTIONS)}

    if framework == "ROB2":
        vals = [str((judgments.get(k) or {}).get("judgment", "")).upper() for k in RUBRIC_FRAMEWORKS["ROB2"]["domains"]]
        worst = max(vals, key=lambda v: _ROB2_RANK.get(v, 1), default="SOME_CONCERNS")
        if worst not in _ROB2_RANK:
            worst = "SOME_CONCERNS"
        return {"overall": worst, "overall_tier": worst}

    if framework == "ROBINS_I":
        vals = [str((judgments.get(k) or {}).get("judgment", "")).upper() for k in RUBRIC_FRAMEWORKS["ROBINS_I"]["domains"]]
        worst = max(vals, key=lambda v: _ROBINS_RANK.get(v, 1), default="MODERATE")
        if worst not in _ROBINS_RANK:
            worst = "MODERATE"
        tier = "LOW" if worst == "LOW" else "SOME_CONCERNS" if worst == "MODERATE" else "HIGH"
        return {"overall": worst, "overall_tier": tier}

    if framework == "NOS":
        total = 0
        for dom in RUBRIC_FRAMEWORKS["NOS"]["domains"]:
            entry = judgments.get(dom) or {}
            stars = entry.get("stars") if "stars" in entry else entry.get("judgment", 0)
            try:
                total += int(stars)
            except (TypeError, ValueError):
                pass
        if total >= 7:
            overall, tier = "HIGH_QUALITY", "LOW"
        elif total >= 4:
            overall, tier = "MODERATE_QUALITY", "SOME_CONCERNS"
        else:
            overall, tier = "LOW_QUALITY", "HIGH"
        return {"overall": overall, "overall_tier": tier, "total_stars": total, "max_stars": 9}

    if framework == "JBI":
        applicable = [
            str((judgments.get(k) or {}).get("judgment", "")).upper()
            for k in RUBRIC_FRAMEWORKS["JBI"]["domains"]
        ]
        non_na = [v for v in applicable if v in ("YES", "NO", "UNCLEAR")]
        if not non_na:
            return {"overall": "UNCLEAR", "overall_tier": "SOME_CONCERNS", "yes_count": 0, "applicable_count": 0}
        yes_count = non_na.count("YES")
        ratio = yes_count / len(non_na)
        if ratio >= 0.75:
            overall, tier = "LOW", "LOW"
        elif ratio >= 0.50:
            overall, tier = "MODERATE", "SOME_CONCERNS"
        else:
            overall, tier = "HIGH", "HIGH"
        return {"overall": overall, "overall_tier": tier, "yes_count": yes_count, "applicable_count": len(non_na)}

    if framework == "CUSTOM_CUTOFF":
        weights: dict[str, float] = {}
        cutoff: float | None = None
        cutoff_ratio: float | None = None
        if protocol_content and protocol_content.get("rubric_weights"):
            weights, _, cutoff, cutoff_ratio = _parse_custom_cutoff_config(protocol_content)
        else:
            for k, entry in judgments.items():
                if isinstance(entry, dict) and isinstance(entry.get("score"), (int, float)):
                    weights[k] = float(entry["score"])
        earned = 0.0
        max_score = 0.0
        for k, weight in weights.items():
            entry = judgments.get(k) or {}
            choice = str(entry.get("judgment", "")).upper()
            if choice == "N/A":
                continue
            max_score += weight
            if entry.get("score") is not None:
                earned += float(entry["score"])
            elif choice == "YES":
                earned += weight
            elif choice == "PARTIAL":
                earned += weight * 0.5
        if max_score <= 0:
            passed = False
        elif cutoff_ratio is not None:
            passed = (earned / max_score) >= cutoff_ratio
        elif cutoff is not None:
            passed = earned >= cutoff
        else:
            passed = (earned / max_score) >= 0.6
        return {
            "overall": "PASS" if passed else "FAIL",
            "overall_tier": "LOW" if passed else "HIGH",
            "weighted_score": round(earned, 6),
            "max_score": round(max_score, 6),
            "cutoff": cutoff,
            "passed": passed,
        }

    return {"overall": "UNKNOWN", "overall_tier": "SOME_CONCERNS"}


def _domain_tier_and_symbol(framework: str, domain_key: str, entry: dict) -> tuple[str, str]:
    if framework == "SWT302_4ITEM":
        ans = str(entry.get("answer", "")).upper()
        return ("LOW", "+") if ans == "YES" else ("HIGH", "-")
    if framework == "ROB2":
        val = str(entry.get("judgment", "")).upper()
        if val == "LOW":
            return "LOW", "+"
        if val == "SOME_CONCERNS":
            return "SOME_CONCERNS", "!"
        return "HIGH", "-"
    if framework == "ROBINS_I":
        val = str(entry.get("judgment", "")).upper()
        if val == "LOW":
            return "LOW", "+"
        if val == "MODERATE":
            return "SOME_CONCERNS", "!"
        return "HIGH", "-"
    if framework == "NOS":
        max_stars = RUBRIC_FRAMEWORKS["NOS"]["max_stars"].get(domain_key, 3)
        stars = int(entry.get("stars") if "stars" in entry else entry.get("judgment", 0))
        ratio = stars / max_stars if max_stars > 0 else 0.0
        if ratio >= 0.66:
            return "LOW", "+"
        if ratio >= 0.34:
            return "SOME_CONCERNS", "!"
        return "HIGH", "-"
    if framework == "JBI":
        val = str(entry.get("judgment", "")).upper()
        if val == "YES":
            return "LOW", "+"
        if val in ("UNCLEAR", "N/A"):
            return "SOME_CONCERNS", "!"
        return "HIGH", "-"
    if framework == "CUSTOM_CUTOFF":
        val = str(entry.get("judgment", "")).upper()
        if val == "YES":
            return "LOW", "+"
        if val in ("PARTIAL", "N/A"):
            return "SOME_CONCERNS", "!"
        return "HIGH", "-"
    return "SOME_CONCERNS", "!"


def save_rubric(
    db,
    project_id: str,
    revision: str,
    paper_id: str,
    evidence_id: str | None,
    answers: dict | None,
    reviewer: str,
    *,
    framework: str = "SWT302_4ITEM",
    domain_judgments: dict | None = None,
) -> str:
    protocol = require_frozen(db, revision)
    if protocol["project_id"] != project_id or not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Cần protocol và reviewer hợp lệ.")
    if framework not in RUBRIC_FRAMEWORKS:
        raise ValueError(f"Khung đánh giá không hợp lệ: {framework}")
    profile = protocol["content"].get("profile")
    if profile == "SWT302 W7" and framework != "SWT302_4ITEM":
        raise ValueError("Protocol SWT302 W7 chỉ hỗ trợ rubric SWT302_4ITEM.")

    if framework == "SWT302_4ITEM":
        if not isinstance(evidence_id, str) or not evidence_id.strip():
            raise ValueError("Cần chọn ô Tin cậy cho rubric SWT302_4ITEM.")
        if not isinstance(answers, dict) or set(answers) != set(QUESTIONS):
            raise ValueError("Cần trả lời cả bốn câu rubric.")
        source_ids: list[str] = []
        score = 0
        for key in QUESTIONS:
            answer = answers[key]
            if not isinstance(answer, dict) or answer.get("answer") not in ("YES", "NO"):
                raise ValueError("Mỗi câu phải có trả lời YES hoặc NO.")
            sources = answer.get("evidence_ids", [])
            if not isinstance(sources, list) or not all(isinstance(value, str) for value in sources):
                raise ValueError("Danh sách nguồn rubric không hợp lệ.")
            if answer["answer"] == "YES":
                if not sources:
                    raise ValueError("Câu trả lời YES cần bằng chứng hỗ trợ.")
                score += 1
            source_ids.extend(sources)
        if evidence_id in source_ids:
            raise ValueError("Ô Tin cậy không thể tự làm bằng chứng cho rubric.")
        validate_evidence(db, project_id, revision, source_ids + [evidence_id])
        source_rows = db.connection.execute(
            "SELECT id,paper_id,field,value FROM evidence_values WHERE id=?", (evidence_id,)
        ).fetchone()
        rating = "Cao" if score >= 3 else "Vừa" if score == 2 else "Thấp"
        if not source_rows or source_rows[1] != paper_id or source_rows[2] != "Tin cậy" or source_rows[3].strip().casefold() != rating.casefold():
            raise ValueError(f"Cần ô Tin cậy hiện tại với giá trị {rating}.")
        for source_id in source_ids:
            source = db.connection.execute("SELECT paper_id FROM evidence_values WHERE id=?", (source_id,)).fetchone()
            if not source or source[0] != paper_id:
                raise ValueError("Bằng chứng rubric phải thuộc cùng paper.")
        stored_evidence_id = evidence_id
        stored_answers = json.dumps(answers, ensure_ascii=False)
        stored_domain_judgments = (
            json.dumps(domain_judgments, ensure_ascii=False) if domain_judgments is not None else None
        )
    else:
        raw_judgments = domain_judgments if domain_judgments is not None else answers
        if not isinstance(raw_judgments, dict) or not raw_judgments:
            raise ValueError("Cần đánh giá đầy đủ các domain cho khung rubric.")
        custom_weights: dict[str, float] | None = None
        if framework == "CUSTOM_CUTOFF":
            custom_weights, _, _, _ = _parse_custom_cutoff_config(protocol["content"])
            expected_domains = list(custom_weights)
        else:
            expected_domains = list(RUBRIC_FRAMEWORKS[framework]["domains"])
        if set(raw_judgments) != set(expected_domains):
            raise ValueError(f"Cần đánh giá đủ các domain của {framework}: {', '.join(expected_domains)}.")

        normalized_domains: dict[str, dict] = {}
        source_ids = []
        for dom in expected_domains:
            norm = _normalize_judgment_entry(
                framework,
                dom,
                raw_judgments[dom],
                custom_weights=custom_weights,
            )
            normalized_domains[dom] = norm
            source_ids.extend(norm["evidence_ids"])

        explicit_eid = evidence_id.strip() if isinstance(evidence_id, str) and evidence_id.strip() else None
        validate_ids = list(dict.fromkeys(source_ids + ([explicit_eid] if explicit_eid else [])))
        validate_evidence(db, project_id, revision, validate_ids)

        evidence_meta: dict[str, tuple[str, str, str]] = {}
        for eid in validate_ids:
            row = db.connection.execute(
                "SELECT paper_id,value,quote FROM evidence_values WHERE id=?", (eid,)
            ).fetchone()
            if not row or row[0] != paper_id:
                raise ValueError("Bằng chứng rubric phải thuộc cùng paper.")
            evidence_meta[eid] = (row[0], row[1] or "", row[2] or "")

        for dom, norm in normalized_domains.items():
            for eid in norm["evidence_ids"]:
                _, val, quote_text = evidence_meta[eid]
                if val.strip().upper() == "N/A" or not quote_text.strip():
                    raise ValueError(f"Domain {dom} cần bằng chứng có đoạn dẫn nguyên văn (không dùng N/A).")
            if "quote" in norm:
                if not any(norm["quote"] in evidence_meta[eid][2] for eid in norm["evidence_ids"]):
                    raise ValueError(f"Đoạn dẫn của domain {dom} không khớp bằng chứng đã duyệt.")

        stored_evidence_id = explicit_eid if explicit_eid is not None else source_ids[0]
        stored_answers = json.dumps(normalized_domains, ensure_ascii=False)
        stored_domain_judgments = json.dumps(normalized_domains, ensure_ascii=False)

    rubric_id = str(uuid4())
    with db.connection:
        db.connection.execute(
            "INSERT INTO rubric_assessments (id,project_id,protocol_id,paper_id,evidence_id,answers,reviewer,created_at,framework,domain_judgments) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                rubric_id,
                project_id,
                revision,
                paper_id,
                stored_evidence_id,
                stored_answers,
                reviewer.strip(),
                datetime.now(timezone.utc).isoformat(),
                framework,
                stored_domain_judgments,
            ),
        )
    return rubric_id


def list_rubrics(db, project_id: str, revision: str) -> list[dict]:
    protocol = get_protocol(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    rows = db.connection.execute(
        "SELECT id,project_id,protocol_id,paper_id,evidence_id,answers,reviewer,created_at,framework,domain_judgments "
        "FROM rubric_assessments WHERE project_id=? AND protocol_id=? ORDER BY rowid",
        (project_id, revision),
    ).fetchall()
    result: list[dict] = []
    for row in rows:
        framework = row[8] or "SWT302_4ITEM"
        answers = json.loads(row[5]) if row[5] else {}
        domain_judgments = json.loads(row[9]) if row[9] is not None else None
        effective = domain_judgments if domain_judgments is not None else answers
        overall_info = _compute_overall(framework, effective, protocol["content"])
        result.append({
            "id": row[0],
            "project_id": row[1],
            "protocol_id": row[2],
            "paper_id": row[3],
            "evidence_id": row[4],
            "answers": answers,
            "reviewer": row[6],
            "created_at": row[7],
            "framework": framework,
            "domain_judgments": domain_judgments,
            "overall": overall_info["overall"],
            "overall_tier": overall_info["overall_tier"],
        })
    return result


def rob_stoplight_summary_from_content(content: dict) -> list[dict]:
    protocol_content = ((content.get("protocol") or {}).get("content")) or {}
    papers = {paper["id"]: paper for paper in content.get("papers", [])}
    latest_by_paper: dict[str, dict] = {}
    for row in content.get("rubrics", []):
        latest_by_paper[row["paper_id"]] = row

    summary: list[dict] = []
    for paper_id, row in latest_by_paper.items():
        framework = row.get("framework") or "SWT302_4ITEM"
        raw_answers = row.get("answers")
        answers = json.loads(raw_answers) if isinstance(raw_answers, str) else (raw_answers or {})
        raw_dj = row.get("domain_judgments")
        domain_judgments = (
            json.loads(raw_dj) if isinstance(raw_dj, str) else raw_dj
        )
        effective = domain_judgments if isinstance(domain_judgments, dict) else answers
        overall_info = _compute_overall(framework, effective, protocol_content)
        domains_display: dict[str, object] = {}
        domain_tiers: dict[str, str] = {}
        domain_symbols: dict[str, str] = {}
        for dom, entry in effective.items():
            if not isinstance(entry, dict):
                continue
            tier, sym = _domain_tier_and_symbol(framework, dom, entry)
            domain_tiers[dom] = tier
            domain_symbols[dom] = sym
            if framework == "SWT302_4ITEM":
                domains_display[dom] = entry.get("answer", "")
            elif framework == "NOS":
                domains_display[dom] = entry.get("stars", entry.get("judgment", 0))
            else:
                domains_display[dom] = entry.get("judgment", "")
        paper = papers.get(paper_id, {})
        item = {
            "rubric_id": row["id"],
            "paper_id": paper_id,
            "title": paper.get("title", paper_id),
            "framework": framework,
            "domains": domains_display,
            "domain_tiers": domain_tiers,
            "domain_symbols": domain_symbols,
            "overall": overall_info["overall"],
            "overall_tier": overall_info["overall_tier"],
            "reviewer": row.get("reviewer", ""),
            "created_at": row.get("created_at", ""),
        }
        for extra_key in ("total_stars", "max_stars", "weighted_score", "max_score", "cutoff", "passed", "yes_count", "applicable_count", "score"):
            if extra_key in overall_info:
                item[extra_key] = overall_info[extra_key]
        summary.append(item)
    return summary


def rob_stoplight_summary(db, project_id: str, revision: str) -> list[dict]:
    protocol = get_protocol(db, revision)
    if protocol["project_id"] != project_id:
        raise ValueError("Protocol không thuộc dự án.")
    papers = db.connection.execute(
        "SELECT id,title FROM papers WHERE project_id=?", (project_id,)
    ).fetchall()
    rubric_rows = db.connection.execute(
        "SELECT id,project_id,protocol_id,paper_id,evidence_id,answers,reviewer,created_at,framework,domain_judgments "
        "FROM rubric_assessments WHERE project_id=? AND protocol_id=? ORDER BY rowid",
        (project_id, revision),
    ).fetchall()
    rubric_dicts = [
        dict(zip(
            ("id", "project_id", "protocol_id", "paper_id", "evidence_id", "answers", "reviewer", "created_at", "framework", "domain_judgments"),
            row,
        ))
        for row in rubric_rows
    ]
    return rob_stoplight_summary_from_content({
        "protocol": protocol,
        "papers": [{"id": pid, "title": title} for pid, title in papers],
        "rubrics": rubric_dicts,
    })


def _stoplight_badge(cx: int, cy: int, tier: str, symbol: str, label: str = "") -> str:
    if tier == "LOW":
        fill, stroke, text_fill = "#ffffff", "#000000", "#000000"
    elif tier == "SOME_CONCERNS":
        fill, stroke, text_fill = "#dcdcdc", "#000000", "#000000"
    else:
        fill, stroke, text_fill = "#000000", "#000000", "#ffffff"
    parts = [
        f'<circle cx="{cx}" cy="{cy}" r="11" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
        (
            f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="12" font-weight="bold" fill="{text_fill}">'
            f"{_esc(symbol)}</text>"
        ),
    ]
    if label:
        parts.append(
            f'<text x="{cx}" y="{cy + 22}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="9" fill="#000000">'
            f"{_esc(label)}</text>"
        )
    return "\n".join(parts)


def render_stoplight_svg(rows: list[dict], framework: str) -> str:
    """Render a deterministic, XML-escaped Classic Mac monochrome RoB stoplight SVG."""
    fw_upper = (framework or "SWT302_4ITEM").strip()
    filtered = [row for row in rows if not row.get("framework") or row.get("framework") == fw_upper]
    domain_keys: list[str] = []
    seen_domains: set[str] = set()
    if fw_upper in RUBRIC_FRAMEWORKS and RUBRIC_FRAMEWORKS[fw_upper]["domains"]:
        for key in RUBRIC_FRAMEWORKS[fw_upper]["domains"]:
            domain_keys.append(key)
            seen_domains.add(key)
    for row in filtered:
        for key in (row.get("domains") or {}):
            if key not in seen_domains:
                domain_keys.append(key)
                seen_domains.add(key)

    study_col_w = 240
    domain_col_w = 88
    overall_col_w = 110
    margin_x = 18
    col_count = len(domain_keys)
    width = max(560, margin_x * 2 + study_col_w + col_count * domain_col_w + overall_col_w)
    header_y = 62
    header_h = 34
    row_h = 44 if fw_upper == "NOS" else 36
    legend_h = 38
    body_h = max(row_h, len(filtered) * row_h)
    height = header_y + header_h + body_h + legend_h + 18

    fw_label = RUBRIC_FRAMEWORKS.get(fw_upper, {}).get("label", fw_upper)
    elements: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-label="Risk of Bias Stoplight ({_esc(fw_upper)})">'
        ),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        f'<rect x="{margin_x}" y="12" width="{width - margin_x * 2}" height="34" fill="#efefef" stroke="#000000" stroke-width="2"/>',
        (
            f'<text x="{width // 2}" y="34" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="14" font-weight="bold" fill="#000000">'
            f"Risk of Bias Stoplight: {_esc(fw_label)}</text>"
        ),
        f'<rect x="{margin_x}" y="{header_y}" width="{width - margin_x * 2}" height="{header_h}" fill="#dcdcdc" stroke="#000000" stroke-width="1.5"/>',
        (
            f'<text x="{margin_x + 10}" y="{header_y + 22}" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">'
            f"Study / Paper</text>"
        ),
    ]

    for idx, dom in enumerate(domain_keys):
        cx = margin_x + study_col_w + idx * domain_col_w + domain_col_w // 2
        short_dom = dom if len(dom) <= 13 else dom[:11] + ".."
        elements.append(
            f'<line x1="{margin_x + study_col_w + idx * domain_col_w}" y1="{header_y}" '
            f'x2="{margin_x + study_col_w + idx * domain_col_w}" y2="{header_y + header_h + body_h}" '
            f'stroke="#000000" stroke-width="1"/>'
        )
        elements.append(
            f'<text x="{cx}" y="{header_y + 22}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" font-weight="bold" fill="#000000">'
            f"{_esc(short_dom)}</text>"
        )

    overall_x = margin_x + study_col_w + col_count * domain_col_w
    elements.append(
        f'<line x1="{overall_x}" y1="{header_y}" x2="{overall_x}" y2="{header_y + header_h + body_h}" '
        f'stroke="#000000" stroke-width="1.5"/>'
    )
    elements.append(
        f'<text x="{overall_x + overall_col_w // 2}" y="{header_y + 22}" text-anchor="middle" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">'
        f"Overall</text>"
    )

    if not filtered:
        elements.append(
            f'<rect x="{margin_x}" y="{header_y + header_h}" width="{width - margin_x * 2}" height="{body_h}" '
            f'fill="#ffffff" stroke="#000000" stroke-width="1"/>'
        )
        elements.append(
            f'<text x="{width // 2}" y="{header_y + header_h + body_h // 2 + 4}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" fill="#000000">'
            f"No assessments recorded for {_esc(fw_upper)}.</text>"
        )
    else:
        for r_idx, row in enumerate(filtered):
            ry = header_y + header_h + r_idx * row_h
            bg = "#ffffff" if r_idx % 2 == 0 else "#f7f7f7"
            elements.append(
                f'<rect x="{margin_x}" y="{ry}" width="{width - margin_x * 2}" height="{row_h}" '
                f'fill="{bg}" stroke="#000000" stroke-width="1"/>'
            )
            title = str(row.get("title") or row.get("paper_id") or "")
            short_title = title if len(title) <= 34 else title[:31] + "..."
            elements.append(
                f'<text x="{margin_x + 10}" y="{ry + row_h // 2 + 4}" '
                f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">'
                f"{_esc(short_title)}</text>"
            )
            domains = row.get("domains") or {}
            tiers = row.get("domain_tiers") or {}
            symbols = row.get("domain_symbols") or {}
            cy = ry + (16 if fw_upper == "NOS" else row_h // 2)
            for idx, dom in enumerate(domain_keys):
                cx = margin_x + study_col_w + idx * domain_col_w + domain_col_w // 2
                raw_dom_val = domains.get(dom)
                if isinstance(raw_dom_val, dict):
                    entry_dict = raw_dom_val
                    dom_text = str(raw_dom_val.get("stars") if "stars" in raw_dom_val else raw_dom_val.get("judgment", ""))
                else:
                    entry_dict = {"judgment": raw_dom_val, "answer": raw_dom_val, "stars": raw_dom_val} if raw_dom_val is not None else {}
                    dom_text = "" if raw_dom_val is None else str(raw_dom_val)
                if dom in tiers and dom in symbols:
                    tier, sym = tiers[dom], symbols[dom]
                elif entry_dict:
                    tier, sym = _domain_tier_and_symbol(fw_upper, dom, entry_dict)
                else:
                    tier, sym = "SOME_CONCERNS", "!"
                sublabel = f"{dom_text}*" if fw_upper == "NOS" and dom_text else ""
                elements.append(_stoplight_badge(cx, cy, tier, sym, sublabel))

            overall_val = str(row.get("overall") or "UNKNOWN")
            overall_tier = row.get("overall_tier")
            if not overall_tier:
                up = overall_val.upper()
                if up in ("LOW", "PASS", "HIGH_QUALITY", "CAO"):
                    overall_tier = "LOW"
                elif up in ("SOME_CONCERNS", "MODERATE", "MODERATE_QUALITY", "UNCLEAR", "VỪA"):
                    overall_tier = "SOME_CONCERNS"
                else:
                    overall_tier = "HIGH"
            overall_sym = "+" if overall_tier == "LOW" else "!" if overall_tier == "SOME_CONCERNS" else "-"
            overall_cx = overall_x + overall_col_w // 2
            elements.append(_stoplight_badge(overall_cx, ry + row_h // 2 - 4, overall_tier, overall_sym))
            overall_sub = overall_val if len(overall_val) <= 14 else overall_val[:12] + ".."
            elements.append(
                f'<text x="{overall_cx}" y="{ry + row_h - 4}" text-anchor="middle" '
                f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="8" fill="#000000">'
                f"{_esc(overall_sub)}</text>"
            )

    legend_y = header_y + header_h + body_h + 22
    elements.append(_stoplight_badge(margin_x + 18, legend_y, "LOW", "+"))
    elements.append(
        f'<text x="{margin_x + 36}" y="{legend_y + 4}" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">Low Risk / Pass (+)</text>'
    )
    elements.append(_stoplight_badge(margin_x + 178, legend_y, "SOME_CONCERNS", "!"))
    elements.append(
        f'<text x="{margin_x + 196}" y="{legend_y + 4}" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">Some Concerns / Moderate (!)</text>'
    )
    elements.append(_stoplight_badge(margin_x + 382, legend_y, "HIGH", "-"))
    elements.append(
        f'<text x="{margin_x + 400}" y="{legend_y + 4}" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">High / Serious / Fail (-)</text>'
    )
    elements.append("</svg>")
    return "\n".join(elements) + "\n"
