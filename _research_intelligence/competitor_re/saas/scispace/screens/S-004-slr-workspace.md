# S-004: Systematic Literature Review (`SLR`) Workspace

- **Route**: `/systematic-literature-review` `[doc SRC-003]`
- **Purpose**: End-to-end guided SLR workspace supporting PICO/PICOS framing, multi-database query mapping, dual screening, data extraction, risk-of-bias scoring, and PRISMA flow diagrams `[doc SRC-003]` `[doc SRC-010]`.
- **Features**: `F-003`, `F-004`, `F-005`, `F-019`
- **Components**: `C-001`, `C-002`, `C-004`, `C-007`
- **Key Elements**:
  - PICO/PICOS framing wizard and Scholar/PubMed/arXiv query mapper (`R-004`) `[doc SRC-003]`.
  - Dual-screening stage, extraction matrix (`C-002`), Risk-of-Bias checklist (`Q-010`), and PRISMA flow diagram (`C-004`) `[doc SRC-003]`.
  - Export modal (`S-010` / `C-007`) `[doc SRC-011]`.
- **Flows**: `FL-004`, `FL-005`
- **Rules**: `R-004`, `R-005`, `R-006`, `R-018`

## Not tested
Live SLR dual-screening kappa computation (`Q-003`), RoB template list (`Q-010`), and CSV/RIS export truncation (`Q-002`) were not inspected behind login.
