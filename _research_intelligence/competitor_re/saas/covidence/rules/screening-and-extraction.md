# Rules: Screening, Deduplication & Extraction

### R-001 Free trial caps imported records at 500
- Given an active Covidence Free Trial review
- When a user attempts to import or screen more than 500 records
- Then the trial cap restricts further scale until upgraded to Single ($339/yr), Package ($907/yr), or institutional license
- Evidence: [doc SRC-001]
- Feature: F-001 · Screen: S-001

### R-002 Automated deduplication quarantines exact/near duplicates on import
- Given bibliographic files (RIS, CSV, PubMed XML, EndNote XML) imported into a review
- When Covidence detects matching metadata (title/author/year/identifier rules)
- Then duplicate records are quarantined under System-Detected Duplicates and counted in PRISMA without entering Title & Abstract screening
- Evidence: [doc SRC-004]
- Feature: F-003 · Screen: S-002

### R-003 Import batches can be undone and snowballed batches tagged separately
- Given a completed reference import batch
- When the reviewer selects Undo import or marks a batch as Snowballed
- Then the import batch is reverted (if undone) or tracked separately in PRISMA snowballed counts
- Evidence: [doc SRC-005], [doc SRC-007]
- Feature: F-002 · Screen: S-002

### R-004 Dual-blind voting requires independent decisions and routes `Maybe` mismatches to conflicts
- Given a review configured for 2 screeners per study
- When Reviewer A votes `Yes`/`No` and Reviewer B votes `Maybe` (or `Yes` vs `No`)
- Then the study enters the Resolve Conflicts queue (`S-005`); only `Yes`+`Yes` or `Maybe`+`Maybe` advances directly to Full Text
- Evidence: [doc SRC-003]
- Feature: F-004 · Screen: S-003

### R-005 Voting history is viewable in UI but not exportable in CSV exports
- Given completed Title & Abstract or Full-Text screening
- When a team exports references or inter-rater reliability (IRR) data
- Then individual vote history and pre-resolution conflict logs are not included in reference exports (visible only per-study via `View history`)
- Evidence: [doc SRC-015]
- Feature: F-009 · Screen: S-007

### R-006 Cochrane RCT Classifier is opt-in, health-only, and reversible
- Given a medical/health-science review with imported references (title >=14 chars, abstract >=400 chars)
- When the Cochrane RCT Classifier auto-exclude option is enabled
- Then non-RCTs are moved to "Auto-marked as ineligible" and can be restored manually via "Move to screening" at any time
- Evidence: [doc SRC-009]
- Feature: F-006 · Screen: S-002

### R-007 Active learning "Most relevant" sort activates only within 100..150k study bounds after 25 votes
- Given a review with 100 to 150,000 studies
- When at least 25 studies are screened with >=2 Include and >=2 Exclude votes
- Then sorting by `Most relevant` reorders unscreened records using the EPPI-Centre active-learning model (without changing outcomes)
- Evidence: [doc SRC-008]
- Feature: F-005 · Screen: S-003

### R-008 Full-text exclusions require a structured exclusion reason; T&A exclusions do not
- Given a study in Full-Text Review (`S-004`)
- When a reviewer votes `Exclude`
- Then Covidence requires selecting an exclusion reason to populate PRISMA exclusion counts
- Evidence: [doc SRC-003]
- Feature: F-008 · Screen: S-004

### R-009 Studification links multiple references into one canonical Study and supports un-merging
- Given two or more included references reporting on the same trial/study
- When a reviewer clicks `Merge as study` (or `Un-merge`)
- Then extraction and RoB operate at the canonical `Study` (`E-004`) level while preserving underlying `Reference` (`E-003`) provenance in PRISMA
- Evidence: [doc SRC-006], [doc SRC-015]
- Feature: F-010 · Screen: S-006

### R-010 Extraction 1 restricts form-schema edits to 1st reviewer; consensus requires R1 or R2
- Given dual-reviewer Extraction 1 mode
- When the 2nd reviewer opens an extraction form
- Then only the 1st reviewer can add/rename interventions, outcomes, or results formats, and consensus must be completed by R1 or R2 on that study
- Evidence: [doc SRC-014]
- Feature: F-011 · Screen: S-006

### R-011 Extraction 2 supports live template updates across all studies and human-gated AI suggestions
- Given a published Extraction 2 template and uploaded full-text PDF
- When a team updates the template or enables LLM Extraction suggestions
- Then template changes propagate across studies (with optional re-visit) and LLM suggestions display supporting PDF quotes requiring explicit human acceptance
- Evidence: [doc SRC-011], [doc SRC-013]
- Feature: F-012 · Screen: S-006

### R-012 Extraction 2 data cannot export directly to RevMan Web
- Given a review configured with Extraction 2 instead of Extraction 1
- When the user navigates to Export (`S-007`)
- Then CSV/Excel export is available (excluding reviewer comments) but direct RevMan Web 4-CSV export is unsupported
- Evidence: [doc SRC-013], [doc SRC-015]
- Feature: F-014 · Screen: S-007

### R-013 Trial Review Data is deleted 7 days after trial expiration; Covidence is online-only
- Given an expired Free Trial account or an offline researcher
- When 7 days elapse post-trial (without written 30-day extension request) or network connectivity is absent
- Then trial Review Data is permanently deleted and offline screening is impossible (`app.covidence.org` is web-only)
- Evidence: [doc SRC-002], [doc SRC-016]
- Feature: F-014 · Screen: S-007
