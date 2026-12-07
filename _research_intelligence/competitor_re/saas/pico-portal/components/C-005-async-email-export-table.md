# C-005 Async Email & Export Dashboard Generator
Product name: `PICO Portal Web` · Used in: S-012 · Status: draft

## Anatomy
Queues heavy exports (`Citations`, `RoB`, `Data Extraction`, `Snowball Report`, `AI Responses`) to `Export Dashboard` and sends download link to registered email (`[doc SRC-011]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Autosave pending/saved | Checkmark turns green upon server save; `Refresh` icon recovers sync | [doc SRC-010] |
| Conflict | Highlighted under `Pending Conflict` / `Pending Judication` | [doc SRC-007] |

## Not tested
- Exact ASP.NET component markup and ARIA accessibility (`Q-001`).
