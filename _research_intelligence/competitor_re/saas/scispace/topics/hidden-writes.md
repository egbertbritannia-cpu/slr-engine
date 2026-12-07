# Topic: Hidden Writes & Side Effects (`scispace`)

Public user reports and policy disclosures reveal several high-impact hidden writes and irreversible side effects inside SciSpace `[doc SRC-009]` `[doc SRC-016]`:

1. **Re-Downloading Prior Searches Consumes Fresh Tokens (`R-019`)**: Clicking download/export on previously executed searches (`S-010`) deducts `100s` of tokens (`692334c8...`), turning read-only export into a metered write `[doc SRC-016]`.
2. **Subscription Cancellation Immediately Strips Remaining Monthly Credits (`R-024`)**: Trustpilot users report that canceling a paid plan before period end immediately zeroes out unused monthly credits (`6a1a8e83...`, `[inf] Q-008`) `[doc SRC-016]`.
3. **Stalled Multi-Hour Agent Runs Commit Irreversible Credit Burn (`R-012`)**: When a long Agent task stalls after burning `3,000+` credits over `3 hours`, credits are already permanently deducted and support instructs users to restart in a new tab (`6a7b3c7a...`) `[doc SRC-016]`.
4. **Crossing 300 Credits in 24 Hours Silences Refund Eligibility (`R-022`)**: Testing heavy Agent workflows during day 1 easily exceeds `300` Agent credits, silently disqualifying the user from the advertised `"24-hour 100% money-back guarantee"` (`SRC-009`, `6a2bde94...`) `[doc SRC-009]` `[doc SRC-016]`.
5. **Silent Recurring Auto-Renewal Without Invoice Delivery (`R-023`)**: Users report recurring charges hitting cards with no advance reminder or accessible invoice history screen (`6a846bec...`, `6a3bc88c...`) `[doc SRC-016]`.
6. **Automated Author PDF Solicitation Emails**: When full text is missing, SciSpace sends automated emails to paper authors containing clickable PDF upload links (`66fee810...`) `[doc SRC-016]`.

## Not tested
Live Stripe webhook cancellation logic (`Q-008`) and exact backend credit debit events (`Q-001`) were not observed directly.
