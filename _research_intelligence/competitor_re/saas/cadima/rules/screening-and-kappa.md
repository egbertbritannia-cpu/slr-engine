# Rules: Selection Criteria, Kappa & Screening

### R-006 Pilot Cohen's kappa check gates finalization of selection criteria
- Given draft inclusion/exclusion criteria in `S-008`
- When the `RC` assigns team members to rate a random sample of records
- Then CADIMA computes Cohen's $\kappa$ so the `RC` can assess suitability before marking the criteria list as `final`
- Evidence: [doc SRC-006], [doc SRC-007]
- Feature: F-006 · Screen: S-008

### R-007 Modifying selection criteria invalidates consistency check and risks losing ratings
- Given finalized selection criteria with existing consistency check or screening ratings
- When selection criteria are modified (`S-008`)
- Then CADIMA warns/requires re-performing the consistency check de novo and previously extracted/rated information is lost (`Q-004` to confirm v3.0 behavior)
- Evidence: [doc SRC-006], [inf] Q-004
- Feature: F-006 · Screen: S-008

### R-008 Screening stages enforce uniform team participation across Title, Abstract, and Full-Text
- Given a review with nominated screeners in `S-009`
- When transitioning from Title/Abstract to Full-Text screening
- Then the same reviewer team structure participates across stages unless redesigned in a newer release (`Q-005`)
- Evidence: [doc SRC-006], [inf] Q-005
- Feature: F-007 · Screen: S-009

### R-009 Reviewer disagreements are automatically flagged for resolution
- Given a record independently assessed by multiple nominated reviewers in `S-009`
- When their inclusion/exclusion decisions disagree
- Then CADIMA automatically flags the inconsistency and prompts the involved reviewers to resolve the conflict
- Evidence: [doc SRC-006]
- Feature: F-007 · Screen: S-009

### R-010 Missing abstracts are highlighted at Title/Abstract screening
- Given imported RIS records lacking an abstract field
- When displayed in Title/Abstract screening (`S-009`)
- Then CADIMA explicitly highlights those records as missing an abstract
- Evidence: [doc SRC-006]
- Feature: F-007 · Screen: S-009
