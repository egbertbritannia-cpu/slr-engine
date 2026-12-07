# Rules — PDF Copilot, Snipping & Library Access (`scispace`)

### R-007: Highlight-to-Explain Q&A inside split PDF Copilot
- **Given**: A paper PDF is open in `S-003` `[doc SRC-005]` `[doc SRC-017]`.
- **When**: The user highlights text passages or submits a question in chat (`C-003`) `[doc SRC-005]` `[doc SRC-017]`.
- **Then**: Copilot produces context-grounded explanations in multiple languages anchored to the active document `[doc SRC-005]`.

### R-008: Bounding-box snipping parses equations, algorithms & tables
- **Given**: A PDF contains dense mathematical equations, algorithms, or complex tables (`S-003`) `[doc SRC-005]` `[doc SRC-017]`.
- **When**: The user drags the snipping tool over the visual region (`C-003`) `[doc SRC-005]` `[doc SRC-017]`.
- **Then**: Copilot decodes the visual snippet and explains notation, variables, and algorithmic steps `[doc SRC-005]` `[doc SRC-017]` `[inf] Q-006`.

### R-009: Paid subscription does NOT unlock publisher-paywalled PDFs
- **Given**: A user pays for Premium (`$20/mo`) or higher tiers (`S-012`) `[doc SRC-002]` `[doc SRC-016]`.
- **When**: The user attempts to download or read a paywalled paper found in search (`S-002`/`S-003`) `[doc SRC-016]`.
- **Then**: `C-008` requires connecting an institutional university library or manually uploading PDFs into `S-009` (`6af032e6...`), while automated emails ask authors to upload PDFs directly (`66fee810...`) `[doc SRC-016]`.

### R-010: Model capability tiers gated strictly by subscription plan
- **Given**: A workspace selects an AI reasoning tier (`Lite`, `Pro`, `Expert`, `Max Thinking`) `[doc SRC-002]`.
- **When**: Requests are dispatched `[doc SRC-002]`.
- **Then**: `Premium` grants unlimited `Lite` + rate-limited `Pro`; `Advanced` unlocks unlimited `Pro`/`Expert`; `Max` (`$160–$200/mo`) unlocks `Max Thinking` `[doc SRC-002]`.

### R-011: "Unlimited" plans still enforce hidden Agent credit ceilings
- **Given**: A subscriber selects `Premium`, `Advanced`, or `Annual` plans advertised around unlimited features `[doc SRC-002]` `[doc SRC-016]`.
- **When**: Heavy Research Agent or Literature Matrix workflows run `[doc SRC-016]`.
- **Then**: Agent credits (`1,200/mo` reported on Premium, `3,000+` on higher runs) exhaust rapidly—sometimes on a single prompt or within 15 days of an annual plan (`6a29c141...`, `6a5a4236...`, `68e7df43...`) `[doc SRC-016]` `[inf] Q-001`.

### R-012: Long-running Agent sessions risk credit loss without checkpoint recovery
- **Given**: A Research Agent task runs for extended duration (`C-005`) `[doc SRC-016]`.
- **When**: The window stalls, fails, or hits credit exhaustion mid-run (`6a7b3c7a...`, `6a29c141...`) `[doc SRC-016]`.
- **Then**: Consumed credits (`3,000+`) are not refunded and support instructs users to restart in a fresh window (`6a7b3c7a...`) `[doc SRC-016]`.
