"""Built-in quantitative meta-analysis and deterministic Forest/Funnel SVG plots."""

from __future__ import annotations

import html
import json
import math
from typing import Any

import numpy as np
from scipy import stats

from slr_engine.workflows.reporting.quality import current_evidence

_Z_975 = 1.959963984540054
_SUPPORTED_MEASURES = ("OR", "RR", "MD", "SMD")
_SUPPORTED_MODELS = ("fixed", "random")


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _as_finite_float(value: object, name: str) -> float:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"Trường '{name}' phải là số thực hữu hạn.")
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Trường '{name}' phải là số thực hữu hạn.") from exc
    if not math.isfinite(num):
        raise ValueError(f"Trường '{name}' phải là số thực hữu hạn.")
    return num


def compute_effect_size(measure: str, data: dict[str, Any]) -> tuple[float, float]:
    """Compute (effect, se) on the analysis scale (log-OR, log-RR, MD, or Hedges' g)."""
    if not isinstance(data, dict):
        raise ValueError("Dữ liệu nghiên cứu phải là dictionary.")
    m = (measure or "").strip().upper()
    if m not in _SUPPORTED_MEASURES:
        raise ValueError(f"Thước đo hiệu ứng không được hỗ trợ: {measure!r}.")

    if data.get("effect") is not None:
        effect = _as_finite_float(data["effect"], "effect")
        if data.get("se") is not None:
            se = _as_finite_float(data["se"], "se")
            if se <= 0.0:
                raise ValueError("Sai số chuẩn (se) phải > 0.")
            return effect, se
        if data.get("ci_low") is not None and data.get("ci_high") is not None:
            ci_low = _as_finite_float(data["ci_low"], "ci_low")
            ci_high = _as_finite_float(data["ci_high"], "ci_high")
            if ci_high <= ci_low:
                raise ValueError("ci_high phải lớn hơn ci_low.")
            if not (ci_low <= effect <= ci_high):
                raise ValueError("effect phải nằm trong khoảng [ci_low, ci_high].")
            se = (ci_high - ci_low) / (2.0 * _Z_975)
            if not math.isfinite(se) or se <= 0.0:
                raise ValueError("Sai số chuẩn suy ra từ CI phải > 0.")
            return effect, se
        raise ValueError("Dữ liệu 'effect' trực tiếp cần đi kèm 'se' hoặc ('ci_low', 'ci_high').")

    if m in ("OR", "RR"):
        required = ("a", "b", "c", "d")
        if not all(data.get(k) is not None for k in required):
            raise ValueError(f"Thước đo {m} cần đầy đủ bảng 2x2 (a, b, c, d) hoặc (effect, se).")
        a = _as_finite_float(data["a"], "a")
        b = _as_finite_float(data["b"], "b")
        c = _as_finite_float(data["c"], "c")
        d = _as_finite_float(data["d"], "d")
        if min(a, b, c, d) < 0.0:
            raise ValueError("Các ô bảng 2x2 (a, b, c, d) không được âm.")
        if a + b <= 0.0 or c + d <= 0.0:
            raise ValueError("Tổng mỗi nhóm (a+b và c+d) phải > 0.")
        if a == 0.0 or b == 0.0 or c == 0.0 or d == 0.0:
            a += 0.5
            b += 0.5
            c += 0.5
            d += 0.5
        if m == "OR":
            effect = math.log((a * d) / (b * c))
            se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
            return effect, se
        n1 = a + b
        n2 = c + d
        effect = math.log((a / n1) / (c / n2))
        se = math.sqrt(1.0 / a - 1.0 / n1 + 1.0 / c - 1.0 / n2)
        return effect, se

    required_cont = ("mean1", "sd1", "n1", "mean2", "sd2", "n2")
    if not all(data.get(k) is not None for k in required_cont):
        raise ValueError(f"Thước đo {m} cần (mean1, sd1, n1, mean2, sd2, n2) hoặc (effect, se).")
    mean1 = _as_finite_float(data["mean1"], "mean1")
    sd1 = _as_finite_float(data["sd1"], "sd1")
    n1 = _as_finite_float(data["n1"], "n1")
    mean2 = _as_finite_float(data["mean2"], "mean2")
    sd2 = _as_finite_float(data["sd2"], "sd2")
    n2 = _as_finite_float(data["n2"], "n2")
    if n1 <= 0.0 or n2 <= 0.0:
        raise ValueError("Cỡ mẫu n1 và n2 phải > 0.")
    if sd1 < 0.0 or sd2 < 0.0:
        raise ValueError("Độ lệch chuẩn sd1 và sd2 không được âm.")

    if m == "MD":
        var = (sd1 ** 2) / n1 + (sd2 ** 2) / n2
        if var <= 0.0:
            raise ValueError("Phương sai của MD phải > 0 (ít nhất một sd > 0).")
        return mean1 - mean2, math.sqrt(var)

    df = n1 + n2 - 2.0
    if df < 1.0:
        raise ValueError("SMD (Hedges' g) cần n1 + n2 >= 3 (df >= 1).")
    sd_pooled_sq = ((n1 - 1.0) * (sd1 ** 2) + (n2 - 1.0) * (sd2 ** 2)) / df
    if sd_pooled_sq <= 0.0:
        raise ValueError("Độ lệch chuẩn gộp cho SMD phải > 0.")
    sd_pooled = math.sqrt(sd_pooled_sq)
    cohen_d = (mean1 - mean2) / sd_pooled
    j_factor = 1.0 - 3.0 / (4.0 * df - 1.0)
    hedges_g = cohen_d * j_factor
    var_g = (n1 + n2) / (n1 * n2) + (hedges_g ** 2) / (2.0 * (n1 + n2))
    return hedges_g, math.sqrt(var_g)


