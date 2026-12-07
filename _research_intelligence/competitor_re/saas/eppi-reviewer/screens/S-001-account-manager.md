# S-001 Account & Review Manager

Separate billing and governance portal (`ER4Manager` / Account Manager) controlling user seat extensions (£10/mo), per-review sharing (£35/mo), collaborator invitations, online shop payments, and invoice settlements (`[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-008]`).

## Visible Controls
- User subscription & Shareable Review selector (`£10/mo` user + `£35/mo` per shared review + `20%` UK VAT) `[doc SRC-001]`
- Invite User to Shareable Review form (requires active user account for every invitee) `[doc SRC-001]`, `[doc SRC-003]`
- Read-only expiry banner & "Outstanding Fee" settlement flow `[doc SRC-001]`, `[doc SRC-003]`

## Uses Components
- `C-001`

## Not tested
- Exact payment gateway checkout steps and institutional site-license admin screen (`Q-001`).
