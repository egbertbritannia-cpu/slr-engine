# Rules: Import, Deduplication & Screening

### R-006 Confidence-tiered deduplication auto-merges high-confidence pairs and queues low-confidence pairs
- Given `Merge Duplicates` enabled in `Preferences` (`S-004`)
- When citations are uploaded (`S-005`)
- Then high-confidence duplicates are automatically excluded while low-confidence candidates route to `Screening > Duplicates` (`S-006`) for `Make Primary` or `Not a duplicate` review
- Evidence: [doc SRC-006], [doc SRC-008]
- Feature: F-005 · Screen: S-005, S-006

### R-007 `Maybe` (`M`) during screening routes to adjudication as an inclusion vote
- Given a Reviewer screening a citation in `S-007`
- When pressing `M` / clicking `Maybe`
- Then PICO Portal treats it like `Yes` by advancing the citation to adjudication/next stage rather than excluding it
- Evidence: [doc SRC-009]
- Feature: F-006 · Screen: S-007

### R-008 Full-Text `Exclude – Omit article from review` maps into two PRISMA 2020 buckets
- Given a Reviewer unable to retrieve full text in `S-007`
- When excluding with reason `Exclude – Omit article from review`
- Then PRISMA 2020 (`S-011`) records it both under Abstract Screening as `Reports Not Retrieved` and under Full-Text Review as `Exclude – Omit article from review`
- Evidence: [doc SRC-009]
- Feature: F-006, F-011 · Screen: S-007, S-011

### R-009 Full-Text Triage partitions records into study-type batches across downstream stages
- Given `Enable Full-Text Triage Process` turned ON in `Preferences` (`S-004`)
- When entering Full-Text Review, Risk of Bias, or Data Extraction
- Then a triage dialog prompts the reviewer to select a specific classified batch (e.g. `RCT` vs `Cohort`) or cancel to view priority-ranked records
- Evidence: [doc SRC-009]
- Feature: F-007 · Screen: S-008

### R-010 Deleting a Tag Group cascades deletion to all member tags
- Given a project with grouped classification tags (`S-007`)
- When a user deletes a tag group
- Then all tags belonging to that group are deleted across the project
- Evidence: [doc SRC-001], [doc SRC-005]
- Feature: F-006 · Screen: S-007
