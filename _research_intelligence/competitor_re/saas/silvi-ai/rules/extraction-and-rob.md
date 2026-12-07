# Rules: Full-Text, Extraction & Critical Appraisal

### R-007 Open-access PDFs auto-retrieve on entering `Full Text`; paywalled PDFs use university plugin or manual upload
- Given studies included from Title/Abstract screening entering `Full Text` (`S-007`)
- When loading the full-text stage
- Then Silvi automatically fetches open-access PDFs while paywalled PDFs rely on the `Save to Silvi` extension with institutional library access or manual DOI -> `Browse files` upload
- Evidence: [doc SRC-003], [doc SRC-013], [doc SRC-014]
- Feature: F-007 · Screen: S-007, S-012

### R-008 Missing abstracts can be patched inline via DOI lookup and `Edit`
- Given an imported study missing an abstract (`S-005`, `S-007`)
- When clicking the study's DOI link to open the publisher page
- Then the researcher can click `Edit`, paste the missing abstract, and save it directly onto the study record
- Evidence: [doc SRC-013]
- Feature: F-007 · Screen: S-007

### R-009 Extraction tags are typed (`Text`, `Numeric`, `Category`) with optional AI prompt descriptions
- Given a researcher defining extraction tags in `S-008`
- When creating a tag
- Then it must be typed as `Text`, `Numeric`, or `Category`, assigned a color, and optionally given an AI extraction `Description` prompt
- Evidence: [doc SRC-009], [doc SRC-010]
- Feature: F-008, F-009 · Screen: S-008

### R-010 AI-extracted values anchor to PDF paragraphs and require human `Approve`
- Given a `Silvi Plus` project where `Let AI extract` is executed on a full-text PDF (`S-007`)
- When clicking an AI-extracted tag in the right column
- Then Silvi jumps directly to the highlighted source paragraph in the PDF so the researcher can explicitly click `Approve` or delete the suggestion
- Evidence: [doc SRC-010], [doc SRC-014]
- Feature: F-009 · Screen: S-007

### R-011 Critical Appraisal computes official `RoB2`, `AMSTAR2`, and `NOS` scores with grounded AI suggestions
- Given a project with Critical Appraisal enabled (`S-009`)
- When selecting `RoB2`, `AMSTAR2`, or `NOS`
- Then Silvi evaluates domain signaling questions using the framework's official scoring logic, optionally providing 1-click AI suggestions with rationale + PDF highlights that require human approval/adjustment
- Evidence: [doc SRC-012]
- Feature: F-011 · Screen: S-009
