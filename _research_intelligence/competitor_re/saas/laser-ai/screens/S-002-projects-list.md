# S-002 My Projects List & Workspace Shell
Features: F-001, F-019 · URL: `/projects` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Lists all SLR projects the signed-in user is authorized to view, organizes projects in folders, provides ready-to-use training/test projects, and hosts the global navigation rail to `S-003` Organization Assets [doc SRC-007], [doc SRC-026].

## Entry points
- Default landing screen after login (`S-001`); breadcrumb home from `S-004`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Main Navigation Bar | Organization assets (`Templates`, `Vocabularies`, `Highlight Sets`, `Library`), `Projects`, `Help` panel | C-001 | [doc SRC-007], [doc SRC-021] |
| 2 | Project List & Folders | Project cards/rows, folder filters, `Create new project` CTA, ready-to-use test projects | - | [doc SRC-026] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New member with 0 assigned projects | Empty project list (Members only see assigned projects) | [doc SRC-007] |
| Typical | Assigned user | Assigned projects + folder hierarchy | [doc SRC-023] |
| No permission | `Member` role | Organization asset nav items hidden/disabled | [doc SRC-007] |

## Rules
- R-021 (Member sees only assigned projects; Admin/Owner sees all projects) [doc SRC-007].

## Not tested
- Live layout, search/filter latency with 100+ projects, and folder drag-and-drop (L4 observe-only).
