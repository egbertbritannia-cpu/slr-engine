# Topic: Hidden Writes and State Locks
Features: F-003, F-004, F-007, F-009, F-023 · Status: L4-doc-reconstructed

## Summary
Laser AI mixes explicit batch commit gates (`Send decision`) with several irreversible or pessimistic-lock state transitions that users must handle carefully [doc SRC-002], [doc SRC-011], [doc SRC-016], [doc SRC-019], [doc SRC-020].

## Behavior
1. **Irreversible Automated Distribution**: Enabling `Automated` task distribution cannot be undone once saved (`R-009`) [doc SRC-020].
2. **Post-Distribution Batch Deletion Lock**: Deleting an RIS import batch is permanently disabled once any reference in it is distributed (`R-002`) [doc SRC-016].
3. **`Send decision` Publish & Lock**: Screening clicks in Focus Mode are local/unpublished drafts until clicking `Send decision`, after which researchers cannot edit them (`R-012`) [doc SRC-019].
4. **Pessimistic Concurrency Locks**: Opening a duplicate cluster locks it for other reviewers (`R-004`), and editing a report section locks that section against concurrent editors (`R-026`) [doc SRC-002], [doc SRC-011].
5. **Report Autosave**: `v1.8.0` introduced explicit save-status indicators alongside autosave in the Report Editor (`S-014`) [doc SRC-014].

## Rules
- R-002, R-004, R-009, R-012, R-026

## Not tested
- Exact lock release behavior on network disconnect or browser close (`Q-007`) (L4 observe-only).
