# Coverage

Values: `todo`, `partial`, `done`, `blocked`, `n/a`. L4 observe-only coverage from public docs (`SRC-001`..`SRC-010`).

| Feature | Anatomy | States | Interactions | Rules | Data | Network | Keyboard and a11y | Persistence | Design | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| F-001 Auth & Terms | done | partial | partial | done | done | n/a | blocked | partial | done | Public DOM observed (`SRC-001`, `SRC-003`) |
| F-002 Review Setup | partial | partial | partial | done | done | n/a | blocked | partial | partial | Authenticated screens blocked at L4 (`SRC-007`) |
| F-003 Protocol | partial | partial | partial | done | done | n/a | blocked | partial | partial | `DOCX`/`XLSX`/`PDF` blocks documented (`SRC-006`, `SRC-007`) |
| F-004 Search & RIS | partial | partial | partial | done | done | n/a | blocked | partial | partial | RIS `.txt` & `select` box rules (`SRC-002`) |
| F-005 Deduplication | partial | partial | partial | done | done | n/a | blocked | partial | partial | `Q-003` exact dedup thresholds open |
| F-006 Kappa Check | partial | partial | partial | done | done | n/a | blocked | partial | partial | `RC` finalizes criteria after kappa (`SRC-007`) |
| F-007 Screening | partial | partial | partial | done | done | n/a | blocked | partial | partial | T/Ab/FT stages & conflicts (`SRC-006`, `SRC-008`) |
| F-008 PDF & Study Split | partial | partial | partial | done | done | n/a | blocked | partial | partial | 1:N article-to-study split (`SRC-002`, `SRC-006`) |
| F-009 Data Extraction | partial | partial | partial | done | done | n/a | blocked | partial | partial | Online + `.xlsx` offline round-trip (`SRC-007`) |
| F-010 Critical Appraisal | partial | partial | partial | done | done | n/a | blocked | partial | partial | Co-displayed extracted data (`SRC-006`) |
| F-011 Export & PRISMA | partial | partial | partial | done | done | n/a | blocked | partial | partial | PRISMA `.docx`, `.xlsx`, RIS (`SRC-006`, `SRC-007`) |
| F-012 Public Registry | done | partial | partial | done | done | n/a | blocked | partial | done | 1,768 public syntheses observed (`SRC-004`) |
| F-013 Sandbox Hosting | partial | partial | partial | done | n/a | n/a | blocked | partial | n/a | 3-month auto-purge on `test.cadima.info` (`SRC-004`, `SRC-010`) |
| F-014 Ops & Backup | n/a | n/a | n/a | done | n/a | n/a | n/a | done | n/a | Daily 18:00 CET/CEST 15-min backup (`SRC-002`) |
