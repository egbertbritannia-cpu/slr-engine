# S-006 Data Extraction & Quality Assessment
Features: F-010, F-011, F-012, F-013 · URL: `/reviews/:id/extraction` · Status: documented-L4

## Purpose
Included studies list with Study Merge/Un-merge, Extraction 1 or Extraction 2 template builder, resizable split-pane PDF + Extraction/QA form, AI quote-grounded suggestions banner, and side-by-side Consensus comparison. `[doc SRC-003]` `[doc SRC-013]`

## Entry points
- Top navigation / Review Summary (`S-001`) stage progress links. `[doc SRC-003]`

## Anatomy

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| C-002 | Main region | Component `C-002` | C-002 | [doc SRC-003] |
| C-003 | Main region | Component `C-003` | C-003 | [doc SRC-003] |

## Data shown

| Element | Entity.field | Evidence |
|---|---|---|
| Study metadata & votes | `E-003.title`, `E-005.vote` | [doc SRC-003] |

## States

| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before import | Prompt to import references | [doc SRC-005] |
| Loading | Async export or large import | Preparation status / progress | [doc SRC-015] |
| Typical | Active review with records | Stage counts and action buttons | [doc SRC-003] |
| Error | Corrupt file / locked PDF | Import/upload troubleshooting warning | [doc SRC-005] |
| Plan-gated | Trial >500 records | Upgrade prompt | [doc SRC-001] |

## Interactions

| Trigger | Result | Request | Persistence scope | Evidence |
|---|---|---|---|---|
| Vote / Save | Updates stage state & PRISMA live counts | Server form/XHR | Review (shared DB) | [doc SRC-003] |

## Keyboard and accessibility
- Native keyboard shortcuts for T&A screening are absent or limited; users rely on browser extensions/Tampermonkey scripts (`B-002`). `[inf] Q-001`

## Microcopy

| Element | Text | Evidence |
|---|---|---|
| Conflict queue | "Resolve conflicts" | [doc SRC-003] |

## Rules
- R-009
- R-010
- R-011

## Not tested
- Exact DOM CSS classes, live XHR payloads, focus order, and mobile viewport breakpoints inside `app.covidence.org` (L4 observe-only; no login).