def _summarize_model(weights: np.ndarray, effects: np.ndarray, z_crit: float) -> dict[str, float]:
    sum_w = float(np.sum(weights))
    pooled = float(np.sum(weights * effects) / sum_w)
    se = float(math.sqrt(1.0 / sum_w))
    z_val = float(pooled / se)
    p_val = float(2.0 * stats.norm.sf(abs(z_val)))
    return {
        "pooled_effect": pooled,
        "pooled_se": se,
        "ci_low": float(pooled - z_crit * se),
        "ci_high": float(pooled + z_crit * se),
        "z_value": z_val,
        "p_value": p_val,
    }


def run_meta_analysis(studies: list[dict], *, measure: str = "MD", model: str = "random") -> dict:
    """Run inverse-variance Fixed Effects and DerSimonian-Laird Random Effects meta-analysis."""
    m = (measure or "").strip().upper()
    if m not in _SUPPORTED_MEASURES:
        raise ValueError(f"Thước đo hiệu ứng không được hỗ trợ: {measure!r}.")
    mdl = (model or "").strip().lower()
    if mdl not in _SUPPORTED_MODELS:
        raise ValueError(f"Mô hình meta-analysis không hợp lệ: {model!r} (chọn 'fixed' hoặc 'random').")
    if not isinstance(studies, list) or len(studies) < 2:
        raise ValueError("Cần ít nhất 2 nghiên cứu hợp lệ để chạy meta-analysis.")

    parsed_studies: list[dict[str, Any]] = []
    for idx, raw in enumerate(studies):
        if not isinstance(raw, dict):
            raise ValueError(f"Nghiên cứu tại vị trí {idx} không hợp lệ.")
        study_measure = str(raw.get("measure") or m).strip().upper()
        if raw.get("effect") is not None and raw.get("se") is not None:
            effect = _as_finite_float(raw["effect"], "effect")
            se = _as_finite_float(raw["se"], "se")
            if se <= 0.0:
                raise ValueError("Sai số chuẩn (se) phải > 0.")
        else:
            effect, se = compute_effect_size(study_measure if study_measure in _SUPPORTED_MEASURES else m, raw)
        if not (math.isfinite(effect) and math.isfinite(se) and se > 0.0):
            raise ValueError(f"Hiệu ứng và sai số chuẩn của nghiên cứu {idx} phải hữu hạn và se > 0.")
        label = str(raw.get("label") or raw.get("title") or raw.get("paper_id") or f"Study {idx + 1}").strip()
        parsed_studies.append({
            "label": label or f"Study {idx + 1}",
            "paper_id": raw.get("paper_id"),
            "evidence_id": raw.get("evidence_id"),
            "effect": float(effect),
            "se": float(se),
            "vi": float(se ** 2),
        })

    k = len(parsed_studies)
    effects = np.array([item["effect"] for item in parsed_studies], dtype=float)
    ses = np.array([item["se"] for item in parsed_studies], dtype=float)
    vi = ses ** 2
    z_crit = float(stats.norm.ppf(0.975))

    w_fixed = 1.0 / vi
    fixed_summary = _summarize_model(w_fixed, effects, z_crit)
    theta_fixed = fixed_summary["pooled_effect"]

    q_stat = float(np.sum(w_fixed * ((effects - theta_fixed) ** 2)))
    df = k - 1
    p_q = float(stats.chi2.sf(q_stat, df))
    i2 = float(max(0.0, (q_stat - df) / q_stat) * 100.0) if q_stat > 0.0 else 0.0

    sum_w = float(np.sum(w_fixed))
    sum_w2 = float(np.sum(w_fixed ** 2))
    c_denom = sum_w - (sum_w2 / sum_w)
    tau2 = float(max(0.0, (q_stat - df) / c_denom)) if c_denom > 0.0 else 0.0

    w_random = 1.0 / (vi + tau2)
    random_summary = _summarize_model(w_random, effects, z_crit)

    active_summary = fixed_summary if mdl == "fixed" else random_summary
    active_weights = w_fixed if mdl == "fixed" else w_random
    sum_active_w = float(np.sum(active_weights))
    sum_fixed_w = float(np.sum(w_fixed))
    sum_random_w = float(np.sum(w_random))

    study_rows: list[dict[str, Any]] = []
    for idx, item in enumerate(parsed_studies):
        eff = item["effect"]
        se = item["se"]
        study_rows.append({
            **item,
            "ci_low": float(eff - z_crit * se),
            "ci_high": float(eff + z_crit * se),
            "weight": float(active_weights[idx]),
            "weight_pct": float(active_weights[idx] / sum_active_w * 100.0),
            "weight_fixed_pct": float(w_fixed[idx] / sum_fixed_w * 100.0),
            "weight_random_pct": float(w_random[idx] / sum_random_w * 100.0),
        })

    egger_intercept: float | None = None
    egger_p: float | None = None
    if k >= 3:
        precision = 1.0 / ses
        std_effect = effects / ses
        if float(np.ptp(precision)) > 0.0:
            reg = stats.linregress(precision, std_effect)
            if math.isfinite(float(reg.intercept)):
                egger_intercept = float(reg.intercept)
                stderr = float(reg.intercept_stderr)
                if math.isfinite(stderr) and stderr > 0.0:
                    t_val = egger_intercept / stderr
                    egger_p = float(2.0 * stats.t.sf(abs(t_val), df=k - 2))
                elif stderr == 0.0:
                    egger_p = 1.0 if abs(egger_intercept) < 1e-12 else 0.0

    result: dict[str, Any] = {
        "measure": m,
        "model": mdl,
        "k": k,
        "pooled_effect": active_summary["pooled_effect"],
        "pooled_se": active_summary["pooled_se"],
        "ci_low": active_summary["ci_low"],
        "ci_high": active_summary["ci_high"],
        "z_value": active_summary["z_value"],
        "p_value": active_summary["p_value"],
        "q": q_stat,
        "df": df,
        "p_q": p_q,
        "i2": i2,
        "tau2": tau2,
        "heterogeneity": {
            "Q": q_stat,
            "df": df,
            "p_q": p_q,
            "I2": i2,
            "tau2": tau2,
        },
        "fixed": fixed_summary,
        "random": random_summary,
        "egger_intercept": egger_intercept,
        "egger_p_value": egger_p,
        "studies": study_rows,
    }
    if m in ("OR", "RR"):
        for key_src, key_dst in (("pooled_effect", "pooled_ratio"), ("ci_low", "ratio_ci_low"), ("ci_high", "ratio_ci_high")):
            val = active_summary[key_src]
            result[key_dst] = float(math.exp(val)) if abs(val) < 700.0 else None
    return result


