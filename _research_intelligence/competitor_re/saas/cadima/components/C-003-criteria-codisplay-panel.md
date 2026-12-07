# C-003 Criteria & Metadata Co-Display Panel
Product name: `Yii/Bootstrap` · Used in: S-008, S-009, S-012 · Status: draft

## Anatomy
Side-by-side display pairing Title/Abstract/PDF (during screening) or flagged extracted metadata (during critical appraisal) directly alongside selection/appraisal criteria (`[doc SRC-006]`, `[doc SRC-007]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Default | Standard Bootstrap/Yii control rendering | [doc SRC-001] |
| Error | `Oh snap!` or `ERROR: Unknown error! Code:` modal | [doc SRC-001], [doc SRC-004] |
| Success | `Well done! You successfully saved the changes.` / `Successfully deleted` | [doc SRC-001], [doc SRC-004] |

## Not tested
- Exact CSS classes, ARIA attributes, and keyboard tab-order inside authenticated screens (`Q-002`).
