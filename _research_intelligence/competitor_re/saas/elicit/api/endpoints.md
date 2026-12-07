# API & MCP Surface — Elicit

- **Production Base URL**: `https://elicit.com/api/v2` (OpenAPI 3.1.0, `v2.0.0`, `48` paths, `78` schemas) `[doc SRC-003]`
- **Hosted MCP Endpoint**: `https://elicit.com/api/mcp` with OAuth 2.0 discovery at `https://elicit.com/api/mcp/.well-known/oauth-protected-resource` `[doc SRC-003]` `[doc SRC-011]`
- **Auth & Tier Gate**: `Authorization: Bearer elk_live_*` (requires `Pro`, `Scale`, or `Enterprise`) `[doc SRC-003]` `[doc SRC-010]`
- **Global Burst Limit**: `100 req/min/IP` across all endpoints including polling; breach returns `429` `CloudflareRateLimitError` and triggers a **5-minute IP block** `[doc SRC-003]`.
- **Quota Pause Envelope**: `402 insufficient_quota` (`credits_exhausted` or `spend_limit_reached` with `resetsAt`), or async session `status: "pausedForInsufficientQuota"` resumed via `POST /sessions/{id}/resume` `[doc SRC-003]`.

## Endpoints by Domain (`48` OpenAPI Paths) `[doc SRC-003]`
- **Search (`2`)**: `POST /search/papers` (`semantic|keyword`, `elicit|pubmed`, `retracted` filter, tier caps `300/500/10,000`), `POST /search/trials`.
- **Workflows & Sessions (`18`)**: `GET /sessions`, `PATCH /sessions/{sessionId}`, `POST /sessions/{sessionId}/resume`, `POST|GET|DELETE /sessions/{sessionId}/shares`, `PUT|DELETE /sessions/{sessionId}/shares/public`, `POST|GET /sessions/reports{,/sessionId}`, `POST|GET /sessions/systematic-reviews{,/sessionId}`, `POST|GET /sessions/agents{,/sessionId}`, `GET .../events` (cursor), `POST .../messages`, `GET .../artifacts`, `GET .../artifacts/{artifactId}/content`, `GET .../artifacts/{artifactId}/download` (30-min signed URL), `GET .../skills`, `GET .../sources`, `POST .../stop`.
- **Files (`1`)**: `POST /files` (presigned 30-min PUT; `<= 30 MiB/file`, `<= 100` files, `10 GB` pool).
- **Library (`10`)**: `GET|POST /library/sources`, `GET|DELETE /library/sources/{sourceId}`, `GET /library/sources/{sourceId}/full-text`, `POST /library/imports`, `GET /library/imports/{importId}`, `GET|POST /library/collections`, `GET|PATCH|DELETE /library/collections/{collectionId}`, `POST|DELETE /library/collections/{collectionId}/sources`.
- **Projects (`8`)**: `POST|GET /projects`, `GET /projects/{projectId}`, `GET|POST /projects/{projectId}/files`, `DELETE /projects/{projectId}/files/{fileId}`, `GET .../content`, `GET .../download`, `GET /projects/{projectId}/sessions`, `POST|GET /projects/{projectId}/shares`, `GET /projects/{projectId}/summary`.
- **Routines (`8`)**: `GET|POST /routines`, `GET|PATCH /routines/{id}`, `POST /routines/{id}/{archive,pause,restore,resume,run}`, `GET /routines/{id}/runs`.
- **Usage (`1`)**: `GET /usage` (returns `hasUsageRemaining`, `percentUsed`, `periodStart`, `periodEnd`, `extraUsage`; returns `409` if usage data unready).
