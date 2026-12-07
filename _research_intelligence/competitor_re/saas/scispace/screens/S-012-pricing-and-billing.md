# S-012: Pricing, Account & Billing Management

- **Route**: `/pricing` & `/account` `[doc SRC-002]` `[doc SRC-009]` `[doc SRC-016]`
- **Purpose**: Present Free / Premium (`$12/$20`) / Advanced (`$70/$90`) / Max (`$160/$200`) / Enterprise plans, manage recurring Stripe billing, and expose the `24h / <300-credit` refund boundary `[doc SRC-002]` `[doc SRC-009]` `[doc SRC-016]`.
- **Features**: `F-022`, `F-009`, `F-011`, `F-020`
- **Components**: `C-001`
- **Key Elements**:
  - Plan matrix highlighting `"unlimited Lite"` vs `"unlimited Pro/Expert"` vs `"Max Thinking"` (`R-010`, `R-011`) `[doc SRC-002]`.
  - Subscription cancellation control (`My Account`), where Trustpilot users report missing invoice history (`6a3bc88c...`), silent auto-renewals (`6a846bec...`), and immediate forfeiture of remaining credits on cancel (`6a1a8e83...`) (`R-022`..`R-024`, `[inf] Q-008`) `[doc SRC-016]`.
- **Flows**: `FL-006`
- **Rules**: `R-010`, `R-011`, `R-022`, `R-023`, `R-024`

## Not tested
Live Stripe checkout and account-deletion workflows (`6a05a734...`) were not executed under L4 rules.