def _parse_structured_value(raw_value: str) -> dict[str, Any] | None:
    text = (raw_value or "").strip()
    if not text or text.upper() == "N/A":
        return None
    if text.startswith("{"):
        try:
            parsed = json.loads(text)
        except (ValueError, TypeError):
            return None
        if not isinstance(parsed, dict):
            return None
        return {str(k).strip().lower(): v for k, v in parsed.items() if isinstance(k, str)}

    sep = ";" if ";" in text else "," if "," in text else None
    if sep is None:
        return None
    parts = [part.strip() for part in text.split(sep) if part.strip()]
    if not parts or any("=" not in part for part in parts):
        return None
    parsed_kv: dict[str, Any] = {}
    for part in parts:
        key, val = part.split("=", 1)
        k_norm = key.strip().lower()
        v_str = val.strip()
        if not k_norm or not v_str:
            return None
        if k_norm in ("measure", "label"):
            parsed_kv[k_norm] = v_str
        else:
            try:
                parsed_kv[k_norm] = float(v_str)
            except ValueError:
                parsed_kv[k_norm] = v_str
    return parsed_kv


def _has_meta_fields(data: dict[str, Any]) -> bool:
    has_direct = data.get("effect") is not None and (
        data.get("se") is not None or (data.get("ci_low") is not None and data.get("ci_high") is not None)
    )
    has_2x2 = all(data.get(k) is not None for k in ("a", "b", "c", "d"))
    has_cont = all(data.get(k) is not None for k in ("mean1", "sd1", "n1", "mean2", "sd2", "n2"))
    return has_direct or has_2x2 or has_cont


