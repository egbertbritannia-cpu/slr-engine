# C-001 Global Header & Bootstrap Modals
Product name: `Yii/Bootstrap` · Used in: S-001, S-002 · Status: draft

## Anatomy
Yii Bootstrap navbar (`Services`, `Related Projects`, `Login`, `Help`, `FAQ`, `About`, `Access CADIMA`) plus reusable `#login-modal`, registration, password reset, Terms gate, `Delete?` confirm, and `ERROR`/`Warning`/`Success` dialogs (`[doc SRC-001]`, `[doc SRC-003]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Default | Standard Bootstrap/Yii control rendering | [doc SRC-001] |
| Error | `Oh snap!` or `ERROR: Unknown error! Code:` modal | [doc SRC-001], [doc SRC-004] |
| Success | `Well done! You successfully saved the changes.` / `Successfully deleted` | [doc SRC-001], [doc SRC-004] |

## Not tested
- Exact CSS classes, ARIA attributes, and keyboard tab-order inside authenticated screens (`Q-002`).
