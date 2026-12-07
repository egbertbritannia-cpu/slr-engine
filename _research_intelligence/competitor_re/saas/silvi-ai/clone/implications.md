# Implications for `slr-engine`: Silvi AI

## Copy (Clean-Room)
- **Clickable Source Jump for Verified Quotes (`F-009`)**: `slr-engine` already enforces verbatim substring checks (`evidence.py`) and generates `highlights/*.png`; linking each `evidence_values` / `evidence_proposals` row in `SCR-07` directly to the highlighted page image/PDF view gives Silvi-level audit speed.
- **Per-Criterion Natural-Language Screening Prompts (`F-006`)**: Enhance `SCR-04` V1 AI screening (`automation.py`) so reviewers can attach explicit prompt clarifications to each IC/EC criterion alongside active learning (`active_learning.py`).
- **Simultaneous Multi-Abstract Bulk View (`F-005`)**: Add keyword-highlighted multi-card bulk screening in `SCR-04` for rapid exclusion of obvious out-of-scope batches.
- **RoB2 / AMSTAR2 / NOS Signaling Templates (`F-011`)**: Extend `study_rubrics` (`synthesis/rubric.py`) beyond the 4-item `Tin cậy` rubric to include built-in RoB2, AMSTAR2, and NOS templates.

## Avoid
- **Owner-Only AI Suggestion Lock (`B-001`)**: Allow any authorized reviewer/verifier in `slr-engine` to inspect AI proposals without restricting to a single "owner".
