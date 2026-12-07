# Findings

## Problems

| ID | Finding | Severity | Where | Evidence |
|---|---|---|---|---|
| B-001 | High out-of-pocket cost ($339/yr for 1 review, no student discount; 500-record trial cap) locks out unfunded students/researchers | high | `S-001` | [doc SRC-001], [doc SRC-018] |
| B-002 | Lack of native fast keyboard shortcuts in screening forces users onto third-party Tampermonkey scripts | medium | `S-003` | [doc SRC-003], [inf] Q-001 |
| B-003 | Collaborator can unilaterally reset screening data mid-review without immutable protocol/decision snapshot protection | high | `S-001`, `S-003` | [inf] Q-002 |
| B-004 | Extraction 2 cannot export to RevMan Web, does not export reviewer comments, and custom Extraction 1 fields cannot be deleted | medium | `S-006`, `S-007` | [doc SRC-013], [doc SRC-014], [doc SRC-015] |
| B-005 | Voting history and pre-resolution conflict logs cannot be exported in reference CSVs | medium | `S-005`, `S-007` | [doc SRC-015] |
| B-006 | Online-only web architecture with zero offline mode and 7-day post-trial data deletion | medium | `S-003` | [doc SRC-002], [doc SRC-016] |

## Strengths
- Clean, low-clutter UI scoring 93% action / 88% overall usability in Harrison et al. (2020) (`[doc SRC-018]`).
- Studification (`Merge as study` + `Un-merge`) cleanly separates bibliographic References from canonical Studies (`[doc SRC-006]`).
- Reversible Cochrane RCT Classifier (>99.5% recall) and quote-backed LLM Extraction suggestions preserve human-in-the-loop auditability (`[doc SRC-009]`, `[doc SRC-011]`).
