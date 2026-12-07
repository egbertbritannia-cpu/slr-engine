# S-006 AI Screening Prompt Config
Features: F-006 · URL: `Top-bar leftmost AI button [inf] Q-001` · Status: draft

## Purpose
Silvi Plus configuration drawer: Project description textarea, list of exclusion criteria with per-criterion AI natural-language description, add criteria, and `Screen studies` trigger (`[doc SRC-008]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-003]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Project & Criteria prompts | Project description + expandable per-criterion prompt fields + `Screen studies` CTA | C-001 | [doc SRC-008] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Fresh account (`Demo Asthma Review` seeded) or pre-import project | Demo project or empty study queue | [doc SRC-003] |
| Typical | Active project | Split study list + abstract/PDF + tags/filters | [doc SRC-007], [doc SRC-009] |
| Plan-gated | `Basic` Free user clicking AI screening / AI extraction / `Assign to user` | `Silvi Plus` feature gate | [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| No permission | Non-owner viewing `Filters -> Suggestions` | AI suggestions hidden for non-owners | [doc SRC-015] |

## Not tested
- Live authenticated `app.silvi.ai` DOM, keyboard shortcuts, and PDF highlight bounding-box APIs (`Q-001`, `Q-004`).
