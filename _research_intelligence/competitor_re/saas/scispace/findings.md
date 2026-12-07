# Findings — SciSpace

### B-001: Critical data export failures forced independent SLR benchmark termination
In `osf.io/cyu3m_v1` (evaluating Elicit, SciSpace, and Nested Knowledge on 3 systematic reviews), authors explicitly terminated SciSpace evaluation *"on the grounds of futility following critical data export issues"* `[doc SRC-011]`.

### B-002: Fails to detect or warn against retracted literature (`PMC13134821`)
Across 15 Retraction Watch articles tested in `PMC13134821`, SciSpace failed to achieve a single `5/5` fully accurate answer set, frequently citing retracted papers in topic overviews without retraction warnings (`>40%` error rate) `[doc SRC-012]`.

### B-003: Statistical & citation accuracy breakdowns in specialized/niche reviews
Trustpilot users report SciSpace fabricating or misreporting statistics absent from cited sources (`68f6d37c...`), recommending irrelevant articles on niche themes (`6975c8d3...`), and producing inconsistent AI Detector flags (`68f6d37c...`) `[doc SRC-016]`. Longitudinal testing (`uutfd.1870116`) notes stronger baseline reference authenticity than early ChatGPT-3.5/Claude on standard prompts `[doc SRC-014]`.

### B-004: Opaque credit consumption turns "unlimited" marketing into rapid exhaustion
Although ads promote unlimited usage, Premium/Advanced accounts hit hidden Agent credit ceilings (`1,200`–`3,000+` credits) within a single multi-hour task or one day (`6ae8c036...`, `6a29c141...`, `6a7b3c7a...`, `68e7df43...`), and even re-downloading prior search exports consumes `100s` of tokens (`692334c8...`) `[doc SRC-016]`.

### B-005: Strict 24-hour / <300-credit refund trap & opaque auto-renewal UX
SciSpace's refund policy denies full refunds after `24 hours` OR once `>= 300` Agent credits are spent (`SRC-009`), while users report silent auto-renewals without invoice emails, lost remaining credits immediately upon cancellation (`6a1a8e83...`), and `$144` Annual plan locks after 15 days (`6a5a4236...`) `[doc SRC-009]` `[doc SRC-016]`.

### B-006: Subscribed users still lack full-text PDFs behind publisher paywalls
Paying `$20/mo` does not unlock paywalled full-text PDFs; SciSpace redirects subscribers to connect their university library (`6af032e6...`), and solicits authors via email links to upload PDFs directly (`66fee810...`) `[doc SRC-016]`.

### B-007: PDF Copilot math equation & table snipping drives genuine practitioner praise
Hacker News practitioners (`33750468`, `34405775`, `41080318`) and 4*/5* Trustpilot reviewers (`6a5bbeb9...`, `6a70496a...`) strongly praise SciSpace Copilot's ability to snip equations/algorithms/tables inside uploaded PDFs and accelerate initial paper digestion `[doc SRC-005]` `[doc SRC-016]` `[doc SRC-017]`.

### B-008: Developer API prices Search & Task execution asynchronously around hosted PDF folders
Early Access API separates Search (`~$0.015/call`, up to `100` papers), streaming/async Agent Tasks (`$0.001–$1.00+/run`), and Knowledge Management folders (`$5` free starter credit), mirroring SaaS credit-metered economics `[doc SRC-008]`.
