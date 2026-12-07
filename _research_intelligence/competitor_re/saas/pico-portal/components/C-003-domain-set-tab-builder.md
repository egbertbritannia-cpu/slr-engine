# C-003 Domain, Repeating Set & Tab Form Builder
Product name: `PICO Portal Web` · Used in: S-009, S-010 · Status: draft

## Anatomy
3-level hierarchical schema builder: `Domain` (1 per study type) -> `Set` (e.g. Results) -> repeating `Tabs` (e.g. `Outcome 1`, `Outcome 2`) -> 4 Question Types + Excel `Upload Category` + live `Preview` (`[doc SRC-010]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Autosave pending/saved | Checkmark turns green upon server save; `Refresh` icon recovers sync | [doc SRC-010] |
| Conflict | Highlighted under `Pending Conflict` / `Pending Judication` | [doc SRC-007] |

## Not tested
- Exact ASP.NET component markup and ARIA accessibility (`Q-001`).
