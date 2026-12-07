# Topic: Hidden Writes & Operational Side Effects
Features: F-004, F-006, F-014 · Status: draft

## Summary
CADIMA relies on explicit form submissions and modal confirmations (`Delete?` confirmation modal `[doc SRC-004]`), but carries three subtle state transitions documented in FAQ and Kohl et al. (2018):
1. Ticking `select` on a search string controls inclusion in `merged reference list` (`[doc SRC-002]`).
2. Changing selection criteria invalidates prior consistency checks and risks discarding prior ratings (`[doc SRC-006]`, `[inf] Q-004`).
3. Daily 18:00 CET/CEST database backup degrades live latency for ~15 minutes (`[doc SRC-002]`).

## Not tested
- Autosave vs explicit Save button behavior on extraction/screening forms inside authenticated sessions (`Q-002`).
