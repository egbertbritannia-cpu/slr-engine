# Recon Map: Silvi AI

## Core Loop
Modern AI-native systematic review SPA (`https://app.silvi.ai/`) emphasizing **minimal-seed explicit-criteria AI screening** and **highlighted-PDF-grounded AI extraction**: **Create Project -> Import via PubMed/OpenAlex/ERIC/RIS or `Save to Silvi` Extension -> Auto-Dedup -> Bulk & AI Screening (`>=1` include + `>=1` exclude seed) -> Full-Text Split-View PDF + `Text`/`Numeric`/`Category` Tag Extraction (`Let AI extract` -> Jump to Paragraph -> `Approve`) -> Critical Appraisal (`RoB2`/`AMSTAR2`/`NOS`) -> In-App Analysis Tables, Plots & PRISMA** (`[doc SRC-003]`, `[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Stack & Business Model (Observed)
- **Marketing & Docs**: Framer React site (`silvi.ai`, `framerusercontent.com`), app hosted at `app.silvi.ai` (`[doc SRC-001]`).
- **Company & Compliance**: Silvi.ai ApS (Denmark), GDPR compliant, Stripe billing, 3-month soft-delete retention (`[doc SRC-002]`).
- **Pricing**: `Basic` Free; `Plus Individual` €19/mo (€230/yr, 1 seat); `Plus Team` €55/mo (€660/yr, 5 seats); institutional university site licenses (DTU, CBS, UC Syd) (`[doc SRC-001]`).

## Screen Inventory (`S-001`..`S-012`)
`S-001` Public/Docs, `S-002` Login/Signup, `S-003` Projects Dashboard, `S-004` Import Studies Modal, `S-005` Title & Abstract Screening, `S-006` AI Screening Config, `S-007` Full-Text PDF & Tagging, `S-008` Tags Manager Modal, `S-009` Risk of Bias (`RoB2`/`AMSTAR2`/`NOS`), `S-010` Analysis Tables/Plots/PRISMA, `S-011` Project Settings & Blinding, `S-012` `Save to Silvi` Chrome Extension.

## User Flows (`FL-001`..`FL-005`)
- `FL-001` Signup -> Demo review -> Create project -> Direct PubMed/OpenAlex/ERIC or extension import (~5 clicks `[doc SRC-003]`)
- `FL-002` Filter duplicates -> Bulk screen (`Ctrl+Click` / `Shift+Down`) with simultaneous abstracts (~4 clicks/batch `[doc SRC-007]`)
- `FL-003` Seed `1+` include / `1+` exclude -> Define exclusion criterion prompts -> `Screen studies` -> Owner filters `Suggestions` -> `Use AI decisions` (~6 clicks `[doc SRC-008]`, `[doc SRC-015]`)
- `FL-004` Create `Text`/`Numeric`/`Category` tags with prompt descriptions -> `Let AI extract` -> Click tag to jump to PDF paragraph -> `Approve` (~4 clicks/paper `[doc SRC-010]`)
- `FL-005` Run `RoB2`/`AMSTAR2`/`NOS` appraisal -> Review AI signaling rationale -> Open `Analysis` tables/plots & export CSV/Excel (~5 clicks `[doc SRC-009]`, `[doc SRC-012]`)

## Reusable Components (`C-001`..`C-005`)
- `C-001` Left Taskbar Navigation (`Title-Abstracts`, `Full Text`, `Analysis`, `Settings`)
- `C-002` Multi-Select Study List & Simultaneous Abstract Dock (`Bulk View`, `Assign to user`)
- `C-003` Three-Class Screening Filter Popover (`Decisions`, `Your Work`, Owner-only `Suggestions`)
- `C-004` Highlight-Anchored PDF Viewer & Tag Sidebar (`Text`/`Numeric`/`Category`)
- `C-005` In-App Analysis Data Table & Plot Builder

## Size Estimate
**L (a quarter)** — Interactive PDF text/coordinate highlight anchoring, multi-database URL/API fetchers, browser extension proxy PDF capture, RoB2/AMSTAR2/NOS state engines, and real-time multi-user blinding require substantial engineering.
