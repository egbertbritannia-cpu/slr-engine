# S-008 TiAb Screening Focus Mode
Features: F-008, F-009 · URL: `/projects/:id/screening/tiab/focus` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
High-throughput screening workspace supporting both Reference List view (with manual `Apply Ranking`) and 3-pane Focus Mode (with automatic live active-learning reranking, AI abstract formatting, highlight sets, Decision Logic Executor hints, keyboard shortcuts `A`/`1-9`, and `Send decision` batch commit) [doc SRC-003], [doc SRC-019].

## Entry points
- `My Tasks` or row Focus icon from Reference List (`S-007` / `S-005`).

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Left Pane | Tabs: `Bibliographic data`, `Reference list` (To screen / Included / Excluded / Postponed), `Instructions and Highlights`, `Settings` | C-003 | [doc SRC-019] |
| 2 | Center Pane | Title & Abstract with custom highlight colors & optional AI Abstract Formatting | C-003 | [doc SRC-003], [doc SRC-019] |
| 3 | Right Decision Pane | `Include` (`A`), `Exclude` (`1-9` reasons), `Postpone`, Decision Logic Executor per-question hints/rationales, structured & free-text comments | C-004 | [doc SRC-003], [doc SRC-019] |
| 4 | Top Commit Bar | `Send decision` button (publishes pending decisions & triggers conflict comparison) | - | [doc SRC-019] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | All assigned tasks sent | Remaining queue empty (`0` unscreened) | [doc SRC-019] |
| Typical | Active queue | Prioritized record, AI decision logic hints, unsent draft badge | [doc SRC-003], [doc SRC-019] |
| Sent / Locked | After clicking `Send decision` | Records leave unsent list; only Manager can edit via References panel | [doc SRC-019] |

## Rules
- R-011, R-012 [doc SRC-003], [doc SRC-019].

## Not tested
- Live keyboard shortcut focus trapping, batch acceptance UX in TiAb list view, and active-learning rerank latency (L4 observe-only).
