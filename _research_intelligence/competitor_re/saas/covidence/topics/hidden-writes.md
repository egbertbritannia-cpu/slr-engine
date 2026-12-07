# Topic: hidden writes

Actions in this product that change data or state without a separate global Save button.

| Pattern | Where | Class | Evidence |
|---|---|---|---|
| Single-click vote (`Yes`/`No`/`Maybe`) immediately records screening decision and advances queue | `S-003`, `S-004` | A2/A3 | [doc SRC-003] |
| Custom text fields added in Extraction 1 cannot currently be removed once added | `S-006` | A4 | [doc SRC-014] |
| Clicking `Send for Consensus` in Extraction 2 cannot be undone (though form fields remain editable) | `S-006` | A2 | [doc SRC-014] |

## Not tested
- Autosave behavior on Extraction 2 form fields on blur inside `app.covidence.org` (L4 observe-only).
