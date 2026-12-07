# Features

Priority: P1 named by the user, P2 core loop, P3 data model completeness, P4 collaboration, P5 admin and settings.

| ID | Area | Feature | Plan | Priority | Screens | Barriers | Status | Source |
|---|---|---|---|---|---|---|---|---|
| F-001 | Auth & Terms | User registration, email/password login, password reset & JKI Terms gate | Free | P4 | S-001, S-002 | BR-001 | partial | [doc SRC-001], [doc SRC-003] |
| F-002 | Project Setup | Create Systematic Review or Systematic Map (PICO/PIT/PO) & invite unlimited team members (`RC`/`RM`) | Free | P2 | S-003, S-004 | BR-003 | partial | [doc SRC-001], [doc SRC-007] |
| F-003 | Protocol | Modular protocol section upload/entry and single-document compiler (`.docx`/`.xlsx`/`.pdf`) | Free | P2 | S-005 | BR-001 | partial | [doc SRC-006], [doc SRC-007] |
| F-004 | Search & Import | Associate search strings with sources and upload RIS `.txt` batches (`select` toggle) | Free | P1 | S-006 | BR-002 | partial | [doc SRC-002], [doc SRC-007] |
| F-005 | Deduplication | Automated duplicate detection & merged reference list reconciliation | Free | P1 | S-006, S-007 | BR-002 | partial | [doc SRC-001], [doc SRC-002] |
| F-006 | Pilot Calibration | Selection criteria builder + random-sample Cohen's kappa ($\kappa$) consistency check | Free | P2 | S-008 | BR-003 | partial | [doc SRC-006], [doc SRC-007] |
| F-007 | Screening | Allocated independent/parallel screening (Title, Abstract, Full-Text) & conflict resolution | Free | P2 | S-009 | BR-003, BR-004 | partial | [doc SRC-006], [doc SRC-007] |
| F-008 | PDF & Study Split | Bulk PDF upload (~500 files/batch) and Article-to-Study (`1:N`) extraction (`Select studies from papers`) | Free | P2 | S-009, S-010 | BR-005 | partial | [doc SRC-001], [doc SRC-002] |
| F-009 | Data Extraction | Custom extraction schema + online entry + `.xlsx` offline round-trip upload/download | Free | P1 | S-011 | BR-001 | partial | [doc SRC-006], [doc SRC-007] |
| F-010 | Critical Appraisal | Bias/validity rubric & judgement levels co-displayed with marked extracted metadata columns | Free | P3 | S-012 | BR-003 | partial | [doc SRC-006], [doc SRC-007] |
| F-011 | Export & PRISMA | Auto-generated PRISMA `.docx` flow diagram, stage `.xlsx` logs, deduplicated RIS & synthesis upload | Free | P1 | S-013 | BR-001 | partial | [doc SRC-006], [doc SRC-007] |
| F-012 | Public Registry | Opt-in public Evidence Synthesis Database (`1,768` records) with protocol/final review downloads | Free | P5 | S-001, S-013 | BR-006 | partial | [doc SRC-004], [doc SRC-007] |
| F-013 | Sandbox Hosting | Dedicated public test instance (`test.cadima.info`) with 3-month auto-deletion | Free | P5 | S-002 | BR-006 | partial | [doc SRC-004], [doc SRC-010] |
| F-014 | Ops & Backup | Daily 18:00 CET/CEST MySQL backup (6-month retention, ~15 min performance impact) | Free | P5 | S-001 | BR-006 | partial | [doc SRC-002], [doc SRC-006] |
