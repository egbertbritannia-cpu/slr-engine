# C-003 Smart AI & Highlight Overlay

## Purpose
Unified UI overlay exposing `AI Re-Rank`, `Smart PICO/AE Highlighting`, `Smart Screening` / `DAISY`, `AI Classifiers`, and `Smart Evidence Extraction (SEE)`. `[doc SRC-003]`, `[doc SRC-005]`

## Behavior
- Controlled per-level via boolean flags (`enable_rerank`, `smart_pico_highlighting`, `smart_ae_highlighting`, `ai_evidence`, `ai_suggestions`) and per-form via `daisy_*` / `fully_automated_form_*` flags. `[doc SRC-005]`
- Supports both human-in-the-loop audit mode (independent AI exclusion double-check) and fully automated DAISY submission for enterprise workflows, aligned to 21 CFR Part 11 audit logs. `[doc SRC-003]`, `[doc SRC-005]`

## Used By
- `S-004`, `S-006`, `S-008`

## Not tested
- Exact prompt/model choices behind Smart Screening vs independent validating AI (`Q-004`).
