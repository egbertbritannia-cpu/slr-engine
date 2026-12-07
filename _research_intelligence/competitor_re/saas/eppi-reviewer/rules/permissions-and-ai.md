# Business Rules: Permissions & AI Governance (EPPI-Reviewer)

### R-008 Active Seat Requirement for Shared Collaborators
- **Given** a shareable review (`£35/mo`) `[doc SRC-001]`
- **When** inviting a collaborator via Account Manager
- **Then** every invited participant MUST hold an active `£10/mo` user subscription in order to collaborate `[doc SRC-001]`.

### R-009 Quasi-Real-Time Commit & Connection Drop Notification
- **Given** an active browser session in EPPI-Reviewer `[doc SRC-002]`
- **When** coding or metadata changes are made
- **Then** entries commit quasi-real-time to central SQL Server, and loss of connectivity surfaces a bottom-screen warning notification to prevent silent data loss `[doc SRC-002]`.

### R-010 EU-Only Data Residency & Double Encrypted Backups
- **Given** EPPI-Reviewer production and backup infrastructure `[doc SRC-002]`
- **When** storing review data and daily point-in-time logs
- **Then** production resides in Azure West Europe (Netherlands) with encrypted backups in both West Europe and North Europe (Ireland), keeping all data under EU jurisdiction `[doc SRC-002]`.

### R-011 API & EPPI Visualiser Rate-Limiting (V6.18.1.0)
- **Given** requests to EPPI-Reviewer APIs or `EPPI Visualiser` since V6.18.1.0 `[doc SRC-004]`
- **When** traffic exceeds operational thresholds
- **Then** server-side rate-limiting throttles requests to preserve stability and interoperability `[doc SRC-004]`.

### R-012 LLM Model Allowlist & Evaluation Workflow (V6.18.0.0 - V6.18.1.0)
- **Given** automated coding using LLMs (`V6.18.1.0`) `[doc SRC-004]`, `[doc SRC-005]`
- **When** selecting a model and validating coding accuracy
- **Then** supported models include newly added `GPT 5.6 terra`, `GPT 5.6 luna`, `Claude Fable 5`, `Claude Haiku 4.5`, and `Llama 3.3`, paired with the `Evaluate LLM` tool `[doc SRC-004]`, `[doc SRC-005]`.

### R-013 Clean-Room FSL-1.1-MIT License Boundary
- **Given** UCL EPPI-Centre's `FSL-1.1-MIT` license on the public `ER4` repository (and proprietary ML/`EPPI-Mapper` components) `[doc SRC-008]`
- **When** designing clean-room parity features in `slr-engine`
- **Then** commercial direct-competitor reuse of ER4 source files within 2 years is prohibited, so `slr-engine` implements independent Python/SQLite workflows strictly from public behavioral specs `[doc SRC-008]`.
