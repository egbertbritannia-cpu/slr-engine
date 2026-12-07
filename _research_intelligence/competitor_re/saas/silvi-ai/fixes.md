# Fix Plan & User Pain Synthesis: Silvi AI

## 0-Review Evidence Gap
- **Sample size**: `0` independent public user reviews (`reviews.csv` is header-only; `reviews.py` exited `2`).
- **What users hate / What is missing / What is unsolved**: Cannot be ranked empirically from third-party user reviews at this time (`[inf] Q-012`). Known documented friction points from Silvi's own manuals (`[doc SRC-001]`, `[doc SRC-006]`, `[doc SRC-013]`, `[doc SRC-015]`):
  1. **Owner-only AI suggestions lock** (`[doc SRC-015]`): Collaborators cannot see `Suggestions` in Filters.
  2. **Silvi Plus paywall on AI & assignment** (`[doc SRC-001]`, `[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-011]`): €19–€55/month required for AI screening, AI extraction, and `Assign to user`.
  3. **Paywalled PDF & missing-abstract manual fallback** (`[doc SRC-013]`): Requires manual DOI click, `Edit` paste, or Chrome extension + university login.

## Clean-Room Takeaways for `slr-engine` (Derived from Documented Mechanics)
- Adopt Silvi's **clickable PDF paragraph jump-to-verify** (`S`), **explicit-criteria AI screening prompts** (`S`), **multi-abstract `Bulk View` with keyword highlights** (`S`), and **RoB2/AMSTAR2/NOS signaling-question templates** (`M`) — while delivering all AI features at **$0 local cost via Ollama** (`slr-engine`).
