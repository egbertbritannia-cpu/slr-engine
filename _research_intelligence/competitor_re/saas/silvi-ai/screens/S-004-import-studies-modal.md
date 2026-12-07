# S-004 Import Studies Modal
Features: F-003 · URL: `Import Studies modal [inf] Q-001` · Status: draft

## Purpose
Choose `Scientific database` (`PubMed` query string, `OpenAlex` URL, `ERIC` URL) or upload `RIS` file (`WoS`, `Scopus`, `Ovid`, `Cochrane`, `EndNote`, `Mendeley`, `Zotero`) (`[doc SRC-005]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-003]`, `[doc SRC-007]`, `[doc SRC-009]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Source picker | `Scientific database` (PubMed/OpenAlex/ERIC) vs `RIS` upload | C-001 | [doc SRC-005] |
| 2 | Fetch controls | Search query/URL input, `Save` -> `Fetch` | — | [doc SRC-003], [doc SRC-005] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Fresh account (`Demo Asthma Review` seeded) or pre-import project | Demo project or empty study queue | [doc SRC-003] |
| Typical | Active project | Split study list + abstract/PDF + tags/filters | [doc SRC-007], [doc SRC-009] |
| Plan-gated | `Basic` Free user clicking AI screening / AI extraction / `Assign to user` | `Silvi Plus` feature gate | [doc SRC-008], [doc SRC-010], [doc SRC-011] |
| No permission | Non-owner viewing `Filters -> Suggestions` | AI suggestions hidden for non-owners | [doc SRC-015] |

## Not tested
- Live authenticated `app.silvi.ai` DOM, keyboard shortcuts, and PDF highlight bounding-box APIs (`Q-001`, `Q-004`).
