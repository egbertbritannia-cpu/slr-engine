# Rules: Study Split, Extraction, Appraisal & Export

### R-011 Studies must be explicitly extracted from eligible papers before Data Extraction populates
- Given papers that passed Full-Text screening (`S-009`)
- When a user opens `Perform data extraction` (`S-011`)
- Then no studies appear until the team runs `Select studies from papers` (`S-010`) to map each eligible article (`1:N`) to discrete studies
- Evidence: [doc SRC-002], [doc SRC-006]
- Feature: F-008, F-009 · Screen: S-010, S-011

### R-012 Critical appraisal criteria must be defined before data extraction sheet generation
- Given a review entering extraction/appraisal setup
- When configuring `S-011` and `S-012`
- Then critical appraisal criteria and judgement levels (e.g., low/medium/high/unclear risk) must be specified prior to data extraction so extraction columns can be linked to appraisal
- Evidence: [doc SRC-006], [doc SRC-007]
- Feature: F-009, F-010 · Screen: S-011, S-012

### R-013 Offline `.xlsx` extraction round-trip and online entry write to the same study matrix
- Given a generated `.xlsx` data extraction sheet (`S-011`)
- When a reviewer fills it offline and uploads it back (or enters values online)
- Then extracted metadata is stored per study and appraisal-flagged columns are co-displayed during `Critical appraisal` (`S-012`)
- Evidence: [doc SRC-006], [doc SRC-007]
- Feature: F-009, F-010 · Screen: S-011, S-012

### R-014 Non-linear step completion supports Systematic Maps and Rapid Reviews
- Given a review configured as a Systematic Map or Rapid Review
- When the team skips Critical Appraisal or starts extraction before 100% of screening completes
- Then CADIMA permits non-sequential execution across search, extraction, and appraisal (except criteria edits per `R-007`)
- Evidence: [doc SRC-006]
- Feature: F-002, F-010, F-011 · Screen: S-011, S-012, S-013
