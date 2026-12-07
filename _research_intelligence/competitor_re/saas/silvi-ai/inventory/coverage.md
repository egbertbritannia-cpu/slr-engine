# Coverage

Values: `todo`, `partial`, `done`, `blocked`, `n/a`. L4 observe-only coverage (`SRC-001`..`SRC-015`).

| Feature | Anatomy | States | Interactions | Rules | Data | Network | Keyboard and a11y | Persistence | Design | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| F-001 Auth & Billing | done | partial | partial | done | done | n/a | blocked | partial | done | `app.silvi.ai/login`, Stripe, GDPR (`SRC-001`, `SRC-002`) |
| F-002 Onboarding & Projects | partial | partial | partial | done | done | n/a | blocked | partial | partial | `Demo Asthma Review` (`SRC-003`) |
| F-003 Search & Import | partial | partial | partial | done | done | n/a | blocked | partial | partial | PubMed/OpenAlex/ERIC/RIS + plugin (`SRC-004`, `SRC-005`) |
| F-004 Deduplication | partial | partial | partial | done | done | n/a | blocked | partial | partial | Auto-dedup + unmerge (`SRC-006`) |
| F-005 Bulk Screening | partial | partial | partial | done | done | n/a | partial | partial | partial | `Ctrl+Click` / `Shift+Down` (`SRC-007`) |
| F-006 AI Screening | partial | partial | partial | done | done | n/a | blocked | partial | partial | Explicit criteria + Owner-only suggestions (`SRC-008`, `SRC-015`) |
| F-007 Full-Text Retrieval | partial | partial | partial | done | done | n/a | blocked | partial | partial | Auto OA + library proxy + DOI edit (`SRC-013`, `SRC-014`) |
| F-008 Manual PDF Extraction | partial | partial | partial | done | done | n/a | partial | partial | partial | Highlight-to-tag `Enter` (`SRC-009`) |
| F-009 AI PDF Extraction | partial | partial | partial | done | done | n/a | blocked | partial | partial | Click-tag-to-paragraph + `Approve` (`SRC-010`) |
| F-010 Blinding & Assignment | partial | partial | partial | done | done | n/a | blocked | partial | partial | `Settings -> Blinding` & `Assign to user` (`SRC-011`) |
| F-011 Critical Appraisal | partial | partial | partial | done | done | n/a | blocked | partial | partial | `RoB2`/`AMSTAR2`/`NOS` + AI rationale (`SRC-012`) |
| F-012 Analysis & Plotting | partial | partial | partial | done | done | n/a | blocked | partial | partial | Sub-tables, plots, CSV/Excel (`SRC-009`, `SRC-014`) |
| F-013 PRISMA Reporting | partial | partial | partial | done | n/a | n/a | blocked | partial | partial | PRISMA chart (`SRC-001`) |
| F-014 Evidence Library | done | n/a | n/a | done | n/a | n/a | n/a | n/a | done | Enterprise service (`SRC-001`) |
