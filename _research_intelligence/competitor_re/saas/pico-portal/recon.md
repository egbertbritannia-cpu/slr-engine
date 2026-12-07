# Recon Map: PICO Portal

## Core Loop
Enterprise-grade biomedical SLR platform (`picoportal.net`, plus `Individual` formerly ScholarIQ) powered by `ARCTIC` ML prioritization and `Ask AI`: **Create Project & Configure Per-Stage Workflow (`Single`/`Single+QC`/`Dual`/`Dual+Principal`/`Calibration`) -> Upload 15+ Citation Formats -> Confidence-Tiered Dedup -> PICO-Highlighted Screening (`Y`/`M`/`X` + `Auto Advance` + 40/60/100 batches) -> LibKey/PDF + Study-Type Triage -> Domain/Set/Tab RoB & Data Extraction -> PRISMA 2020 (Beta) + Snowball & Email Exports** (`[doc SRC-005]`–`[doc SRC-011]`).

## Stack & Pricing (Observed)
- **Web App**: ASP.NET MVC/Razor (`.net/Account/Login`, `/iq/Billing/...`) hosted on Azure/AWS (`[doc SRC-001]`, `[inf] Q-001`); public Astro marketing/docs site on `picoportal.org` (`[doc SRC-001]`).
- **Pricing**: Free academic tier (work/school email, restricted `Ask AI` & support); `Individual` 14-day trial ($0), Single User ($29/mo, 10k articles), Team ($49/mo); Enterprise annual unlimited projects/citations/collaborators (`[doc SRC-002]`).

## Screen Inventory (`S-001`..`S-013`)
`S-001` Public/Docs, `S-002` Auth/Billing, `S-003` Dashboards (`Manage Projects` / `Main` / `My Articles`), `S-004` Setup/Preferences/Criterion, `S-005` Upload & Batches, `S-006` Duplicates, `S-007` Screening & Full-Text, `S-008` Full-Text Triage, `S-009` Risk of Bias, `S-010` Data Extraction, `S-011` PRISMA 2020, `S-012` Downloads/Export Dashboard, `S-013` Individual (ScholarIQ).

## User Flows (`FL-001`..`FL-005`)
- `FL-001` Create project, assign 8-role team, configure per-stage workflows & PICOS criteria (~7 clicks `[doc SRC-005]`, `[doc SRC-007]`)
- `FL-002` Upload 15-format citation batches, inspect errors, resolve low-confidence duplicates (`Make Primary`) (~5 clicks `[doc SRC-008]`)
- `FL-003` Screen abstracts in 40/60/100 batches with PICO highlights, `Auto Advance`, and `Y`/`M`/`X` hotkeys; Judicator resolves conflicts (~2 clicks/paper `[doc SRC-009]`)
- `FL-004` Run Full-Text Triage, view LibKey/PDF, configure Domain + repeating Set/Tab RoB & Extraction forms, and trigger Support Ask AI (~8 clicks `[doc SRC-009]`, `[doc SRC-010]`)
- `FL-005` Export PRISMA 2020 PNG/PDF/CSV + Study Selection AI + Snowball & Excel reports (`Export Dashboard`) (~4 clicks `[doc SRC-011]`)

## Reusable Components (`C-001`..`C-005`)
- `C-001` Role-Adaptive Dashboard Metric Cards & `ARCTIC` Feed
- `C-002` Screening Toolbar (`Auto Advance`, `Highlights`, `View Criteria`, `CiteID`, `Y`/`M`/`X` Dock)
- `C-003` Hierarchical `Domain` / Repeating `Set` & `Tab` Form Builder
- `C-004` Split PDF Viewer + Green-Check Autosave Question Pane
- `C-005` Async Email / `Export Dashboard` Report Generator

## Size Estimate
**L–XL (a quarter+)** — 8-role RBAC across 5 workflows per stage, LibKey proxy integration, hierarchical Domain/Set/Tab form builder, `ARCTIC` real-time ML ranking, and Snowball citation engine represent substantial surface area.
