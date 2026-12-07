# S-014 Results: Report Editor & Export
Features: F-023 · URL: `/projects/:id/results/reports` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Provides a structured collaborative narrative report editor (`Chapters -> Sections`) with reusable document templates, section-level editing locks, autosave status indicators, direct project reference citations (auto-building reference lists), and Word/PDF export [doc SRC-011], [doc SRC-014].

## Entry points
- `Results` -> `Reports` -> `New report` (`New from template` or `Create blank`).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Chapter & Section Outline | Hierarchical chapter/section list with lock indicators | - | [doc SRC-011] |
| 2 | Rich-Text Editor & Citation Bar | Autosave indicator, formatting toolbox, project reference citation inserter | - | [doc SRC-011], [doc SRC-014] |
| 3 | Export & Template Controls | `Save as template`, export to `Word document` (DOCX) or `PDF` | - | [doc SRC-011] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Section Locked | Another user is editing the section | Read-only lock prevents concurrent overwrite | [doc SRC-011] |
| Typical | User editing unlocked section | Autosave status indicator + live bibliography updates | [doc SRC-014] |

## Rules
- R-026 (Section-level lock during editing and Word/PDF export) [doc SRC-011].

## Not tested
- Lock release timeout behavior (`Q-007`), exact citation styles supported, and DOCX table formatting fidelity (L4 observe-only).
