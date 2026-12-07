# Rules: Governance, Living Reviews, Results & Reporting

### R-023 Two-tier Org + Project RBAC decouples organizational asset custody from per-project permissions
- Given a user holds an Organization role (`Owner`, `Administrator`, `Library manager`, `Data manager`, `Member`)
- When that user is assigned to a specific project
- Then `Member` sees only assigned projects (and may be promoted to Project `Manager` inside a project), `Senior researcher` cannot view history logs or manage members, `Librarian` and `Visitor` cannot receive screening/extraction tasks, and `Owner` can customize per-role task permissions
- Evidence: [doc SRC-007], [doc SRC-023]
- Feature: F-001 · Screen: S-003

### R-024 PRISMA Flow Diagram auto-populates screening counts and recalculates duplicates from manual DB totals
- Given screening decisions exist in a project
- When a user opens the PRISMA Flow Diagram in `S-013` and inputs database search hit counts plus non-database record counts
- Then Laser AI auto-populates screened/excluded-by-reason/sought/not-retrieved/included counts, automatically recalculates deduplicated counts, allows stage renaming, and exports SVG or JPG
- Evidence: [doc SRC-010]
- Feature: F-020 · Screen: S-013

### R-025 Flexible Extraction Analysis enforces field type casting (`A` vs `123`) for numeric filtering
- Given extracted fields default to text type in `S-013` Flexible Extraction Analysis
- When a user attempts to apply a numerical filter without switching the field type
- Then numerical filter operators remain greyed out/inactive until the user toggles the field type icon from `A` (text) to `123` (numeric)
- Evidence: [doc SRC-024]
- Feature: F-021 · Screen: S-013

### R-026 Report section editing enforces pessimistic lock and project-deletion purges derived AI text
- Given a report in `S-014` or a project containing full-text PDFs (`S-009`)
- When one user opens a report section for editing, other users are locked out of that section; when a project is deleted, its uploaded PDFs and derived extracted text are deleted alongside the project and never retained for model training
- Evidence: [doc SRC-009], [doc SRC-011]
- Feature: F-023, F-024 · Screen: S-014
