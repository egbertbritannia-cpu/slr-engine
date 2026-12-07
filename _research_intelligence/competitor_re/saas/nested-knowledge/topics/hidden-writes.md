# Topic: Hidden Writes and Destructive Transitions
Features: F-001, F-005, F-006, F-020 · Status: L4-doc-reconstructed

## Summary
Nested Knowledge has several state-mutating actions where confirmation or pre-export is critical because reversal is impossible or causes silent loss of un-adjudicated work [doc SRC-006], [doc SRC-007], [doc SRC-008], [doc SRC-009].

## Behavior
1. **Screening Mode Downgrade Loss (`R-007`)**: Toggling back from `Dual` to `Standard` or `Two-Pass` screening deletes all un-adjudicated individual reviewer decisions and reverts those records to `Unscreened` [doc SRC-007].
2. **Duplicate Queue Purge (`R-005`)**: Clicking `Clear Queue` permanently erases the deduplication audit list; teams must run `Download Queue` *before* clearing [doc SRC-006].
3. **Immutable Automatic Search Parameters (`R-002`)**: Once an Automatic Search is added, its `Search Engine`, `Query`, and `Date` filter cannot be edited—only its `Schedule` can change [doc SRC-009].
4. **Irreversible Nest Version Deletion (`R-025`)**: Deleting a saved `Nest Version` permanently removes the ability to `Restore Copy` from that point in time [doc SRC-008].
5. **Autosave in Critical Appraisal**: Critical Appraisal item answers auto-save continuously while reviewing full texts (`S-011`) [doc SRC-013].

## Rules
- R-002, R-005, R-007, R-025

## Not tested
- Exact confirmation modal copy for mode-switch and `Clear Queue` (L4 observe-only).
