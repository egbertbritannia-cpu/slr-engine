# Rules: Protocol, Search & Import

### R-001 Terms acceptance is mandatory to use CADIMA
- Given an unregistered or newly registering visitor on `S-002`
- When the user creates an account or logs in
- Then they must accept `CADIMA_terms_and_conditions.pdf` governing JKI data handling before accessing synthesis workspaces
- Evidence: [doc SRC-001], [doc SRC-005], [doc SRC-006]
- Feature: F-001 · Screen: S-002

### R-002 Only Review Coordinator (`RC`) manages review setup and membership
- Given an active evidence synthesis (`S-003`)
- When inviting registered users or editing review metadata (`PICO`/`PIT`/`PO`, SR vs Map)
- Then only the `RC` role is authorized to configure review setup and nominate team members
- Evidence: [doc SRC-006], [doc SRC-007]
- Feature: F-002 · Screen: S-003

### R-003 Search imports require RefMan RIS `.txt` format
- Given a user importing database search results into `S-006`
- When uploading a bibliographic export file
- Then CADIMA requires `.txt` files in RefMan (RIS) format (other formats must be converted externally, e.g., via EndNote)
- Evidence: [doc SRC-002], [doc SRC-007]
- Feature: F-004 · Screen: S-006

### R-004 Search entries appear in Merged Reference List only when `select` is ticked
- Given one or more search strings with uploaded RIS results in `S-006`
- When viewing `merged reference list` (`S-007`)
- Then only search entries with the `select` checkbox ticked are included in the merged list and duplicate identification run
- Evidence: [doc SRC-002]
- Feature: F-004, F-005 · Screen: S-006, S-007

### R-005 Incremental search additions preserve existing team screening ratings
- Given an ongoing review with existing reviewer ratings
- When the team creates a new search string, uploads RIS results, ticks `select`, and re-runs duplicate identification
- Then existing ratings are preserved and only newly surfaced potential duplicates require reconciliation in `S-007`
- Evidence: [doc SRC-002]
- Feature: F-004, F-005 · Screen: S-006, S-007
