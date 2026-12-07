# Open questions

| ID | Question | Why it matters | How to answer | Status |
|---|---|---|---|---|
| Q-001 | Why does `parsif.al` lack a dedicated Terms of Service / Privacy Policy page linked in the footer? | Hosted SaaS lacks explicit GDPR DPA, retention, or reverse-engineering clauses. | Contact `support@parsif.al` or check repository legal docs (`#49`). | open |
| Q-002 | What exact URL slugs map inside an authenticated review (`/<user>/<review>/planning/...`) on `parsif.al`? | L4 observation did not log in; `parsif.al/login/` also returned `HTTP 500` in Nov 2026 (`#163`–`#165`). | Observe authenticated URLs once `parsif.al` login stabilizes or in local M1 teardown. | open |
| Q-003 | Does `parsif.al` enforce any rate limit or max study count per BibTeX upload/paste? | Important for scaling large SLRs (`1,000+` papers). | Inspect upload response on an authorized L1 session. | open |
| Q-004 | Which exact metadata fields does `parsif.al`'s duplicate detector compare across Sources? | Needed to compare precision against `slr-engine` `dedup.py`. | Cross-reference with M1 `oss/parsifal.md` behavioral summary. | open |
| Q-005 | What exact error triggers `Error 500` at `parsif.al/login/` (`#134`, `#137`, `#156`, `#163`–`#165`)? | Recurring production outage blocking researchers from their reviews since 2024–2026. | Maintainer server logs on `parsif.al` (external ops). | open |
| Q-006 | Why does deleting a Quality Assessment question delete Data Extraction data (`#133`)? | Severe relational cascade / shared-table defect to avoid in `slr-engine`. | Verify cascade behavior in M1 teardown (`oss/parsifal.md`). | open |
| Q-007 | How does the `parsif.al` `.docx` report structure its exported tables and protocol sections? | Needed to evaluate report fidelity vs PRISMA 2020. | Export a sample `.docx` from an L1 test review. | open |
| Q-008 | Does `parsif.al` impose any PDF upload or attachment storage at all? | Issue `#159` suggests full-text PDF retrieval/storage is completely missing between selection and QA. | Confirm absence of PDF attachment widget in Conducting tabs. | open |
| Q-009 | Are Scopus and ScienceDirect API keys on `parsif.al` expired or misconfigured (`#54`, `#109`, `#149`)? | Determines whether direct search preview works on hosted SaaS. | Attempt search preview when logged in (or check Elsevier API deprecation). | open |
| Q-010 | What causes duplicate `DataExtraction` rows (`get() returned more than one DataExtraction -- it returned 2!`, `#162`)? | Breaks Excel export and blocks field edits for affected studies. | Concurrency/double-submit race without DB unique constraint [inf]. | open |
