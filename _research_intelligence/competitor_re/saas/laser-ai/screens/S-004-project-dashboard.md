# S-004 Single Project Dashboard
Features: F-001, F-019 · URL: `/projects/:id` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Project command center showing project description, split notifications (management vs screening/extraction tasks), per-stage progress cards, and role-filtered left navigation [doc SRC-026].

## Entry points
- Selecting a project in `S-002`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Left Project Sidebar | Stage tabs (`TiAb`, `Full-Text`, `Data Extraction`), `References`, `Results`, `Team Management`, `My Tasks` | C-001 | [doc SRC-026] |
| 2 | Left Dashboard Panel | Project description + Notifications split into `Project management tasks` and `Screening/data extraction tasks` | - | [doc SRC-026] |
| 3 | Right Progress Cards | Per-stage completion bars and direct jump links; `References` upload CTA when empty | - | [doc SRC-016], [doc SRC-026] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Newly created project with 0 references | Upload RIS CTA in notifications & References card | [doc SRC-016] |
| Typical | Active project | Stage progress counters and pending task notifications | [doc SRC-026] |
| No permission | `Researcher` / `Visitor` / `Librarian` | `Team Management` or `References` hidden per project role | [doc SRC-026] |

## Rules
- R-021 (Role-scoped visibility of Team Management and References tabs) [doc SRC-026].

## Not tested
- Live polling/realtime updates of stage progress bars and notification badges (L4 observe-only).
