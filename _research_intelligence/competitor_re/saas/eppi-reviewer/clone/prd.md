# Clean-Room PRD: EPPI-Reviewer-Parity Upgrades for `slr-engine`

1. **Mutually Exclusive Radio-Button Code Groups (`F-004`, `F-012`)**: Add optional sibling radio-button constraints to `SCR-07` / `rubric.py` (e.g., RoB `Yes / No / Unclear`, Include / Exclude) with bulk-assign conflict guard (`[doc SRC-004]`).
2. **Statistical Priority-Screening Stopping Criteria (`F-007`)**: Add recall/stopping-threshold indicators to `ai/active_learning.py` (`prioritize_v1`) so researchers know when active learning tail-risk is low (`[doc SRC-003]`).
3. **Line-by-Line PDF Highlight Coding (`F-010`)**: Upgrade `SCR-05` beyond extracted plain text to an interactive PDF viewer where highlighted spans attach directly to extraction/thematic codes (`[doc SRC-003]`).
4. **OpenAlex Live Surveillance & Coverage Check (`F-002`)**: Extend `discovery.py` with OpenAlex coverage diagnostics and incremental update alerts inspired by V6.18.0.0 (`[doc SRC-005]`).
5. **Integrated R / Python Meta-Analysis & Evidence Gap Map Export (`F-013`, `F-015`)**: Add summary effect-size meta-analysis charts (`forest` / `funnel`) and interactive Evidence Gap Map export to `SCR-13` (`[doc SRC-003]`, `[doc SRC-011]`).
