# Topic: Hidden Writes & Implicit Gates
Features: F-004, F-006, F-010 · Status: draft

## Summary
- Auto-deduplication merges duplicates on import without a pre-import confirmation step, requiring post-import `This is not a duplicate` reversal if false-positive (`[doc SRC-006]`).
- On signup, Silvi auto-creates `"Demo Asthma Review"` in the workspace (`[doc SRC-003]`).
- Enabling `Blinding` can be toggled on/off dynamically in `Settings -> Blinding` (`[doc SRC-011]`).

## Not tested
- Autosave behavior on `Edit` abstract or tag-highlight `Enter` actions inside `app.silvi.ai` (`Q-001`).
