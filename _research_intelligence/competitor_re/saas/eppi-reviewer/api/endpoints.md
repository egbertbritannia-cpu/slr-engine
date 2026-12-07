# API & Architecture Surfaces: EPPI-Reviewer (L4 Public Summary)

EPPI-Reviewer does not publish a public REST OpenAPI specification for customer integrations; `ER-Web-API` is an internal backend consumed by the Angular ER6 SPA (`[doc SRC-008]`). Publicly documented integration & rate-limited surfaces:

| Surface | Protocol / Mechanism | Purpose | Constraints / Notes | Source |
|---|---|---|---|---|
| `ER-Web-API` | Internal HTTPS JSON API | Serves Angular ER6 SPA & Coding App | Rate-limited as of `V6.18.1.0` (2026-07-27) | `[doc SRC-004]`, `[doc SRC-008]` |
| `EPPI Visualiser` | Public web/API portal | Interactive Evidence Gap Map & coding dashboard | Rate-limited as of `V6.18.1.0` | `[doc SRC-004]`, `[doc SRC-008]` |
| OpenAlex Integration | Built-in API client | Living search auto-updating & coverage evaluation (`V6.18.0.0`) | Built into ER Web | `[doc SRC-003]`, `[doc SRC-005]` |
| Zotero Integration | OAuth / Zotero Web API sync | Import references & locate full-text PDFs | Documented in Help topics | `[doc SRC-003]`, `[doc SRC-007]` |
| `EPPI-Mapper` | JSON exchange tool | Generates interactive Evidence Gap Maps | Separate closed companion tool | `[doc SRC-003]`, `[doc SRC-008]` |
