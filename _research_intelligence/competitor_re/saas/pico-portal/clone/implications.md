# Implications for `slr-engine`: PICO Portal

## Copy (Clean-Room)
- **PICO Color-Coded Keyword Highlighting & Hotkey Triage (`F-006`)**: Add color-coded P/I/C/O/S keyword highlights and keyboard shortcuts (`Y`/`M`/`X`/Arrows) to `SCR-04` V1 screening (`ui/mac/screens.py`).
- **Active-Learning Stopping Curve Transparency (`F-006`, `B-004`)**: Pair `slr-engine`'s TF-IDF+LR `active_learning.py` with an explicit estimated-recall curve / stopping criterion (addressing both Johns Hopkins 95% recall and `PMC13821834`'s black-box critique!).
- **Repeating Outcome Sets/Tabs (`F-009`)**: Allow multi-outcome / multi-arm repeating child rows in `SCR-07` extraction (`evidence_values`).
- **`Full-Text Triage` Study-Type Batching (`F-007`)**: Let `SCR-05` tag study design (`RCT`, `Cohort`, etc.) to batch downstream extraction/rubric work.

## Avoid
- **Support-Gated Ask AI (`B-002`)**: Keep `slr-engine`'s self-serve `worker.py` Ollama queue.
- **Hidden Criteria During Screening (`B-001`)**: Keep protocol IC/EC visible alongside every `SCR-04` paper card.