def extract_verified_meta_inputs(content: dict, *, field_map: dict | None = None) -> list[dict]:
    """Extract parseable, human-verified numeric meta-analysis inputs from snapshot content."""
    if not isinstance(content, dict):
        return []
    protocol_content = ((content.get("protocol") or {}).get("content") or {})
    gates_cfg = protocol_content.get("quality_gates") or {}
    fmap = field_map or {}
    result_field = str(fmap.get("result_field") or gates_cfg.get("result_field") or "Kết quả")
    override_measure = fmap.get("measure")

    papers = {row["id"]: row for row in content.get("papers", []) if isinstance(row, dict) and row.get("id")}
    evidence = current_evidence(content)
    extracted: list[dict] = []

    for (paper_id, field), row in sorted(evidence.items(), key=lambda item: (item[0][0], item[0][1])):
        if field != result_field:
            continue
        if int(row.get("numeric_result_verified") or 0) != 1:
            continue
        parsed = _parse_structured_value(str(row.get("value") or ""))
        if not parsed or not _has_meta_fields(parsed):
            continue

        default_measure = "OR" if all(parsed.get(k) is not None for k in ("a", "b", "c", "d")) else "MD"
        study_measure = str(override_measure or parsed.get("measure") or default_measure).strip().upper()
        if study_measure not in _SUPPORTED_MEASURES:
            continue
        try:
            effect, se = compute_effect_size(study_measure, parsed)
        except ValueError:
            continue

        paper = papers.get(paper_id, {})
        label = str(parsed.get("label") or paper.get("title") or paper_id).strip() or paper_id
        entry: dict[str, Any] = {
            "paper_id": paper_id,
            "evidence_id": row["id"],
            "label": label,
            "measure": study_measure,
            "effect": float(effect),
            "se": float(se),
        }
        for raw_key in ("a", "b", "c", "d", "mean1", "sd1", "n1", "mean2", "sd2", "n2", "ci_low", "ci_high"):
            if parsed.get(raw_key) is not None:
                entry[raw_key] = parsed[raw_key]
        extracted.append(entry)
    return extracted


