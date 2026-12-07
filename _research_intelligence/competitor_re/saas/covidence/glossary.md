# Glossary: Covidence

| Term | Meaning | Source |
|---|---|---|
| Study vs Reference | A Study is the canonical primary research unit; multiple bibliographic References (e.g., conference abstract + journal article) can be merged into one Study ("studification"). | [doc SRC-006] |
| Title and Abstract Screening | Stage 1 triage where reviewers vote `Yes`, `No`, or `Maybe` independently while blinded to co-reviewers. | [doc SRC-003] |
| Full-Text Review | Stage 2 screening against uploaded PDFs where `Exclude` votes require selecting a structured exclusion reason for PRISMA. | [doc SRC-003] |
| Irrelevant | Records excluded during Title and Abstract screening (moved out of active screening queue). | [doc SRC-015] |
| Conflict | Disagreement between two independent reviewers (including `Yes` vs `Maybe`, `No` vs `Maybe`, or `Yes` vs `No`) routed to the Resolve Conflicts queue. | [doc SRC-003] |
| Most Relevant Sort | EPPI-Centre active learning ranker reordering unscreened records once >=25 votes (>=2 include, >=2 exclude) exist in reviews with 100..150,000 studies. | [doc SRC-008] |
| Cochrane RCT Classifier | Pre-trained classifier (>99.5% recall) tagging or auto-quarantining non-RCT health records into "Auto-marked as ineligible". | [doc SRC-009] |
| Extraction 1 | Structured Cochrane-centric extraction form (Identification, Methods, Population, Interventions, Outcomes, Results) with RoB 1 and RevMan export support. | [doc SRC-014] |
| Extraction 2 | Newer flexible form builder with custom headings, single-choice, text, and tables; supports live template edits across extracted studies, but not RevMan export. | [doc SRC-013] |
| Consensus | Final reconciled dataset produced by comparing 1st and 2nd reviewer extraction/RoB forms field-by-field. | [doc SRC-014] |
| Review Data | User-uploaded citations, PDFs, votes, and extracted fields; licensed non-commercially to Covidence for ML model development under ToS. | [doc SRC-002] |
