# C-007: Export & Token-Gated Download Modal

- **Used on**: `S-002`, `S-004`, `S-010` `[doc SRC-011]` `[doc SRC-016]`
- **Purpose**: Table and citation exporter (`CSV`, `BibTeX`, `RIS`) documented as consuming `100s` of tokens even for previously completed searches (`692334c8...`) and suffering critical export defects (`osf.io/cyu3m_v1`) `[doc SRC-011]` `[doc SRC-016]`.
- **State & Data**: Selected rows, export format, credit charge warning (`Q-001`, `Q-002`) `[doc SRC-011]` `[doc SRC-016]`.

## Not tested
Live export payload truncation/error modal (`Q-002`) was not reproduced under L4 rules.
