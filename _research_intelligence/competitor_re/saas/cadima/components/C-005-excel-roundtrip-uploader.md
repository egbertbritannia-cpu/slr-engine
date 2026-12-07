# C-005 Excel (.xlsx) Offline Round-Trip Widget
Product name: `Yii/Bootstrap` · Used in: S-011 · Status: draft

## Anatomy
Generates structured `.xlsx` extraction matrix from user-defined columns and ingests completed `.xlsx` spreadsheets back into relational extraction tables (`[doc SRC-006]`, `[doc SRC-007]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Default | Standard Bootstrap/Yii control rendering | [doc SRC-001] |
| Error | `Oh snap!` or `ERROR: Unknown error! Code:` modal | [doc SRC-001], [doc SRC-004] |
| Success | `Well done! You successfully saved the changes.` / `Successfully deleted` | [doc SRC-001], [doc SRC-004] |

## Not tested
- Exact CSS classes, ARIA attributes, and keyboard tab-order inside authenticated screens (`Q-002`).
