# Rules: Screening & Conflict Resolution

### R-007 Screening Decision Logic Generator converts narrative criteria into promptless question trees
- Given a project team enters narrative eligibility criteria on `S-007` (or `S-010`)
- When running the Screening Decision Logic Generator
- Then it produces single-concept screening questions with explicit `Yes`, `No`, and `Unclear` branches mapped to inclusion, exclusion (with linked exclusion reason), or unclear outcomes, requiring team review/approval before AI execution
- Evidence: [doc SRC-003], [doc SRC-004]
- Feature: F-006 · Screen: S-007

### R-008 Task distribution requires valid screening instructions and reviewer count
- Given a project manager opens `S-007`
- When screening instructions have not been uploaded/configured OR double screening is selected with fewer than 2 project users
- Then the `Screening Tasks` distribution button remains disabled
- Evidence: [doc SRC-020]
- Feature: F-007 · Screen: S-007

### R-009 Automated task distribution is irreversible once enabled
- Given a project manager configures `Screening Tasks` (`C-007`)
- When switching from default `Non-automated` (manual per-batch distribution) to `Automated` distribution
- Then every subsequent RIS batch is auto-distributed per the chosen strategy (`Proportional`, `Individual` with padlock unlock, or `Open pool`), and the `Automated` setting cannot be turned off afterward
- Evidence: [doc SRC-020]
- Feature: F-007 · Screen: S-007

### R-010 Modifying screening instructions reprocesses only unstarted tasks
- Given screening tasks have already been distributed
- When a manager creates a new instruction version (`v1.9.0`) or updates instructions
- Then tasks that have not yet been started are reprocessed with the latest instruction version while completed/in-flight decisions remain intact
- Evidence: [doc SRC-014]
- Feature: F-006 · Screen: S-007

### R-011 Focus Mode auto-reranks active learning queue whereas Reference List requires manual `Apply Ranking`
- Given Record Prioritization is active during TiAb screening
- When a reviewer makes screening decisions in Focus Mode (`S-008`) vs Reference List view (`C-002`)
- Then Focus Mode automatically updates relevance ranking on the fly, whereas Reference List view preserves static order until the user explicitly clicks `Apply Ranking`
- Evidence: [doc SRC-019]
- Feature: F-008 · Screen: S-008

### R-012 Explicit `Send decision` batch commit publishes and locks researcher decisions
- Given a reviewer marks `Include` (`A`), `Exclude` (`1-9`), or `Postpone` in `S-008`
- When the reviewer has not yet clicked `Send decision`
- Then decisions remain private drafts (invisible to the project manager and excluded from conflict detection); clicking `Send decision` publishes them, triggers conflict checks, and permanently locks them from researcher edits (only Manager mode can override via References panel)
- Evidence: [doc SRC-019]
- Feature: F-009 · Screen: S-008

### R-013 `IN vs OUT` conflict resolution supports human adjudication or status-based auto-resolution
- Given double screening produces an `Include` vs `Exclude` disagreement
- When conflict resolution runs under `Automatic` (current + future) or `Non-automatic` (current batch only) management
- Then conflicts are either routed back to original/other researchers or auto-resolved to a configured status (`Include` or `Exclude`)
- Evidence: [doc SRC-017]
- Feature: F-010 · Screen: S-007

### R-014 `OUT vs OUT` conflicts auto-resolve via prioritized exclusion-reason hierarchy
- Given two reviewers both exclude a record but select different exclusion reasons
- When `OUT vs OUT` auto-resolution is set to hierarchy mode
- Then the system resolves the conflict deterministically by selecting the higher-priority exclusion reason from the manager-configured hierarchy
- Evidence: [doc SRC-017]
- Feature: F-010 · Screen: S-007

### R-015 External PDF retrieval enforces a manual upload security boundary
- Given a study lacks an attached full-text PDF in `S-009`
- When the user clicks `Open PDF` (OpenAlex) or uses Article Galaxy
- Then retrieval occurs externally outside Laser AI (browser download or email delivery) and the user manually uploads the PDF back into Laser AI, preserving FedRAMP LI-SaaS / SOC 2 / ISO 27001 network isolation
- Evidence: [doc SRC-008]
- Feature: F-011 · Screen: S-009

### R-016 Filename auto-matching enforces strict naming, 60-page cap, and text-PDF check
- Given a batch of PDFs is uploaded in `S-009`
- When Laser AI runs automatic PDF-to-reference matching
- Then it requires `AuthorName-Year-Title.pdf` hyphen-separated naming, skips PDFs exceeding 60 pages or containing image-only scans, and routes unmatched files to manual linking
- Evidence: [doc SRC-025]
- Feature: F-011 · Screen: S-009

### R-017 Full-Text AI screening omits prioritization and abstract formatting and supports early-exclusion ordering
- Given Full-Text screening (`S-010`) is configured
- When the Decision Logic Executor evaluates attached PDFs
- Then Record Prioritization and Abstract Formatting are disabled, and a record may be flagged for exclusion as soon as the earliest-ordered criterion satisfies an exclusion rule
- Evidence: [doc SRC-004]
- Feature: F-013 · Screen: S-010
