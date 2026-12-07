# S-002: Systematic Review Setup

- **Route**: `/reviews/{id}/setup` `[doc SRC-004]` `[inf] Q-002`
- **Purpose**: Configure the review's focused research question (2–3 sentences) and structured PICO / study-design additional context before triggering Gather, Screening, and Extraction `[doc SRC-004]`.
- **Features**: `F-006`, `F-007`
- **Components**: `C-001`, `C-005`
- **Key Elements**:
  - Research question editor (`POST /sessions/systematic-reviews` `question`) driving AI suggestions for search strings, criteria, and columns `[doc SRC-003]` `[doc SRC-004]`.
  - Free-text Additional Context box for Population, Intervention, Comparator, Outcome, and design exclusions (e.g., `"RCTs only"`) `[doc SRC-004]`.
  - Persistent stage progress bar (`Setup -> Gather -> Abstract Screen -> Full-Text Screen -> Extract -> Report`) `[doc SRC-003]` `[doc SRC-004]`.
- **Rules**: `R-007`, `R-008`

## Not tested
Live form validation behavior and editable post-execution re-run prompts in `/reviews/{id}/setup` were not executed.
