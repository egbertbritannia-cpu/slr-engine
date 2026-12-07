# Parity Acceptance Tests: Laser AI (`R-001`..`R-026`)

Acceptance checks derived from Laser AI's documented behavior for evaluating clean-room `slr-engine` upgrades:

1. **Deduplication (`R-003`, `R-005`, `R-006`)**:
   - Given a cluster with one `0.95` match and one `0.20` match, verify the cluster routes to `Low and Mixed` rather than auto-confirming.
   - Given an already-screened primary record and a newly imported duplicate, verify the primary cannot be demoted to duplicate.
2. **Screening & Conflict Handling (`R-007`, `R-012`, `R-014`)**:
   - Given narrative protocol IC/EC rules, verify generated structured criteria require human approval before AI screening runs.
   - Given `OUT vs OUT` exclusions with differing reason codes, verify priority-ranked hierarchy resolution produces deterministic outcome codes.
3. **Extraction & Grounding (`R-020`, `R-021`, `R-022`)**:
   - Given any AI-suggested extracted value, verify a valid PDF page/quote span exists before human acceptance.
   - Given pilot extraction proposals, verify per-field acceptance % is computed accurately from accepted vs rejected/modified proposals.
4. **License & Compliance (`R-026`, `BR-006`)**:
   - Given a project/paper flagged as AI-prohibited, verify no LLM inference jobs (`v1_paper`, `v2_page`, `evidence_page`) execute on it.
