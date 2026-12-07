# S-002: Literature Review Matrix

- **Route**: `/literature-review` `[doc SRC-004]`
- **Purpose**: Search `280M+` papers and populate a multi-column comparison matrix extracting structured attributes across retrieved papers `[doc SRC-004]`.
- **Features**: `F-001`, `F-002`, `F-019`
- **Components**: `C-001`, `C-002`, `C-006`, `C-007`, `C-008`
- **Key Elements**:
  - Natural-language research question search bar returning ranked papers (`R-001`, `R-002`) `[doc SRC-004]`.
  - Multi-column matrix (`C-002`) extracting insights, methodologies, sample sizes, and custom columns (`R-003`) `[doc SRC-004]` `[doc SRC-013]`.
  - Citation chips (`C-006`) and Export trigger (`S-010` / `C-007`) `[doc SRC-011]` `[doc SRC-016]`.
- **Flows**: `FL-001`, `FL-005`
- **Rules**: `R-001`, `R-002`, `R-003`, `R-018`, `R-019`

## Not tested
Live column-add credit deduction (`Q-001`) and pagination ceilings inside `/literature-review` were not exercised.
