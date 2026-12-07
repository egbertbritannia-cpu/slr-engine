# E-006: CitationLink

- **Purpose**: Verified or unverified inline citation reference linking AI prose in `S-005`/`S-006` back to `IndexedPaper` (`E-001`) `[doc SRC-006]` `[doc SRC-014]` `[doc SRC-017]`.
- **Key Fields**:
  - `citation_id` (`string`), `paper_id` (`string`), `doi` (`string | null`), `is_verified_report_mode` (`boolean`), `retraction_checked` (`boolean` — false/unflagged in `PMC13134821`) `[doc SRC-002]` `[doc SRC-012]`.
- **Relationships**: References `IndexedPaper` (`E-001`) from `AgentTaskRun` (`E-008`) `[doc SRC-006]`.
