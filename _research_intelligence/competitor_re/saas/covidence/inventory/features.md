# Features

Priority: P1 named by the user, P2 core loop, P3 data model completeness, P4 collaboration, P5 admin and settings.

| ID | Area | Feature | Plan | Priority | Screens | Barriers | Status | Source |
|---|---|---|---|---|---|---|---|---|
| F-001 | Setup | Review setup, eligibility criteria & PICOS/PECOS/PCC highlights | All | P2 | S-001, S-002 | - | partial | [doc SRC-010] |
| F-002 | Import | Bibliographic import (RIS, CSV, PubMed XML, EndNote, Zotero, Mendeley, CRS) & undo import | All | P1 | S-002 | - | partial | [doc SRC-005] |
| F-003 | Dedup | Automated duplicate detection & quarantine + manual duplicate marking | All | P1 | S-002 | - | partial | [doc SRC-004] |
| F-004 | Screening | Blinded dual Title & Abstract screening (`Yes`/`No`/`Maybe`) with mobile view | All | P1 | S-003 | - | partial | [doc SRC-003] |
| F-005 | AI Screening | Active learning "Most relevant" sort (>=25 votes, 100..150k cap) | All | P2 | S-003 | - | partial | [doc SRC-008] |
| F-006 | AI Screening | Cochrane RCT Classifier (tagging & reversible pre-screening auto-exclude) | Health/Cochrane | P2 | S-002, S-003 | BR-002 | partial | [doc SRC-009] |
| F-007 | AI Screening | LLM-suggested inclusion/exclusion highlight keywords | All | P2 | S-003 | - | partial | [doc SRC-010] |
| F-008 | Full Text | Open-access auto-fetch, bulk PDF import (Zotero/EndNote) & full-text screening with exclusion reasons | All | P1 | S-004 | BR-003 | partial | [doc SRC-005] |
| F-009 | Conflicts | Conflict detection & resolution queue (`Yes`/`No`/`Maybe` disagreements) | All | P1 | S-005 | - | partial | [doc SRC-003] |
| F-010 | Studification | Merging & un-merging multiple references into canonical Study records | All | P2 | S-006 | - | partial | [doc SRC-006] |
| F-011 | Extraction | Extraction 1 (Cochrane PICO/Arms/Outcomes) & Extraction 2 (custom tables & live template updates) | All | P1 | S-006 | - | partial | [doc SRC-013] |
| F-012 | AI Extraction | LLM extraction suggestions (study characteristics & intervention arms) with verbatim PDF quote | All | P1 | S-006 | - | partial | [doc SRC-011] |
| F-013 | Quality | Quality Assessment / Risk of Bias (Cochrane RoB 1 & customizable NOS/CASP/MMAT judgements) + consensus | All | P1 | S-006 | - | partial | [doc SRC-014] |
| F-014 | Export | Real-time PRISMA flowchart, CSV/Excel/RIS exports, Cohen's kappa IRR & RevMan Web export | All | P1 | S-007 | - | partial | [doc SRC-015] |
| F-015 | Snowballing | Tracking and PRISMA reporting of snowballed references | All | P2 | S-002, S-007 | - | partial | [doc SRC-007] |
| F-016 | Admin | Team settings, role rules (template/1st reviewer/consensus) & institutional license management | Paid/Inst | P4 | S-001 | BR-001 | partial | [doc SRC-014] |
