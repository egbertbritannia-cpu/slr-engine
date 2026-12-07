# S-014 Nest Settings, Nest Versions & Manuscript Editor
Features: F-020, F-021, F-022 · URL: `/nests/:id/settings` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Configures Nest screening/MA/appraisal modes, Org & Collaborator AutoLit/Synthesis access (`S-003`), manages `Nest Versions` (manual snapshot save, Synthesis pinning, `Restore Copy`), and hosts `Manuscript Editor`, `Abstract Editor` (`Smart Abstract`), `Smart Insights`, and `Custom Table Export` [doc SRC-007], [doc SRC-008], [doc SRC-015], [doc SRC-027].

## Entry points
- Nest sidebar `Settings` or `Editors` / `Exports`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Nest Settings & Access | Screening mode (`Standard`/`Dual`/`Two-Pass`), Smart Tags/MA toggles, Private/Public visibility, Collaborators | - | [doc SRC-007], [doc SRC-015] |
| 2 | Nest Versions Panel | `Save a Version`, version list (timestamp, total/included counts, `Synthesis` pin checkbox), `Restore Copy`, Delete | - | [doc SRC-008] |
| 3 | Editors & Exports | `Manuscript Editor`, `Abstract Editor` (`Smart Abstract`), `Smart Insights`, `Custom Table Export` | - | [doc SRC-001], [doc SRC-027] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Mode Switch Warning | Changing Dual -> Standard/Two-Pass | Discards all un-adjudicated individual reviewer decisions (`R-008`) | [doc SRC-007] |
| Version Pinned | Check `Synthesis` on saved version | Synthesis displays historical version while AutoLit continues live | [doc SRC-008] |

## Rules
- R-008, R-025, R-026 [doc SRC-007], [doc SRC-008], [doc SRC-015].

## Not tested
- Manuscript Editor citation formatting options and Smart Insights prompt controls (L4 observe-only).
