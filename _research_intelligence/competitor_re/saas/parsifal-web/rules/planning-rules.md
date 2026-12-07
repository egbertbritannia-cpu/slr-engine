# Rules: Planning Phase

### R-001 Context keywords group under Population in PICOC
- Given a researcher adding Keywords and Synonyms in `S-004`
- When relating a keyword to a PICOC facet
- Then Context (`C`) keywords are grouped under `Population` when building the Boolean search string
- Evidence: [doc SRC-008]
- Feature: F-003 · Screen: S-004

### R-002 Suggested search string overwrites saved manual search string
- Given a review with a manually saved Search String in `S-004`
- When the user clicks `Suggested search string`
- Then Parsifal replaces/clears the existing saved search string rather than appending or previewing (`#132`)
- Evidence: [doc SRC-009]
- Feature: F-003 · Screen: S-004

### R-003 Weighted Quality Assessment cutoff disconsiders low-scoring studies
- Given a Quality Assessment Checklist with weighted answers and a `cutoff score` in `S-005`
- When a primary study scores below the cutoff in `S-009`
- Then that study is disconsidered from downstream synthesis/extraction
- Evidence: [doc SRC-005]
- Feature: F-004, F-009 · Screen: S-005, S-009

### R-004 Data Extraction Form creation requires prior setup steps
- Given a new review in `Planning`
- When attempting to create a Data Extraction Form (`S-006`)
- Then the user must first configure sources, import studies, select studies, and create a Quality Assessment checklist
- Evidence: [doc SRC-006]
- Feature: F-005 · Screen: S-006

### R-005 Deleting a Quality Assessment question wipes Data Extraction values
- Given a review with populated Data Extraction values (`S-010`)
- When a user deletes a question in `Planning -> Quality Assessment Checklist` (`S-005`)
- Then existing Data Extraction records are unexpectedly deleted (`#133`, `Q-006`)
- Evidence: [doc SRC-009], [inf] Q-006
- Feature: F-004, F-010 · Screen: S-005, S-010
