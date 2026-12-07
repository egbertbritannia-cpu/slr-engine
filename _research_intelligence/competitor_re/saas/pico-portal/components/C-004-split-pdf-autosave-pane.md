# C-004 Split PDF Viewer & Green-Check Autosave Pane
Product name: `PICO Portal Web` · Used in: S-007, S-009, S-010 · Status: draft

## Anatomy
Displays embedded full-text PDF (`Full Screen` button) on left alongside autosaving questions (green checkmark confirmation + `Refresh` fallback) and `Tags`/`Notes`/`Supplemental` dropdown (`[doc SRC-010]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Autosave pending/saved | Checkmark turns green upon server save; `Refresh` icon recovers sync | [doc SRC-010] |
| Conflict | Highlighted under `Pending Conflict` / `Pending Judication` | [doc SRC-007] |

## Not tested
- Exact ASP.NET component markup and ARIA accessibility (`Q-001`).
