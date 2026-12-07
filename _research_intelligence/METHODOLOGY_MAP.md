# Methodology Map (SWT302 RBL-1/RBL-2 + PRISMA + Guardrailed AI)

## 1. End-to-End SLR State Machine (`[VERIFIED]`)

| Stage | Normative Rule (`week7_full_content.md`) | Code Implementation | Hard Guardrail / Invariant |
|---|---|---|---|
| **1. Protocol** | PICO, Boolean `(P) AND (I) AND (O)`, `IC-*`/`EC-*`, $\ge 3$ DB assignments | `workflows/protocol.py` | Canonical JSON `SHA-256`; edits after approval require child `protocol_versions` amendment (`parent_id` + `reason`). |
| **2. Discovery** | Log query, date, raw export, zero silent deletion | `workflows/search/discovery.py`, `source_adapters.py` | Official runs require approved protocol; raw payloads SHA-256 archived; missing titles routed to `source_errors`. |
| **3. Deduplication** | Exact DOI auto-merge; ambiguous matches manually reviewed | `workflows/search/dedup.py` | `RapidFuzz >= 92` + same year queued in `dedup_candidates`; merges preserve provenance in `paper_aliases`. |
| **4. V1 Screening** | Title + abstract; missing abstract cannot be auto-excluded | `workflows/screening/screening.py`, `automation.py` | AI `full` run blocked until `pilot` run is human-approved (`approve_pilot`); AI quotes verified in `title + abstract`. |
| **5. Full-Text & V2** | Fetch OA PDFs; log paywall attempts; page/quote justification | `workflows/extraction/documents.py`, `screening/v2.py` | `V2 UNAVAILABLE` requires prior `ai_pdf_attempts` record; `INCLUDE`/`EXCLUDE` requires page + verbatim quote. |
| **6. Snowballing** | 1-hop backward/forward from top PICO-matched V2 seeds | `workflows/search/snowball.py` | Seeds require $\ge 3/4$ PICO match, ranked by `I+O` match $\rightarrow$ citations/year $\rightarrow$ year. |
| **7. Extraction & Rubric** | 10 W7 columns + 4-item `Tin cậy` (`Cao`/`Vừa`/`Thấp`) | `workflows/extraction/evidence.py`, `extraction.py`, `synthesis/rubric.py` | Non-`N/A` cells must contain normalized substring match on PDF page text; AI proposals stay separate until human approval. |
| **8. Cross-Check** | Blind 20% V1 ($\kappa$) + $\ge 20\%$ ($\ge 3$ papers) evidence audit | `workflows/screening/crosscheck.py`, `reporting/quality.py` | Evidence disagreement $>10\%$ triggers `full_recheck_required`; unresolved conflicts block export. |
| **9. Synthesis & Export** | Gates `P1`–`P5`, `GAP-T/M/D/C`, counter-search, PRISMA bundle | `workflows/synthesis/synthesis.py`, `reporting/snapshot.py`, `exporting.py` | Official `.zip` export requires passing `readiness()`, fresh stage reviews, and immutable snapshot `SHA-256`. |

## 2. Coursework vs Implementation Deviations (`[VERIFIED]`)

1. **`Custom` Profile Gate Relaxation**: `SWT302_W7` enforces `P1 >= 12` included papers and $\ge 3$ databases, whereas `Custom` lowers `min_papers` (e.g., `2` in `EXP-05`), enabling bounded pilots that would fail strict W7 grading.
2. **Unimplemented RBL-2 Gap Nuances (`quality.py#L241-L271`)**: Does not verify that a gap-solving paper has `Tin cậy >= Vừa` + numeric results, nor emit the `"nền yếu"` warning when all supporting studies have `Tin cậy == Thấp`.
3. **RBL-3 Out of Scope**: Experimental design authoring, sample-size power formulas, and Wilcoxon/McNemar test runners (`week7_full_content.md#L458-L840`) are not part of `slr-engine`.
