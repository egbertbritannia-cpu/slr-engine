# S-001 Review Summary & Team Settings
Features: F-001, F-016 · URL: `/reviews/:id` · Status: documented-L4

## Purpose
Central hub showing stage counts (Title & Abstract, Full text, Extraction), team member progress, Review Settings (single vs dual screeners, RCT classifier toggle, AI feature flags), and Team Settings permissions. `[doc SRC-003]` `[doc SRC-013]`

## Entry points
- Top navigation / Review Summary (`S-001`) stage progress links. `[doc SRC-003]`

## Anatomy

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| C-004 | Main region | Component `C-004` | C-004 | [doc SRC-003] |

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
- R-001
- R-010

## Not tested
- Exact DOM CSS classes, live XHR payloads, focus order, and mobile viewport breakpoints inside `app.covidence.org` (L4 observe-only; no login).
