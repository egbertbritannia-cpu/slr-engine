# Topic: API v2, Hosted MCP & Scheduled Routines (`elicit`)

Unlike traditional GUI-only SLR tools, Elicit treats programmatic workflows and living monitors as first-class API primitives (`SRC-003`, `SRC-010`, `SRC-011`, `SRC-018`) `[doc SRC-003]` `[doc SRC-011]`:

1. **Async Session State Machine (`202 Accepted` + Links)**: Reports, Systematic Reviews, and Agents share a uniform `SessionStatus` (`processing`, `pausedForInsufficientQuota`, `completed`, `failed`, `unknown`) and explicit HATEOAS `links.self` / `links.resume` (`R-026`) `[doc SRC-003]`.
2. **Cursor Event Streaming for Agents**: `GET /sessions/agents/{id}/events` returns reduced deterministic event snapshots (`ReducedAgentEvent`) rather than fragile raw WebSocket streams, enabling reliable CLI/MCP polling `[doc SRC-003]`.
3. **Hosted OAuth MCP Server (`https://elicit.com/api/mcp`)**: Exposes Elicit search, library, projects, and synthesis directly to external agents (Claude Desktop, Cursor, custom CLI tools) via standard `.well-known/oauth-protected-resource` discovery `[doc SRC-003]` `[doc SRC-011]`.
4. **Routines with Concurrency Locking**: Scheduled daily/weekly agent runs support timezone awareness, notification thresholds (`all_runs`, `output_or_attention`, `attention_only`, `none`), and `409 routine_run_already_pending` single-flight guards (`R-023`, `R-024`) `[doc SRC-003]`.
5. **Cloudflare Edge Coupling Risk**: Sharing `100 req/min/IP` across all polling and tool calls (`R-025`) creates a `5-minute` blast-radius lockout for NAT/office/shared-IP teams unless clients centralize polling backoff `[doc SRC-003]`.

## Not tested
Live MCP OAuth token refresh behavior and `connectorAccess` permission scoping on `Routine` runs were not exercised.
