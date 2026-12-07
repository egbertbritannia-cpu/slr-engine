# Clone requirements: Covidence
Updated: 2026-12-06 · Status: L4-complete

## Problem and users
Academic and clinical systematic review teams needing PRISMA-compliant dual-blind screening, conflict adjudication, and structured data extraction without `$339-$907/yr` SaaS lock-in (`[doc SRC-001]`).

## Launch blockers

| Barrier | Severity | Owner | Start by |
|---|---|---|---|
| BR-001 | moat | Product/Distribution | Local-first positioning avoids institutional sales gate |
| BR-002 | adds lead time | AI Engineering | Clean-room active learning already implemented in `slr-engine` |
| BR-003 | blocks feature | Ingestion/Documents | Support OA fetch + local PDF import |

## Core loop
Protocol/Criteria -> Import & Auto-Dedup -> Blind T&A Screening (`Most relevant` + keyword highlights) -> Conflict Resolution -> Full-Text Review (mandatory exclusion reasons) -> Studification + Split-Pane Extraction/RoB + Consensus -> PRISMA + Audit Export.

## Scope by priority

| Priority | Feature | Rules | Screens | Notes |
|---|---|---|---|---|
| P1 | F-002, F-003, F-004, F-008, F-009, F-011, F-012, F-013, F-014 | R-002..R-013 | S-002..S-007 | Core PRISMA & consensus pipeline |
| P2 | F-001, F-005, F-006, F-007, F-010, F-015 | R-001, R-006, R-007, R-009 | S-001..S-006 | Active learning, RCT filter, studification |
| P4 | F-016 | R-010 | S-001 | Cloud team roles (skip in local-first `slr-engine`) |

## Non-goals
- Cloud multi-tenant billing, SAML SSO, and Veritas proprietary Cochrane partner portal (`[doc SRC-001]`, `[doc SRC-002]`).

## Data model
See `data-model/erd.mmd`, `data-model/schema.sql`, and `data-model/types.ts`.

## Build order
1. Local persistence + immutable audit log (`slr-engine` SQLite WAL baseline).
2. Studification (`Study` <-> `Reference` grouping) and keyboard-accelerated T&A screening (`SCR-04`).
3. Side-by-side PDF viewer + quote-verified extraction (`SCR-05`, `SCR-07`).
4. Graphical PRISMA 2020 SVG export + RoB 2 / ROBINS-I templates (`SCR-13`, `SCR-07`).
