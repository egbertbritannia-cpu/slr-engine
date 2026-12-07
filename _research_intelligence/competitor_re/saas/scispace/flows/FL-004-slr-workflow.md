# FL-004: Guided Systematic Literature Review (`SLR`) Pipeline

- **Goal**: Execute PICO/PICOS framing, multi-database query mapping, dual screening, extraction, risk-of-bias, and PRISMA flow generation inside `S-004` `[doc SRC-003]` `[doc SRC-010]`.
- **Screens**: `S-004` -> `S-010`
- **Steps**:
  1. Researcher defines PICO/PICOS criteria (`R-004`) and maps search queries for Google Scholar, PubMed, and arXiv (`R-005`) `[doc SRC-003]`.
  2. `C-004` guides title/abstract & full-text dual screening (`[inf] Q-003`), tabular extraction (`C-002`), and Risk-of-Bias appraisal (`[inf] Q-010`) `[doc SRC-003]`.
  3. Workflow generates a PRISMA flow diagram and exports extracted datasets via `S-010` (`R-018`) `[doc SRC-003]` `[doc SRC-011]`.

## Not tested
Live dual-screening adjudication and exact export failure points documented in `osf.io/cyu3m_v1` (`Q-002`, `Q-003`) were not executed behind login.
