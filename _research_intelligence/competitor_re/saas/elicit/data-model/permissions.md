# Permissions & Access Matrix (`elicit`)

All roles and public share controls are documented in OpenAPI v2 (`ProjectShare`, `SessionShare`, `LibraryCollection`, `LibrarySource`, `Privacy for Uploaded Papers`) `[doc SRC-003]` `[doc SRC-009]`.

| Resource | Roles | Public Link | Notes | Provenance |
| --- | --- | --- | --- | --- |
| `Project` (`E-008`) | `owner`, `writer`, `reader` | Via attached public session | Sharing via email `POST /projects/{id}/shares` (`registered` / `invited`) | `[doc SRC-003]` |
| `Project` Context Files | `owner`, `writer` (mutate); `reader` (download) | No | `DELETE` removes file from project while keeping session references & issued 30-min URLs intact | `[doc SRC-003]` |
| `SystematicReview` / `Report` / `Agent` Sessions | Collaborator roles via `/shares` | `PUT /sessions/{id}/shares/public` (read-only) | Public share enables unauthenticated read-only viewing | `[doc SRC-003]` |
| `LibraryCollection` (`E-007`) | `owner`, `writer`, `reader` (`direct` or `organization`) | No | Shared collections copy source references for recipients | `[doc SRC-003]` `[doc SRC-022]` |
| `LibrarySource` (`E-006`) | `writer`, `reader` | No | `DELETE` soft-deletes to 30-day trash; Enterprise enforces zero-training default on uploads | `[doc SRC-003]` `[doc SRC-009]` `[doc SRC-022]` |
| API / MCP Server | Plan-gated (`Pro`, `Scale`, `Enterprise`) | No (`Bearer elk_live_*` / OAuth 2.0) | Org admins can cap weekly member spend (`spend_limit_reached`) | `[doc SRC-003]` `[doc SRC-010]` `[doc SRC-011]` |
