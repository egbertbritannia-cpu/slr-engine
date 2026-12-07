# S-013 Synthesis Hub (PRISMA, Sunburst, Quantitative, NMA)
Features: F-004, F-017, F-018, F-019 · URL: `/nests/:id/synthesis` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Publicly shareable, embeddable interactive synthesis portal rendering live PRISMA 2009/2020 flowcharts (up to 1200 DPI + QR share), Qualitative `Sunburst`/`Dendrogram` diagrams, Quantitative `Summary` (Random/Fixed Effects) & `Distribution` scatterplots, automated `Explore NMA` (Odds Ratio matrix, $I^2$, Forest Plots, SUCRA, Funnel Plots), and Critical Appraisal Stoplight charts [doc SRC-012], [doc SRC-013], [doc SRC-016], [doc SRC-017], [doc SRC-018].

## Entry points
- `Synthesis` link in `C-001` or public/org share URL.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Visualization Canvas | `Qualitative Synthesis` (Sunburst/Dendrogram), `Quantitative Synthesis` (Summary/Distribution/NMA), `PRISMA`, `Critical Appraisal`, `Dashboard` | C-007 | [doc SRC-012], [doc SRC-016], [doc SRC-017], [doc SRC-018] |
| 2 | Synthesis Filter & Share Bar | Global Synthesis Filters, `Share` link/QR/embed, high-DPI download | C-008, C-006 | [doc SRC-012], [doc SRC-016] |
| 3 | Study Drill-Down Drawer | Associated studies (hides Full Texts/Supplements unless Nest is private/protected & enabled) | C-003 | [doc SRC-016] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Public Nest | Nest visibility = Public | Full Texts & Supplements hidden in drill-down drawer | [doc SRC-016] |
| Pinned Version | `Synthesis Version` selected in `S-014` | Renders frozen snapshot despite ongoing AutoLit edits | [doc SRC-008] |

## Rules
- R-022, R-023, R-024, R-025 [doc SRC-008], [doc SRC-012], [doc SRC-016], [doc SRC-018].

## Not tested
- Live interactive canvas FPS with 500+ studies and Funnel Plot rendering details (L4 observe-only).
