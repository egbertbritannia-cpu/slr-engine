# Coverage

Values: `todo`, `partial`, `done`, `blocked`, `n/a`. L4 observe-only coverage (`SRC-001`..`SRC-015`).

| Feature | Anatomy | States | Interactions | Rules | Data | Network | Keyboard and a11y | Persistence | Design | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| F-001 Auth & Billing | done | partial | partial | done | done | n/a | blocked | partial | done | `picoportal.net/Account/Login` & pricing (`SRC-002`, `SRC-003`) |
| F-002 Project & Workflows | partial | partial | partial | done | done | n/a | blocked | partial | partial | 5 workflows per stage (`SRC-005`) |
| F-003 Collaboration & RBAC | partial | partial | partial | done | done | n/a | blocked | partial | partial | 8-role hierarchy & `ARCTIC` (`SRC-007`) |
| F-004 Search & Import | partial | partial | partial | done | done | n/a | blocked | partial | partial | 15+ formats + batch audit (`SRC-008`) |
| F-005 Deduplication | partial | partial | partial | done | done | n/a | blocked | partial | partial | Confidence tiers (`SRC-008`) + 2026 benchmark (`SRC-014`) |
| F-006 Screening & ARCTIC | partial | partial | partial | done | done | n/a | partial | partial | partial | `Y`/`M`/`X`/Arrows, `Auto Advance`, PICO highlights (`SRC-009`) |
| F-007 Full-Text & Triage | partial | partial | partial | done | done | n/a | blocked | partial | partial | `LibKey` + `Full-Text Triage` (`SRC-006`, `SRC-009`) |
| F-008 Risk of Bias | partial | partial | partial | done | done | n/a | blocked | partial | partial | Domains, Sets/Tabs, green-check autosave (`SRC-010`) |
| F-009 Data Extraction | partial | partial | partial | done | done | n/a | blocked | partial | partial | 4 question types, Domains, Sets/Tabs (`SRC-010`) |
| F-010 Ask AI (LLM) | partial | partial | partial | done | done | n/a | blocked | partial | partial | Support-triggered batch Ask AI (`SRC-010`) |
| F-011 PRISMA 2020 | partial | partial | partial | done | n/a | n/a | blocked | partial | partial | PNG/JPEG/PDF + `PRISMA2020` CSV + AI prose (`SRC-011`) |
| F-012 Snowball & Exports | partial | partial | partial | done | done | n/a | blocked | partial | partial | Email + Export Dashboard (`SRC-011`) |
| F-013 Preferences & Blinding | partial | partial | partial | done | done | n/a | blocked | partial | partial | `Remove Non-RCTs`, Judicator/Reviewer privacy (`SRC-006`) |
| F-014 Individual (ScholarIQ) | done | partial | partial | done | n/a | n/a | blocked | n/a | done | Natural language search + Ask Your Data (`SRC-002`) |
| F-015 Living Reviews | partial | partial | partial | done | done | n/a | n/a | partial | n/a | COKA case study + `ARCTIC` (`SRC-004`, `SRC-007`) |
