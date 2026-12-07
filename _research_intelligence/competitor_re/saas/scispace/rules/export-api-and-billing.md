# Rules — Exports, Developer API & Billing/Refunds (`scispace`)

### R-019: Re-downloading or exporting prior searches consumes Agent tokens
- **Given**: A user returns to an already-executed search or matrix result (`S-002` / `S-010`) `[doc SRC-016]`.
- **When**: The user triggers export or retrieval of prior search results (`C-007`) `[doc SRC-016]`.
- **Then**: SciSpace deducts `100s` of tokens on download/retrieval (`692334c8...`), accelerating quota depletion `[doc SRC-016]` `[inf] Q-001`.

### R-020: Enterprise plans bundle SSO/SCIM and shared credit pools
- **Given**: An organization provisions SciSpace Enterprise (`S-012`) `[doc SRC-002]`.
- **When**: Team seats and authentication are configured `[doc SRC-002]`.
- **Then**: Enterprise enables SAML SSO/SCIM provisioning, shared org credit pools, and team knowledge folders (`S-009`) `[doc SRC-002]` `[doc SRC-008]`.

### R-021: Early Access Developer API meters per call/run above $5 starter grant
- **Given**: A developer registers for `S-011` (`Developer API`) `[doc SRC-008]`.
- **When**: Search (`~$0.015/call`, up to `100` papers), streaming/async Task (`$0.001–$1.00+/run`), or Knowledge Management endpoints execute `[doc SRC-008]`.
- **Then**: Charges draw down the `$5` free starter grant before pay-as-you-go billing (`[inf] Q-004`) `[doc SRC-008]`.

### R-022: Strict 24-hour AND <300-credit money-back refund gate
- **Given**: A subscriber requests a refund after purchasing a monthly or annual plan (`S-012`) `[doc SRC-009]`.
- **When**: Support evaluates refund eligibility (`SRC-009`) `[doc SRC-009]`.
- **Then**: Full refunds are granted ONLY within `24 hours` of initial purchase AND strictly if `< 300` Agent credits were consumed (with a strict 7-day exception window); auto-renewals and partial unused annual months are non-refundable `[doc SRC-009]` `[doc SRC-016]`.

### R-023: Silent recurring auto-renewals without mandatory advance email invoice
- **Given**: A user buys a 1-month or annual subscription (`S-012`) `[doc SRC-009]` `[doc SRC-016]`.
- **When**: The billing cycle ends without prior cancellation `[doc SRC-009]`.
- **Then**: SciSpace auto-charges renewal; multiple Trustpilot users report receiving zero pre-renewal reminders or invoice emails (`6a8626a6...`, `6a846bec...`, `6a3bc88c...`) `[doc SRC-016]`.

### R-024: Cancellation immediately forfeits remaining credits and rejects prorated refunds
- **Given**: A user cancels an active subscription before cycle end (`S-012`) `[doc SRC-016]`.
- **When**: Cancellation commits (`6a1a8e83...`, `6a2b62f8...`) `[doc SRC-016]`.
- **Then**: Future billing stops without prorated refund (`SRC-009`), and Trustpilot users report immediate removal of remaining monthly credits upon canceling (`6a1a8e83...`, `[inf] Q-008`) `[doc SRC-009]` `[doc SRC-016]`.
