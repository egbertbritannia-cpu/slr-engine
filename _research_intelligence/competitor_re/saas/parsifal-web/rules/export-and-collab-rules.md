# Rules: Reporting, Export & Collaboration

### R-011 Data Extraction fields enforce 7 type validators on save
- Given a Data Extraction Form with typed fields (`Boolean`, `String`, `Float`, `Integer`, `Date mm/dd/yyyy`, `Select One`, `Select Many`)
- When a researcher enters values in `S-010`
- Then Parsifal validates the value against the declared field type (though `Select Many` edit strips line breaks `#96`/`#123`)
- Evidence: [doc SRC-006], [doc SRC-009]
- Feature: F-005, F-010 · Screen: S-006, S-010

### R-012 Duplicate `DataExtraction` rows break Excel extraction export
- Given a study with >1 `DataExtraction` row for the same field (`#162`)
- When exporting Data Extraction to Excel (`S-011`)
- Then the exported sheet cell fails with `Error: get() returned more than one DataExtraction -- it returned 2!`
- Evidence: [doc SRC-009]
- Feature: F-010, F-011 · Screen: S-010, S-011

### R-013 Co-author collaboration supports unlimited authors via invite code, email, or follow list
- Given a review owner on `Review Settings -> Manage Access` (`S-012`)
- When adding collaborators
- Then any number of authors can be invited via followed Parsifal users, email invite, or copyable invitation code
- Evidence: [doc SRC-001], [doc SRC-007]
- Feature: F-012 · Screen: S-012

### R-014 Transfer Ownership demotes previous owner to co-author
- Given a review owner invoking `Review -> Settings -> Transfer Ownership` (`S-012`)
- When specifying a target username
- Then ownership transfers to the target user while the previous owner remains a co-author on the review
- Evidence: [doc SRC-007]
- Feature: F-012 · Screen: S-012
