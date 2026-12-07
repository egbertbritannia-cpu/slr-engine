# S-001 Public Site, Pricing & Docs
Features: F-001 · URL: `https://picoportal.org/, /features/, /pricing/, /docs/` · Status: draft

## Purpose
Astro-powered public marketing site, pricing comparison, 32 PICO Portal docs + 2 Individual docs, case studies, and May 2021 privacy policy (`[doc SRC-001]`–`[doc SRC-004]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Top nav & footer | `Features`, `Plans`, `Services`, `Case Studies`, `Library`, `About`, `Log In` | — | [doc SRC-001] |
| 2 | Docs portal | 32 articles across 8 categories + FAQs | — | [doc SRC-005] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).
