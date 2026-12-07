# S-009: Personal Library & Knowledge Folders

- **Route**: `/library` `[doc SRC-008]` `[doc SRC-017]`
- **Purpose**: Manage uploaded PDFs, shared team knowledge folders, notes, and institutional library links for Copilot Q&A and Knowledge Management API indexing `[doc SRC-008]` `[doc SRC-016]` `[doc SRC-017]`.
- **Features**: `F-008`, `F-020`
- **Components**: `C-001`, `C-008`
- **Key Elements**:
  - PDF folder uploader backing Copilot (`S-003`) and Knowledge Management API (`S-011`) (`R-009`, `[inf] Q-009`) `[doc SRC-008]` `[doc SRC-017]`.
  - Institutional library bridge (`C-008`) required when `280M+` index records lack open-access full text (`6af032e6...`) `[doc SRC-016]`.
- **Flows**: `FL-002`
- **Rules**: `R-009`, `R-020`

## Not tested
Live folder storage quota limits and cross-tenant isolation (`Q-009`) were not tested under L4 rules.
