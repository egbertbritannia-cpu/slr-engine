# C-003 AI Relevance & ResearchPilot Card

## Purpose
Surfaces 1-5 star ML relevance predictions (`calculate_ratings`), highlighted keyword tokens, and ResearchPilot criteria-based Include/Exclude notes inside the screening workbench. `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`

## Behavior
- Free-tier ML ratings train on existing human Include/Exclude votes when `POST /calculate_ratings` is invoked and update sort order. `[doc SRC-001]`, `[doc SRC-005]`
- ResearchPilot AI Reviewer posts decisions as an independent collaborator respecting `is_blind`, while AI Analyzer offers non-binding recommendations requiring human accept/delete. `[doc SRC-003]`

## Used By
- `S-004`, `S-005`

## Not tested
- Exact minimum positive/negative labeled threshold required before `calculate_ratings` returns non-null predictions (`Q-004`).
