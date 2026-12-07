# Open Questions (`[inf]` Ledger) — SciSpace

### Q-001: Exact internal credit cost formula per Agent action
Exact credit burn rates across Lite, Pro, Expert, and Max Thinking models, Deep Research vs SLR Agent runs, and re-export downloads (`692334c8...`, `6a29c141...`) are undocumented publicly `[doc SRC-002]` `[doc SRC-016]`.

### Q-002: Root cause of critical data export issues in `osf.io/cyu3m_v1`
Exact CSV/XLSX/RIS export bug (row truncation, schema mismatch, or missing metadata fields) that forced futility termination in `osf.io/cyu3m_v1` could not be inspected live under L4 rules `[doc SRC-011]`.

### Q-003: Exact SLR dual-screening UI and Cohen's kappa implementation
Whether SciSpace's SLR workflow (`SRC-003`) persists blind dual-reviewer disagreement logs and computes formal Cohen's kappa inside its SPA `[doc SRC-003]`.

### Q-004: Exact Developer API OpenAPI schema & endpoint paths
Full HTTP paths, request/response JSON schemas, and webhook/polling payloads for the Early Access Search, Task, and Knowledge Management APIs beyond public pricing/capability summaries `[doc SRC-008]`.

### Q-005: Exact MS Word Track Changes add-in architecture
Authentication flow, diff granularity, and citation formatting engine inside the Advanced+ MS Word Track Changes integration `[doc SRC-006]`.

### Q-006: Exact PDF full-text OCR & bounding-box math snipping pipeline
Underlying LaTeX OCR / multimodal model used when a user drags a bounding box over an equation or table in SciSpace Copilot `[doc SRC-005]` `[doc SRC-017]`.

### Q-007: Exact AWS WAF / Terms of Service clauses behind CAPTCHA
Full dispute resolution, AI training opt-out, and data-retention clauses on `scispace.com/terms` blocked by AWS WAF CAPTCHA during L4 capture `[doc SRC-009]` `[doc SRC-016]`.

### Q-008: Exact credit rollover vs expiration reset mechanics on Annual plans
Why an Annual plan purchaser (`6a5a4236...`) lost access after 15 days and why canceling removes remaining monthly credits immediately (`6a1a8e83...`) `[doc SRC-016]`.

### Q-009: Exact PDF library provenance separation in Literature Review vs Copilot
Whether uploaded Knowledge Management / Copilot library PDFs cross-pollinate into the public `280M+` index or stay strictly tenant-isolated `[doc SRC-008]` `[doc SRC-015]`.

### Q-010: Exact Risk-of-Bias checklist templates inside SLR Agent
Which standardized checklists (RoB 2, ROBINS-I, JBI, NOS) are natively supported inside `S-004` vs prompt-generated ad hoc `[doc SRC-003]`.
