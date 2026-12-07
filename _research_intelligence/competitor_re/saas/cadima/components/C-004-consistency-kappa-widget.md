# C-004 Cohen's Kappa Consistency Check Widget
Product name: `Yii/Bootstrap` · Used in: S-008 · Status: draft

## Anatomy
Coordinator configures team subset and random sample size; computes inter-rater Cohen's $\kappa$ score per Cochrane Handbook Ch. 7.2.6 to validate criteria before locking (`[doc SRC-006]`, `[doc SRC-007]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Default | Standard Bootstrap/Yii control rendering | [doc SRC-001] |
| Error | `Oh snap!` or `ERROR: Unknown error! Code:` modal | [doc SRC-001], [doc SRC-004] |
| Success | `Well done! You successfully saved the changes.` / `Successfully deleted` | [doc SRC-001], [doc SRC-004] |

## Not tested
- Exact CSS classes, ARIA attributes, and keyboard tab-order inside authenticated screens (`Q-002`).
