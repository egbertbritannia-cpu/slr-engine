# Rules: Conducting Phase

### R-006 BibTeX import supports both `.bib` file upload and raw BibTeX paste per Source
- Given a configured publication Source in `S-007`
- When importing studies
- Then the user may either upload a `.bib` file or paste raw BibTeX text directly, populating DOI, URL, Affiliation, Author Keywords, Publisher, ISSN, Language, and Note
- Evidence: [doc SRC-007]
- Feature: F-006 · Screen: S-007

### R-007 Study Selection stores a single shared status rather than blind multi-reviewer votes
- Given multiple co-authors collaborating on a review (`S-008`)
- When reviewers screen articles in Study Selection
- Then decisions write to a single shared article status + selection criterion rather than independent blinded per-reviewer votes (`#95`)
- Evidence: [doc SRC-007], [doc SRC-010]
- Feature: F-008 · Screen: S-008

### R-008 No intermediate full-text retrieval stage exists between Study Selection and QA
- Given an article marked `Accepted` in Study Selection (`S-008`)
- When advancing to Quality Assessment (`S-009`)
- Then all accepted records enter QA immediately without a separate PDF retrieval/unavailable-text stage (`#159`)
- Evidence: [doc SRC-009]
- Feature: F-008, F-009 · Screen: S-008, S-009

### R-009 Data Extraction `Done` cannot be saved unless Quality Assessment is completed first
- Given an accepted study with incomplete Quality Assessment (`S-009`)
- When attempting to mark its Data Extraction form as `Done` (`S-010`)
- Then Parsifal blocks completion until QA is performed (`#129`)
- Evidence: [doc SRC-009]
- Feature: F-009, F-010 · Screen: S-009, S-010

### R-010 Data Extraction `Done` permits saving completely empty forms and lacks duplicate uniqueness
- Given an open Data Extraction form (`S-010`)
- When fields are left null or submitted twice concurrently
- Then `Done` succeeds on empty string fields (`#130`) and duplicate `DataExtraction` rows can be created (`#162`)
- Evidence: [doc SRC-009]
- Feature: F-010 · Screen: S-010
