# E-011: SubscriptionCreditLedger

- **Purpose**: Tiered billing plan (`Free`, `Premium`, `Advanced`, `Max`, `Enterprise`), Agent credit pool, auto-renewal state, and `24h / <300-credit` refund gate `[doc SRC-002]` `[doc SRC-009]` `[doc SRC-016]`.
- **Key Fields**:
  - `account_id` (`string`), `plan_tier` (`free | premium | advanced | max | enterprise`), `billing_cycle` (`monthly | annual`), `auto_renew` (`boolean`) `[doc SRC-002]` `[doc SRC-009]`.
  - `monthly_credit_limit` (`integer`, e.g., `1200` Premium), `credits_remaining` (`integer`), `purchased_at` (`timestamp`), `canceled_at` (`timestamp | null`) `[doc SRC-009]` `[doc SRC-016]` `[inf] Q-008`.
- **Relationships**: Gates `AgentTaskRun` (`E-008`), `ExportJob` (`E-010`), and refund eligibility `[doc SRC-009]` `[doc SRC-016]`.
