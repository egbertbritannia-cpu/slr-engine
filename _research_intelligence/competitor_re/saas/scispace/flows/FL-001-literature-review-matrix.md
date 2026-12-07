# FL-001: Literature Review Discovery & Matrix Extraction

- **Goal**: Search `280M+` indexed papers via natural-language prompt and populate a multi-column comparison matrix `[doc SRC-004]`.
- **Screens**: `S-001` -> `S-002` -> `S-010`
- **Steps**:
  1. Researcher enters query on `S-001` or `S-002`, querying SciSpace's `280M+` corpus (`R-001`) `[doc SRC-004]`.
  2. SciSpace ranks matches and highlights potential irrelevant/broad hits on niche queries (`R-002`, `6975c8d3...`) `[doc SRC-016]`.
  3. Researcher adds extraction columns (`C-002`), triggering LLM synthesis per row (`R-003`) `[doc SRC-004]` `[doc SRC-013]`.
  4. Clicking citations inspects linked repository metadata via `C-006`, though retracted papers lack automated warning flags (`R-006`) `[doc SRC-012]`.

## Not tested
Live multi-column regeneration latency and row-limit paywall banners were not observed under L4 rules.
