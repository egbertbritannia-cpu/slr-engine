# Rules: Deduplication & Ingestion

### R-001 Reference ingestion accepts RIS / TXT-RIS batches only
- Given a user is on Reference List (`S-005`) or Project Dashboard (`S-004`)
- When importing search results via `Import references`
- Then only `.ris` or `.txt` files containing valid RIS records are accepted as a tracked import batch with upload date and record count
- Evidence: [doc SRC-016]
- Feature: F-003 · Screen: S-005

### R-002 Batch deletion locks permanently once any reference in that batch is distributed
- Given an uploaded RIS batch in `S-005`
- When references from that batch have not yet been distributed to a screening stage
- Then the batch can be renamed or deleted in bulk; once distribution occurs, batch-level removal is blocked and only individual references can be removed
- Evidence: [doc SRC-016]
- Feature: F-003 · Screen: S-005

### R-003 SuperDeduper assigns each duplicate cluster to its lowest pairwise confidence tier
- Given SuperDeduper scores pairs across normalized `Title`, `DOI`, `Authors`, `Journal`, `Pages`, `Volume`, and `Abstract` into 4 tiers (`Very High >= 0.9`, `High >= 0.7`, `Medium >= 0.4`, `Low and Mixed >= 0.01`)
- When a cluster contains multiple pairwise matches (e.g., A-B >= 0.9 and A-C >= 0.01)
- Then the entire cluster is classified into the lowest confidence bucket present (`Low and Mixed`), preventing unsafe auto-approval of weak matches
- Evidence: [doc SRC-001]
- Feature: F-004 · Screen: S-006

### R-004 Single-user pessimistic cluster locking in Deduplication Mode
- Given multiple reviewers have access to `S-006`
- When Reviewer A opens a duplicate cluster for manual review
- Then that cluster is locked/blocked for all other users until Reviewer A finishes or exits, preventing conflicting merge/split edits
- Evidence: [doc SRC-002]
- Feature: F-004 · Screen: S-006

### R-005 Deterministic primary-record selection hierarchy
- Given a duplicate cluster in `S-006`
- When SuperDeduper selects the default primary reference to carry forward
- Then it prioritizes (1) records containing both title and abstract, (2) the record with the highest count of populated bibliographic fields, and (3) tie-breaks by earliest uploaded RIS batch (allowing users to prefer PubMed by uploading it first), overridable via `Mark as Primary Reference`
- Evidence: [doc SRC-002]
- Feature: F-005 · Screen: S-006

### R-006 Living-review protection disables marking already-screened primaries as duplicates
- Given a living review where new RIS batches are appended after screening has started
- When deduplicating newly imported records against existing primary references already in screening
- Then the `Mark as duplicate` action is disabled on those screened primary references so in-flight screening decisions are never silently orphaned
- Evidence: [doc SRC-002]
- Feature: F-019 · Screen: S-006
