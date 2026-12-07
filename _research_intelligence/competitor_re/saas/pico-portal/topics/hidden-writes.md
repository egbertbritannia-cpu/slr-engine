# Topic: Hidden Writes & Autosave Behavior
Features: F-006, F-008, F-009, F-010 · Status: draft

## Summary
- **Screening vote commit (`S-007`)**: Selecting `Yes`/`Maybe`/`Exclude` records the decision when navigating to the next citation (which `Auto Advance` triggers immediately on click/hotkey!) (`[doc SRC-007]`, `[doc SRC-009]`).
- **RoB & Extraction autosave (`S-009`, `S-010`)**: Individual question answers autosave on entry/selection (turning checkmark green), separate from form-level `Completed` (`[doc SRC-010]`).
- **Tag group cascade (`R-010`)**: Deleting a tag group silently deletes every tag in that group (`[doc SRC-005]`).

## Not tested
- Undo latency when `Auto Advance` immediately advances after an accidental hotkey press (`Q-001`).
