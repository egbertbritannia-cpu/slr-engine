# C-006: Research Agent Event & Artifact Stream

- **Used on**: `S-008`, `S-010`, `S-011`, `S-012` `[doc SRC-003]` `[doc SRC-015]`
- **Purpose**: Incremental timeline rendering `ReducedAgentEvent` steps (`GET /sessions/agents/{id}/events`), active `PublicAgentSessionSkill` badges, separated Library vs external `PublicAgentSessionSource` citations, and `PublicAgentArtifact` 30-minute download cards `[doc SRC-003]` `[doc SRC-015]`.
- **State & Data**: Event cursor (`nextCursor`), turn status, artifact list, active stop signal (`POST .../stop`) `[doc SRC-003]`.

## Not tested
Live event polling backoff cadence under Cloudflare `100 req/min/IP` limits was not stress-tested.
