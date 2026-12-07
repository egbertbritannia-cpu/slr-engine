# C-001 Role-Adaptive Dashboard & ARCTIC Feed
Product name: `PICO Portal Web` · Used in: S-003 · Status: draft

## Anatomy
Dynamically swaps between `Main Dashboard` (Lead team accuracy/speed + `ARCTIC Notifications`), `My Articles` (Reviewer/Principal Reviewer), `My Adjudication` (Judicator), and Librarian upload metrics (`[doc SRC-007]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Autosave pending/saved | Checkmark turns green upon server save; `Refresh` icon recovers sync | [doc SRC-010] |
| Conflict | Highlighted under `Pending Conflict` / `Pending Judication` | [doc SRC-007] |

## Not tested
- Exact ASP.NET component markup and ARIA accessibility (`Q-001`).
