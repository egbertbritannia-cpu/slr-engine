# S-012 Save to Silvi Browser Extension
Features: F-003, F-007 · URL: `Chrome Extension Popup` · Status: draft

## Purpose
Browser extension popup detecting PubMed/ERIC/OpenAlex search pages or publisher PDF pages via institutional library access, selecting target Silvi project, and clicking `Save to Silvi` (`[doc SRC-004]`, `[doc SRC-014]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-003]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Project selector & Save | Dropdown of user Silvi projects + `Save to Silvi` action | — | [doc SRC-004] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Fresh account (`Demo Asthma Review` seeded) or pre-import project | Demo project or empty study queue | [doc SRC-003] |
| Typical | Active project | Split study list + abstract/PDF + tags/filters | [doc SRC-007], [doc SRC-009] |
| Plan-gated | `Basic` Free user clicking AI screening / AI extraction / `Assign to user` | `Silvi Plus` feature gate | [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| No permission | Non-owner viewing `Filters -> Suggestions` | AI suggestions hidden for non-owners | [doc SRC-015] |

## Not tested
- Live authenticated `app.silvi.ai` DOM, keyboard shortcuts, and PDF highlight bounding-box APIs (`Q-001`, `Q-004`).
