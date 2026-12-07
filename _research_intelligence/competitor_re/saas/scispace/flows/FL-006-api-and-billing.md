# FL-006: Developer API Metering & Subscription Refund/Renewal Lifecycle

- **Goal**: Provision Early Access API usage (`Search`, `Task`, `Knowledge Management`) or manage paid consumer subscriptions across renewal/refund boundaries `[doc SRC-002]` `[doc SRC-008]` `[doc SRC-009]` `[doc SRC-016]`.
- **Screens**: `S-011` / `S-012`
- **Steps**:
  1. Developer accesses `S-011` with `$5` starter credit to invoke Search (`~$0.015/call`), streaming/async Task (`$0.001–$1+/run`), and Knowledge folders (`R-021`, `[inf] Q-004`) `[doc SRC-008]`.
  2. SaaS subscriber selects tier on `S-012` (`$12`–`$200/mo`) with automatic recurring renewal enabled by default (`R-023`) `[doc SRC-002]` `[doc SRC-009]`.
  3. Refund requests succeed only if submitted within `24 hours` AND `< 300` Agent credits spent (`R-022`); canceling mid-cycle can immediately forfeit remaining monthly credits (`R-024`, `6a1a8e83...`) `[doc SRC-009]` `[doc SRC-016]`.

## Not tested
Live Stripe webhook cancellation logic and Developer API Early Access approval queue (`Q-004`, `Q-008`) were not executed.
