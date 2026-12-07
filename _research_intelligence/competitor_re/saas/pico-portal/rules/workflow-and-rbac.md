# Rules: Workflows, Roles & Preferences

### R-001 Workflows are independently configurable per review stage
- Given a project Owner on `Settings > Setup` (`S-004`)
- When configuring Abstract Screening, Full-Text Review, Risk of Bias, and Data Extraction
- Then each stage independently supports `Single Review`, `Single Review + Quality Check`, `Dual Independent Review`, `Dual Review with Principal Reviewer`, or `Training and Calibration`
- Evidence: [doc SRC-005], [doc SRC-010]
- Feature: F-002 · Screen: S-004

### R-002 Switching from Dual to Single Review does not auto-resolve existing pending conflicts
- Given a project with `Pending Conflict` or `Pending Judication` items (`S-003`)
- When the Owner switches the stage workflow down to `Single Review`
- Then existing conflicts remain pending until explicitly adjudicated by a Judicator
- Evidence: [doc SRC-005]
- Feature: F-002 · Screen: S-004

### R-003 Dual-role Reviewer+Judicator overrides Adjudicator blinding
- Given `Show reviewer name while judicating` disabled in `Preferences` (`S-004`)
- When a user holds BOTH `Reviewer` and `Judicator` roles
- Then PICO Portal still displays the other Reviewer's name to that dual-role user during adjudication
- Evidence: [doc SRC-006], [doc SRC-007]
- Feature: F-003, F-013 · Screen: S-004, S-007

### R-004 Principal Reviewer vote is mandatory on 100% of records in Dual+Principal mode
- Given `Dual Review with Principal Reviewer` enabled (`S-004`)
- When regular Reviewers screen citations
- Then each citation stays `In Review` until at least one `Principal Reviewer` submits a vote; a single user cannot hold both `Reviewer` and `Principal Reviewer` roles
- Evidence: [doc SRC-005], [doc SRC-007]
- Feature: F-003 · Screen: S-004

### R-005 Role hierarchy grants highest-assigned permission; Owner/Co-Owner differ only on project deletion
- Given a user assigned multiple roles (`Owner`, `Co-Owner`, `Judicator`, `Principal Reviewer`, `Reviewer`, `Librarian`, `Assistant`, `Viewer`)
- When evaluating access
- Then effective permissions equal the highest assigned role, and only `Owner` (not `Co-Owner`) can permanently delete a project
- Evidence: [doc SRC-005], [doc SRC-007]
- Feature: F-002, F-003 · Screen: S-003