def _nice_ticks(x_min: float, x_max: float, count: int = 5) -> list[float]:
    if not (math.isfinite(x_min) and math.isfinite(x_max)) or x_max <= x_min:
        return [0.0]
    span = x_max - x_min
    step = span / max(1, count - 1)
    return [x_min + i * step for i in range(count)]


def render_forest_svg(analysis: dict, *, title: str = "Forest Plot") -> str:
    """Render a deterministic, XML-escaped Classic Mac monochrome Forest Plot SVG."""
    studies = analysis.get("studies") or []
    measure = str(analysis.get("measure") or "MD").upper()
    model = str(analysis.get("model") or "random").lower()
    pooled = float(analysis.get("pooled_effect", 0.0))
    pooled_lo = float(analysis.get("ci_low", pooled))
    pooled_hi = float(analysis.get("ci_high", pooled))
    het = analysis.get("heterogeneity") or {}
    q_val = float(het.get("Q", analysis.get("q", 0.0)))
    df_val = int(het.get("df", analysis.get("df", max(0, len(studies) - 1))))
    p_q = float(het.get("p_q", analysis.get("p_q", 1.0)))
    i2 = float(het.get("I2", analysis.get("i2", 0.0)))
    tau2 = float(het.get("tau2", analysis.get("tau2", 0.0)))
    p_val = float(analysis.get("p_value", 1.0))

    width = 920
    margin_x = 18
    label_col_w = 240
    plot_x0 = margin_x + label_col_w + 12
    plot_w = 340
    plot_x1 = plot_x0 + plot_w
    est_col_x = plot_x1 + 16
    weight_col_x = width - margin_x - 10

    header_y = 58
    header_h = 30
    row_h = 28
    summary_h = 34
    footer_h = 46
    body_h = max(row_h, len(studies) * row_h)
    height = header_y + header_h + body_h + summary_h + footer_h + 24

    bounds = [0.0, pooled_lo, pooled_hi]
    for st in studies:
        bounds.append(float(st.get("ci_low", st.get("effect", 0.0))))
        bounds.append(float(st.get("ci_high", st.get("effect", 0.0))))
    lo = min(bounds)
    hi = max(bounds)
    if hi <= lo:
        lo -= 1.0
        hi += 1.0
    pad = (hi - lo) * 0.10
    dom_min = lo - pad
    dom_max = hi + pad

    def map_x(val: float) -> float:
        return plot_x0 + ((val - dom_min) / (dom_max - dom_min)) * plot_w

    scale_label = f"log({measure})" if measure in ("OR", "RR") else measure
    model_label = "Random-Effects (DL)" if model == "random" else "Fixed-Effect (IV)"
    subtitle = f"{model_label} | Measure: {scale_label} | k = {len(studies)}"

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-label="{_esc(title)}">'
        ),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        f'<rect x="{margin_x}" y="12" width="{width - margin_x * 2}" height="38" fill="#efefef" stroke="#000000" stroke-width="2"/>',
        (
            f'<text x="{width // 2}" y="28" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="13" font-weight="bold" fill="#000000">'
            f"{_esc(title)}</text>"
        ),
        (
            f'<text x="{width // 2}" y="43" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">'
            f"{_esc(subtitle)}</text>"
        ),
        f'<rect x="{margin_x}" y="{header_y}" width="{width - margin_x * 2}" height="{header_h}" fill="#dcdcdc" stroke="#000000" stroke-width="1.5"/>',
        (
            f'<text x="{margin_x + 8}" y="{header_y + 19}" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">Study</text>'
        ),
        (
            f'<text x="{(plot_x0 + plot_x1) / 2:.1f}" y="{header_y + 19}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">{_esc(scale_label)} [95% CI]</text>'
        ),
        (
            f'<text x="{est_col_x}" y="{header_y + 19}" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">Effect [95% CI]</text>'
        ),
        (
            f'<text x="{weight_col_x}" y="{header_y + 19}" text-anchor="end" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">Weight</text>'
        ),
    ]

    null_x = map_x(0.0)
    pooled_x = map_x(pooled)
    y_body_top = header_y + header_h
    y_body_bot = y_body_top + body_h

    parts.append(
        f'<rect x="{margin_x}" y="{y_body_top}" width="{width - margin_x * 2}" height="{body_h + summary_h}" '
        f'fill="#ffffff" stroke="#000000" stroke-width="1.5"/>'
    )
    parts.append(
        f'<line x1="{null_x:.1f}" y1="{y_body_top}" x2="{null_x:.1f}" y2="{y_body_bot + summary_h}" '
        f'stroke="#000000" stroke-width="1" stroke-dasharray="3,3"/>'
    )
    parts.append(
        f'<line x1="{pooled_x:.1f}" y1="{y_body_top}" x2="{pooled_x:.1f}" y2="{y_body_bot + summary_h}" '
        f'stroke="#555555" stroke-width="1" stroke-dasharray="2,2"/>'
    )

    for idx, st in enumerate(studies):
        ry = y_body_top + idx * row_h
        cy = ry + row_h / 2.0
        if idx % 2 == 1:
            parts.append(
                f'<rect x="{margin_x + 1}" y="{ry}" width="{width - margin_x * 2 - 2}" height="{row_h}" fill="#f7f7f7"/>'
            )
        raw_label = str(st.get("label") or st.get("paper_id") or f"Study {idx + 1}")
        short_label = raw_label if len(raw_label) <= 34 else raw_label[:31] + "..."
        eff = float(st.get("effect", 0.0))
        ci_l = float(st.get("ci_low", eff))
        ci_h = float(st.get("ci_high", eff))
        w_pct = float(st.get("weight_pct", 0.0))

        parts.append(
            f'<text x="{margin_x + 8}" y="{cy + 4:.1f}" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">{_esc(short_label)}</text>'
        )
        x_l = map_x(ci_l)
        x_h = map_x(ci_h)
        x_e = map_x(eff)
        parts.append(
            f'<line x1="{x_l:.1f}" y1="{cy:.1f}" x2="{x_h:.1f}" y2="{cy:.1f}" stroke="#000000" stroke-width="1.5"/>'
        )
        parts.append(
            f'<line x1="{x_l:.1f}" y1="{cy - 4:.1f}" x2="{x_l:.1f}" y2="{cy + 4:.1f}" stroke="#000000" stroke-width="1.2"/>'
        )
        parts.append(
            f'<line x1="{x_h:.1f}" y1="{cy - 4:.1f}" x2="{x_h:.1f}" y2="{cy + 4:.1f}" stroke="#000000" stroke-width="1.2"/>'
        )
        sq_size = max(5.0, min(14.0, 4.0 + math.sqrt(max(0.0, w_pct)) * 1.1))
        parts.append(
            f'<rect x="{x_e - sq_size / 2.0:.1f}" y="{cy - sq_size / 2.0:.1f}" '
            f'width="{sq_size:.1f}" height="{sq_size:.1f}" fill="#000000"/>'
        )
        est_txt = f"{eff:.3f} [{ci_l:.3f}, {ci_h:.3f}]"
        parts.append(
            f'<text x="{est_col_x}" y="{cy + 4:.1f}" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">{_esc(est_txt)}</text>'
        )
        parts.append(
            f'<text x="{weight_col_x}" y="{cy + 4:.1f}" text-anchor="end" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">{w_pct:.1f}%</text>'
        )

    # Summary row with diamond
    sy = y_body_bot
    scy = sy + summary_h / 2.0
    parts.append(
        f'<line x1="{margin_x}" y1="{sy}" x2="{width - margin_x}" y2="{sy}" stroke="#000000" stroke-width="1.5"/>'
    )
    parts.append(
        f'<rect x="{margin_x + 1}" y="{sy + 1}" width="{width - margin_x * 2 - 2}" height="{summary_h - 2}" fill="#efefef"/>'
    )
    parts.append(
        f'<text x="{margin_x + 8}" y="{scy + 4:.1f}" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">Pooled ({_esc(model)})</text>'
    )
    dx_l = map_x(pooled_lo)
    dx_r = map_x(pooled_hi)
    dx_c = map_x(pooled)
    diamond_pts = f"{dx_l:.1f},{scy:.1f} {dx_c:.1f},{scy - 8:.1f} {dx_r:.1f},{scy:.1f} {dx_c:.1f},{scy + 8:.1f}"
    parts.append(
        f'<polygon points="{diamond_pts}" fill="#000000" stroke="#000000" stroke-width="1"/>'
    )
    pooled_txt = f"{pooled:.3f} [{pooled_lo:.3f}, {pooled_hi:.3f}]"
    parts.append(
        f'<text x="{est_col_x}" y="{scy + 4:.1f}" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" font-weight="bold" fill="#000000">{_esc(pooled_txt)}</text>'
    )
    parts.append(
        f'<text x="{weight_col_x}" y="{scy + 4:.1f}" text-anchor="end" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" font-weight="bold" fill="#000000">100.0%</text>'
    )

    # X-axis ticks below summary box
    axis_y = sy + summary_h + 12
    for tick in _nice_ticks(dom_min, dom_max, 5):
        tx = map_x(tick)
        parts.append(
            f'<line x1="{tx:.1f}" y1="{sy + summary_h}" x2="{tx:.1f}" y2="{sy + summary_h + 4}" stroke="#000000" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{tx:.1f}" y="{axis_y + 3}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="9" fill="#000000">{tick:.2f}</text>'
        )

    het_line = (
        f"Heterogeneity: Q = {q_val:.2f} (df = {df_val}, p = {p_q:.4f}), "
        f"I² = {i2:.1f}%, τ² = {tau2:.4f}  |  Overall p = {p_val:.4f}"
    )
    egger_p = analysis.get("egger_p_value")
    if egger_p is not None:
        het_line += f"  |  Egger p = {float(egger_p):.4f}"
    parts.append(
        f'<text x="{margin_x}" y="{axis_y + 24}" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">{_esc(het_line)}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def render_funnel_svg(analysis: dict, *, title: str = "Funnel Plot") -> str:
    """Render a deterministic, XML-escaped Classic Mac monochrome Funnel Plot SVG."""
    studies = analysis.get("studies") or []
    measure = str(analysis.get("measure") or "MD").upper()
    pooled = float(analysis.get("pooled_effect", 0.0))
    egger_p = analysis.get("egger_p_value")

    width = 640
    height = 460
    pad_left = 70
    pad_right = 36
    pad_top = 64
    pad_bottom = 78
    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom

    ses = [float(st.get("se", 0.0)) for st in studies]
    effects = [float(st.get("effect", 0.0)) for st in studies]
    se_max = max(ses, default=1.0)
    if se_max <= 0.0 or not math.isfinite(se_max):
        se_max = 1.0
    se_top_bound = se_max * 1.15

    x_candidates = effects + [pooled, pooled - _Z_975 * se_top_bound, pooled + _Z_975 * se_top_bound]
    x_min = min(x_candidates)
    x_max = max(x_candidates)
    if x_max <= x_min:
        x_min -= 1.0
        x_max += 1.0
    x_pad = (x_max - x_min) * 0.08
    x_min -= x_pad
    x_max += x_pad

    def map_x(val: float) -> float:
        return pad_left + ((val - x_min) / (x_max - x_min)) * plot_w

    def map_y(se_val: float) -> float:
        # Inverted y-axis: SE = 0 at top, SE = se_top_bound at bottom
        return pad_top + (se_val / se_top_bound) * plot_h

    scale_label = f"log({measure})" if measure in ("OR", "RR") else measure
    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-label="{_esc(title)}">'
        ),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        f'<rect x="18" y="12" width="{width - 36}" height="36" fill="#efefef" stroke="#000000" stroke-width="2"/>',
        (
            f'<text x="{width // 2}" y="35" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="13" font-weight="bold" fill="#000000">'
            f"{_esc(title)}</text>"
        ),
        f'<rect x="{pad_left}" y="{pad_top}" width="{plot_w}" height="{plot_h}" fill="#ffffff" stroke="#000000" stroke-width="1.5"/>',
    ]

    # 95% pseudo-confidence funnel triangle
    cx_top = map_x(pooled)
    cy_top = map_y(0.0)
    cx_left = map_x(pooled - _Z_975 * se_top_bound)
    cx_right = map_x(pooled + _Z_975 * se_top_bound)
    cy_bot = map_y(se_top_bound)
    parts.append(
        f'<polygon points="{cx_top:.1f},{cy_top:.1f} {cx_left:.1f},{cy_bot:.1f} {cx_right:.1f},{cy_bot:.1f}" '
        f'fill="#f5f5f5" stroke="#666666" stroke-width="1" stroke-dasharray="4,3"/>'
    )
    parts.append(
        f'<line x1="{cx_top:.1f}" y1="{cy_top:.1f}" x2="{cx_top:.1f}" y2="{cy_bot:.1f}" '
        f'stroke="#000000" stroke-width="1.2" stroke-dasharray="3,3"/>'
    )

    # Axis ticks
    for tick in _nice_ticks(x_min, x_max, 5):
        tx = map_x(tick)
        parts.append(
            f'<line x1="{tx:.1f}" y1="{pad_top + plot_h}" x2="{tx:.1f}" y2="{pad_top + plot_h + 4}" stroke="#000000" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{tx:.1f}" y="{pad_top + plot_h + 16}" text-anchor="middle" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="9" fill="#000000">{tick:.2f}</text>'
        )

    for tick in _nice_ticks(0.0, se_top_bound, 5):
        ty = map_y(tick)
        parts.append(
            f'<line x1="{pad_left - 4}" y1="{ty:.1f}" x2="{pad_left}" y2="{ty:.1f}" stroke="#000000" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{pad_left - 8}" y="{ty + 3:.1f}" text-anchor="end" '
            f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="9" fill="#000000">{tick:.2f}</text>'
        )

    # Axis labels
    parts.append(
        f'<text x="{pad_left + plot_w / 2:.1f}" y="{pad_top + plot_h + 34}" text-anchor="middle" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">'
        f"Effect Size ({_esc(scale_label)})</text>"
    )
    parts.append(
        f'<text x="20" y="{pad_top + plot_h / 2:.1f}" text-anchor="middle" '
        f'transform="rotate(-90 20 {pad_top + plot_h / 2:.1f})" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000">'
        f"Standard Error (SE)</text>"
    )

    # Study points
    for idx, st in enumerate(studies):
        eff = float(st.get("effect", 0.0))
        se = float(st.get("se", 0.0))
        px = map_x(eff)
        py = map_y(se)
        label = str(st.get("label") or st.get("paper_id") or f"Study {idx + 1}")
        parts.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#000000" stroke="#ffffff" stroke-width="1">'
            f"<title>{_esc(label)} (effect={eff:.3f}, se={se:.3f})</title></circle>"
        )

    egger_note = (
        f"Egger regression intercept p = {float(egger_p):.4f}"
        if egger_p is not None
        else "Egger test: requires k >= 3 with varying precision"
    )
    parts.append(
        f'<text x="{width // 2}" y="{height - 16}" text-anchor="middle" '
        f'font-family="Geneva, Helvetica, Arial, sans-serif" font-size="10" fill="#000000">'
        f"{_esc(f'Pooled = {pooled:.3f} | k = {len(studies)} | {egger_note}')}</text>"
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
