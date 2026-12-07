---
name: slr-prisma-swt302
description: >-
  Enforce PRISMA 2020 accounting, FPT University SWT302 Week 7 RBL-1/RBL-2 quality gates (P1-P5,
  confidence rubric, blind cross-check kappa, GAP-T/M/D/C), and Classic Mac offline UI contracts in slr-engine.
---

# PRISMA 2020, SWT302 Coursework & Classic Mac UI Guardrails

Use this skill when changing SLR workflow rules, quality gates, export bundles, or UI screens (`SCR-00`..`SCR-13`). Normative references: `references/coursework/week7_full_content.md` and `docs/screen-spec.md`.

## 1. PRISMA & Protocol Integrity (`src/slr_engine/workflows/`)

- **Protocol Lock**: Official search, screening, extraction, synthesis, and official export require an approved `protocol_versions` canonical `SHA-256` lock (`src/slr_engine/workflows/protocol.py`). Post-approval changes must create a child amendment (`parent_id` + `reason`).
- **Zero Silent Drops**: Malformed import/API rows go to `source_errors` (`src/slr_engine/workflows/search/discovery.py`); exact normalized DOI auto-merges while fuzzy title (`RapidFuzz >= 92`, same year) queues human review in `dedup_candidates` (`src/slr_engine/workflows/search/dedup.py`).
- **V1/V2 & Snowballing**: Missing abstracts cannot be auto-excluded in V1 (`src/slr_engine/workflows/screening/screening.py`). `V2 UNAVAILABLE` requires logged `ai_pdf_attempts`. Snowball seeds require $\ge 3/4$ PICO match (`src/slr_engine/workflows/search/snowball.py`).

## 2. SWT302 Week 7 Quality Gates & Cross-Check (`src/slr_engine/workflows/reporting/quality.py`)

- **Profile Distinction**: `SWT302 W7` enforces `P1 >= 12` included papers and $\ge 3$ databases; `Custom` permits bounded solo pilots. Never silently relax `SWT302 W7` gates.
- **Gates `P1`–`P5`**: `P1` count threshold; `P2` `Tool/LLM >= 90%`; `P3` verified numeric `Kết quả >= 50%`; `P4` `Hạn chế >= 50%`; `P5` specific verified `Metric = 100%`.
- **Rubric & Cross-Check**: 4-question study confidence (`design`, `dataset`, `baseline`, `metric` $\rightarrow$ `Cao`/`Vừa`/`Thấp` in `src/slr_engine/workflows/synthesis/rubric.py`); blind 20% V1 packet (unweighted Cohen's $\kappa$); $\ge 20\%$ ($\ge 3$ papers) evidence check where `>10%` error sets `full_recheck_required` (`src/slr_engine/workflows/screening/crosscheck.py`).
- **Gap Rules (`GAP-T/M/D/C`)**: Strong candidate requires $\ge 3$ distinct first-author groups and `0` solved papers. When upgrading gap checks, enforce that solving studies have `Tin cậy >= Vừa` + numeric results and warn `"nền yếu"` if all supporting studies are `Tin cậy == Thấp`.
- **Deterministic Export**: Official `.zip` bundles (`src/slr_engine/workflows/reporting/exporting.py`) require passing `readiness()`, fresh stage reviews, sorted entries, fixed `2026-01-01` timestamps, and `manifest.json` SHA-256 verification.

## 3. Classic Macintosh System 7 Offline UI Contract (`src/slr_engine/ui/`)

- All 14 screens (`SCR-00`..`SCR-13` in `src/slr_engine/ui/mac/screens.py`) and forms (`src/slr_engine/ui/panels.py`) must load zero external URLs/fonts (only bundled `src/slr_engine/ui/mac/fonts/` and `src/slr_engine/ui/mac/styles.css`).
- Escape all untrusted paper titles, abstracts, quotes, and notes (`src/slr_engine/ui/mac/components.py`) and verify via `tests/e2e/test_mac_shell.py` and `tests/unit/ui/test_mac_distribution.py`.
