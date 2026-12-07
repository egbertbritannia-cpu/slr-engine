# S-004: Abstract Screening Workspace

- **Route**: `/reviews/{id}/screen-abstract` `[doc SRC-004]` `[inf] Q-002`
- **Purpose**: Define title/abstract eligibility criteria and audit AI screening verdicts (`Include`/`Exclude`) with per-criterion reasoning `[doc SRC-004]` `[doc SRC-005]`.
- **Features**: `F-006`, `F-007`, `F-020`, `F-021`
- **Components**: `C-001`, `C-003`, `C-004`, `C-005`, `C-008`
- **Key Elements**:
  - Criteria builder (`C-005`) pre-seeded from Setup PICO context `[doc SRC-004]`.
  - Paper grid (`C-003`) showing title, year, abstract, per-criterion pass/fail, overall screening verdict, and human override toggles `[doc SRC-004]` `[inf] Q-002`.
  - Stage export trigger producing `ReviewData.stages.screen` (`csv`, `xlsx`) `[doc SRC-003]`.
- **Flows**: `FL-002`
- **Rules**: `R-007`, `R-008`, `R-009`

## Not tested
Authenticated human override keyboard shortcuts and Enterprise dual-reviewer blind UI (`Q-006`) were not observed directly.
