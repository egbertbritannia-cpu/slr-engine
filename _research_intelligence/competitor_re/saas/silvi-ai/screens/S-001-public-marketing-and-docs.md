# S-001 Public Site, Pricing & Docs
Features: F-001, F-014 · URL: `https://silvi.ai/, /pricing, /docs, /terms-of-service` · Status: draft

## Purpose
Marketing pages, Basic/Plus pricing comparison, 25+ docs guides, comparison articles vs Covidence/Rayyan, and Terms of Service (`[doc SRC-001]`, `[doc SRC-002]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-003]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Top nav | `Platform`, `Company`, `Services`, `Citations`, `Pricing`, `Sign in` | — | [doc SRC-001] |
| 2 | Pricing & matrix | Basic Free, Plus Individual €19/mo, Plus Team €55/mo, feature table | — | [doc SRC-001] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Fresh account (`Demo Asthma Review` seeded) or pre-import project | Demo project or empty study queue | [doc SRC-003] |
| Typical | Active project | Split study list + abstract/PDF + tags/filters | [doc SRC-007], [doc SRC-009] |
| Plan-gated | `Basic` Free user clicking AI screening / AI extraction / `Assign to user` | `Silvi Plus` feature gate | [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| No permission | Non-owner viewing `Filters -> Suggestions` | AI suggestions hidden for non-owners | [doc SRC-015] |

## Not tested
- Live authenticated `app.silvi.ai` DOM, keyboard shortcuts, and PDF highlight bounding-box APIs (`Q-001`, `Q-004`).
