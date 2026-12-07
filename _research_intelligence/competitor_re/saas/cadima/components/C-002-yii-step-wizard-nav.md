# C-002 Yii Step-Wizard Menu & Guidance Prompts
Product name: `Yii/Bootstrap` · Used in: S-003, S-004, S-005, S-006, S-010 · Status: draft

## Anatomy
Ordered lifecycle navigation mirroring CEE/PRISMA steps with inline explanatory prompts for first-time reviewers (`[doc SRC-006]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Default | Standard Bootstrap/Yii control rendering | [doc SRC-001] |
| Error | `Oh snap!` or `ERROR: Unknown error! Code:` modal | [doc SRC-001], [doc SRC-004] |
| Success | `Well done! You successfully saved the changes.` / `Successfully deleted` | [doc SRC-001], [doc SRC-004] |

## Not tested
- Exact CSS classes, ARIA attributes, and keyboard tab-order inside authenticated screens (`Q-002`).
