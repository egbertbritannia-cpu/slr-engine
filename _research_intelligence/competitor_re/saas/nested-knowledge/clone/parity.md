# Parity Acceptance Tests: Nested Knowledge (`R-001`..`R-026`)

1. **Living Search & Dedup (`R-002`, `R-005`)**:
   - Given an executed search query, verify query/date/engine remain immutable in the audit log while incremental update windows can be appended.
   - Given auto-deduped records, verify the duplicate audit table can be exported prior to any queue purge.
2. **Screening & Blinding (`R-007`, `R-008`, `R-010`, `R-013`)**:
   - Given mode transitions (`Dual` -> `Single`), verify un-adjudicated reviewer votes are never silently dropped without explicit confirmation/archival.
   - Given `Dual` mode, verify Reviewer 2 cannot see Reviewer 1's full-text upload or vote status until both submit.
3. **Appraisal & Synthesis (`R-019`, `R-020`, `R-025`)**:
   - Given AI appraisal suggestions, verify human judgments are never overwritten (`SCA` rule).
   - Given a pinned historical snapshot, verify synthesis outputs reflect the pinned snapshot while new papers ingest cleanly.
4. **Usage Rights (`R-026`)**:
   - Given an ISSN/source marked `Deny` for AI/ML use, verify AI worker jobs refuse processing and record an audit skip.
