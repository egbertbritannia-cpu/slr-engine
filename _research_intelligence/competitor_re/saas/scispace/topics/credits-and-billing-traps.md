# Topic: Credit Metering, "Unlimited" Tiers & Refund Traps (`scispace`)

Unlike Elicit's non-destructive `pausedForInsufficientQuota` pause, SciSpace's billing mechanics account for the majority of its 1*-3* Trustpilot complaints (`SRC-009`, `SRC-016`) `[doc SRC-009]` `[doc SRC-016]`:

1. **Asymmetric "Unlimited" Marketing vs Agent Credit Ceilings (`R-011`)**: Pricing highlights `"Unlimited Lite"`, `"Unlimited Pro/Expert"`, and `"Unlimited Lit Reviews"`, yet Agent workflows burn discrete credit balances (`1,200/mo` reported on Premium, `3,000+` on multi-hour jobs) that can empty on a single prompt (`6a2bde94...`, `6a29c141...`, `6a27daa1...`, `68e7df43...`) `[doc SRC-002]` `[doc SRC-016]`.
2. **Trial-to-Paid Credit Inflation (`69ff7909...`)**: Users report free-trial runs consuming tens of credits while identical post-subscription reviews consume hundreds of credits `[doc SRC-016]`.
3. **24-Hour / <300-Credit Refund Gate (`R-022`)**: Conditioning the money-back guarantee on `< 300` Agent credits spent (`SRC-009`) disqualifies users who evaluate a single multi-step Agent review on day 1 `[doc SRC-009]`.
4. **Non-Notification Auto-Renewals & Annual Lockouts (`R-023`, `R-024`)**: Complaints highlight double billing (`6a3bc88c...`), auto-renewal charges without invoice emails (`6a846bec...`), immediate credit forfeiture upon cancel (`6a1a8e83...`), and `$144` Annual plan lockouts after 15 days (`6a5a4236...`) `[doc SRC-016]`.

## Not tested
Live Stripe webhook timing and Enterprise shared credit-pool admin alerts (`Q-008`) were not inspected behind login.
