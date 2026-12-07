# Findings — Elicit

### B-001: Search precision is high (41.8%) but sensitivity fails PRISMA replacement (33.3%–39.5%)
Across four systematic review replications (`PMC12483133`), Elicit Pro achieved `41.8%` mean precision versus `7.55%` for traditional Boolean searches, yet averaged only `39.5%` sensitivity (`25.5%–69.2%`) compared to `94.5%` (`91.1%–98.0%`) traditional sensitivity; a second 3-review study (`osf.io/cyu3m_v1`) measured `33.3%` sensitivity, and a third (`10.64898/2026.10.02.26364621`) found `158 / 5,285` search overlap `[doc SRC-028]` `[doc SRC-029]` `[doc SRC-030]`. Even Elicit's own BioASQ benchmark caps at `Recall@200 = 0.708` `[doc SRC-027]`.

### B-002: Explicit non-determinism conflicts with reproducible PRISMA search protocols
Elicit officially warns that repeating the exact same question yields different outputs due to rolling model updates, inherent LLM sampling variance, and intentional query randomization to widen answer diversity `[doc SRC-020]` `[doc SRC-023]`. Furthermore, OpenAPI `PaperSearchRequest.maxResults` is capped by tier (`300` Pro, `500` Scale, `10,000` Enterprise), preventing exhaustive corpus dumps on individual plans `[doc SRC-003]`.

### B-003: Dual-stage quote-backed screening & sentence-grounded extraction work well as adjuncts
In `Full-Text Screening`, Elicit enforces criteria sequentially and attaches verbatim full-text quotes behind exclusions `[doc SRC-005]` `[doc SRC-008]`. In `10.64898/2026.10.02.26364621`, Elicit completed a full review cycle in `3.16 hours` and produced sentence-cited extraction data providing helpful information for `85%` of variables `[doc SRC-030]`. However, `osf.io/cyu3m_v1` recorded `69.1%` overall annotation accuracy and poor Risk of Bias agreement ($\kappa = 0.04$) `[doc SRC-029]`.

### B-004: Quota exhaustion cleanly pauses async workflows rather than corrupting state
Both OpenAPI `SystematicReviewSessionDetail` and `ReportSessionDetail` expose `status: "pausedForInsufficientQuota"` alongside `links.resume` (`POST /sessions/{sessionId}/resume`) and `402 insufficient_quota` (`credits_exhausted` or org `spend_limit_reached` with `resetsAt`) `[doc SRC-003]`. However, public Trustpilot users report opaque credit burn speed (`"runs through credit in no time"`) and slow long-running agent jobs `[doc SRC-032]`.

### B-005: Edge rate-limiting is strict and shared across polling clients (100 req/min/IP -> 5-min block)
Elicit API v2 enforces a global `100 req/min/IP` Cloudflare burst limit across all endpoints—including polling `GET /sessions/*`—and responds with a non-standard flat JSON body `{"error":"Rate limit exceeded",...}` plus a **5-minute IP ban** (`CloudflareRateLimitError`), requiring careful client backoff coordination `[doc SRC-003]`.

### B-006: Browser Extension + EZProxy solves paywalled PDF acquisition locally
By executing institutional fetch inside Chrome/Edge using the researcher's existing library logins and configured EZProxy URL, Elicit adds `+30` percentage points of full-text PDFs on average without ever transmitting university credentials to Elicit servers `[doc SRC-024]`.

### B-007: Unified Library, Projects, and Skills bridge ad-hoc RAG and structured SLR
Uploaded PDFs reside in `LibrarySource` (with Zotero import, Elicit ID / DOI / title-similarity deduplication, and 30-day soft-delete trash), while Research Agent sessions check Library/shared collections *before* querying the 138M public corpus and support modular `SKILL.md` templates and scheduled `Routines` `[doc SRC-003]` `[doc SRC-007]` `[doc SRC-015]` `[doc SRC-017]` `[doc SRC-018]` `[doc SRC-022]`.

### B-008: Retraction filtering exists in Search API but quantitative meta-analysis is absent
`PaperFilters.retracted` supports `exclude_retracted | include_retracted | only_retracted` cleanly at search time `[doc SRC-003]`. Conversely, Elicit lacks quantitative statistical pooling / meta-analysis (`osf.io/cyu3m_v1`), and dual independent human review is gated strictly to `Enterprise` custom contracts `[doc SRC-002]` `[doc SRC-029]`.
