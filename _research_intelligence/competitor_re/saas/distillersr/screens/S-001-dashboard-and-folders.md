# S-001 Cross-Project Dashboard & Project Folders

Multi-project workspace displaying assigned tasks across reviews (`Cross-Project Tasks` on Institutional), departmental `Project Folders` aggregation, and project counts capped by tier (`1`, `5`, `20-45`, `80-150`) (`[doc SRC-001]`, `[doc SRC-005]`).

## Visible Controls
- Project list (`GET /api/v1/projects`, returning `id`, `name`) `[doc SRC-005]`
- Project Folders aggregator (`aggregate_projects` in Datarama) `[doc SRC-001]`, `[doc SRC-005]`
- Cross-Project Tasks unified queue (Institutional tier) `[doc SRC-001]`

## Uses Components
- `C-001`

## Not tested
- Exact UI layout of Departmental Project Folder creation dialog (`Q-001`).
