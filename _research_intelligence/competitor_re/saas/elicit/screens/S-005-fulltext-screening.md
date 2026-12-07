# S-005: Full-Text Screening Workspace

- **Route**: `/reviews/{id}/screen-fulltext` `[doc SRC-005]` `[inf] Q-002`
- **Purpose**: Optional intermediate stage applying stricter or newly defined eligibility criteria against full PDF text before data extraction `[doc SRC-005]`.
- **Features**: `F-006`, `F-008`, `F-011`, `F-016`
- **Components**: `C-001`, `C-003`, `C-004`, `C-005`, `C-007`, `C-008`
- **Key Elements**:
  - `"Define full-text screening"` and `"Evaluate full-text screening"` sub-states `[doc SRC-005]`.
  - Browser Extension banner (`C-007`) fetching missing institutional/paywalled PDFs locally via active logins or EZProxy `[doc SRC-024]`.
  - Verbatim full-text quote drawer (`C-004`) showing the exact passage behind every failed criterion (`"A paper that fails any one of your criteria is excluded, and every decision shows the quote from the full text behind it"`) `[doc SRC-005]`.
- **Flows**: `FL-002`
- **Rules**: `R-010`, `R-011`, `R-012`

## Not tested
Live handling of papers lacking open-access or extension-fetched full text during `"Evaluate full-text screening"` was not observed directly.
