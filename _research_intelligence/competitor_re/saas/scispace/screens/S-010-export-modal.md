# S-010: Export & Citation Download Modal

- **Route**: `/literature-review` (export modal) `[doc SRC-011]` `[doc SRC-016]`
- **Purpose**: Export Literature Review and SLR tables/citations (`CSV`, `BibTeX`, `RIS`), subject to token charges on prior-search downloads and documented SLR export failures `[doc SRC-011]` `[doc SRC-016]`.
- **Features**: `F-019`
- **Components**: `C-007`
- **Key Elements**:
  - Format picker (`CSV` / `BibTeX` / `RIS`) (`R-018`) `[doc SRC-011]` `[inf] Q-002`.
  - Token consumption gate (`R-019`) reported to charge `100s` of tokens even when downloading prior search results (`692334c8...`) `[doc SRC-016]`.
- **Flows**: `FL-005`
- **Rules**: `R-018`, `R-019`

## Not tested
Exact payload defect behind `osf.io/cyu3m_v1`'s *"critical data export issues"* (`Q-002`) was not reproduced behind login.
