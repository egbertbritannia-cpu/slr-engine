# Rules: Critical Appraisal, Study Inspector, Synthesis & Governance

### R-019 Critical Appraisal supports multi-system selection at Entire Study or Outcome scope
- Given included studies in `S-011`
- When configuring appraisal checklists (`SIGN 2011/2019`, `RoB v1/v2`, `JBI 2020`, `NOS`, `ROBINS-I`, `QUADAS-2`, `ROBIS`, `RoBIAS`, `RoBOAS`)
- Then multiple systems render as separate tabs on `S-011`, and `Outcome` scope unlocks once quantitative Data Elements are configured, auto-generating Stoplight traffic-light charts in `S-013`
- Evidence: [doc SRC-013]
- Feature: F-014 · Screen: S-011

### R-020 Smart Critical Appraisal (SCA) requires full-text PDFs and never overwrites human judgments
- Given an Enterprise Nest with `SCA` enabled (`S-011`)
- When running SCA against included studies
- Then it processes only studies with uploaded full texts, attaches supporting text annotations, and never overwrites existing human appraisal decisions
- Evidence: [doc SRC-020]
- Feature: F-015 · Screen: S-011

### R-021 Study Inspector supports negated multi-filter queries and bulk Unpaywall/tag/metadata actions
- Given a Nest in `S-012`
- When applying filters (including red `-` negation toggles and Boolean tag queries)
- Then matching studies can be individually edited via `Study Modal` (`C-003`) or bulk-modified via `Bulk Actions` (screening status, tag assignment, Unpaywall PDF import, `Embase Sync`)
- Evidence: [doc SRC-010], [doc SRC-019], [doc SRC-027]
- Feature: F-016 · Screen: S-012

### R-022 Qualitative Synthesis stacks Sunburst clicks as AND filters and restricts public full-text drill-down
- Given a Nest in `S-013` Qualitative Synthesis
- When a viewer clicks multiple Sunburst segments in `Filter` mode
- Then associated studies are filtered by logical AND (intersection), while `Zoom` makes a selected node the inner ring; `Dendrogram` view cannot be embedded, and `Full Texts`/`Supplements` appear in study drill-down only if the Nest is private/protected and enabled
- Evidence: [doc SRC-016]
- Feature: F-017 · Screen: S-013

### R-023 Quantitative Synthesis defaults to Random Effects and restricts NMA to >=2-arm comparative studies
- Given extracted MA Data Elements in `S-013`
- When rendering `Summary`, `Distribution`, or `Explore NMA`
- Then estimates default to Random Effects (toggleable to Fixed Effects), and NMA computes Odds Ratios, $I^2$, Forest Plots, and SUCRA strictly over comparative studies containing `>= 2` Study Arms
- Evidence: [doc SRC-017], [doc SRC-018]
- Feature: F-018 · Screen: S-013

### R-024 PRISMA flowchart separates Expert Recommendations and distinguishes Studies vs Reports
- Given screened and bibliomined records in `S-013`
- When viewing `PRISMA` (`2009` or `2020` mode, optionally restricted by cutoff date)
- Then searched records flow through Abstract/Full-Text screening (`No Full Text Found` tracked explicitly) in parallel to `Expert Recommendations` (manual/bibliomined), and final counts separate unique patient-population `Studies` from `Reports`
- Evidence: [doc SRC-012]
- Feature: F-019 · Screen: S-013

### R-025 Nest Versions allow pinning Synthesis to an immutable historical snapshot during living updates
- Given an Admin saves a `Nest Version` at current timestamp (`S-014`)
- When checking the `Synthesis` pin checkbox on that saved version
- Then `S-013` Synthesis renders that historical snapshot even as `AutoLit` ingests and screens new living-review studies; `Restore Copy` creates an editable fork, and deleting a version is irreversible
- Evidence: [doc SRC-008]
- Feature: F-020 · Screen: S-014

### R-026 Usage Rights and Org/Nest access govern AI execution and post-cancellation read-only retention
- Given an Organization configures `Usage Rights` (`S-003`) and Nest access (`S-014`)
- When `Full Text Usage Rights` enforcement is turned ON, AI tools are blocked for `Deny` AND missing (`Unknown`) ISSNs; collaboration requires paid seats (blocked on free Nest), and cancelled accounts retain read/export access without add/update rights
- Evidence: [doc SRC-015], [doc SRC-022], [doc SRC-023]
- Feature: F-022, F-023 · Screen: S-003
