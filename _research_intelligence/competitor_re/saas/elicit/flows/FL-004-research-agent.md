# FL-004: Research Agent Interactive Loop, Skills & Artifacts

- **Goal**: Execute open-ended, Library-first multi-turn research with custom files, reusable `SKILL.md` skills, incremental cursor events, and downloadable artifacts `[doc SRC-003]` `[doc SRC-015]` `[doc SRC-017]`.
- **Screens**: `S-001` -> `S-012` -> `S-008` -> `S-010`
- **Steps**:
  1. Client uploads local PDFs/CSVs via `POST /files` (`<= 30 MiB`, `<= 100` files, 30-min presigned PUT) and starts `POST /sessions/agents` (`R-016`) `[doc SRC-003]`.
  2. Agent loads selected `SKILL.md` skills (`GET /sessions/agents/{id}/skills`, `S-012`) (`R-017`) `[doc SRC-003]` `[doc SRC-017]`.
  3. When scholarly sources are needed, Agent queries the user's Library and shared collections *before* falling back to the 138M corpus, separating `PublicAgentSessionSource` origin types (`R-018`) `[doc SRC-003]` `[doc SRC-015]`.
  4. UI/client polls `GET /sessions/agents/{id}/events` with cursor pagination (`R-025` rate limits), posts follow-ups (`POST .../messages`), or cancels (`POST .../stop`) `[doc SRC-003]`.
  5. User downloads generated artifacts via signed 30-minute URLs (`GET .../artifacts/{artifactId}/download`) or attaches the session to a Project (`S-010`) `[doc SRC-003]` `[doc SRC-019]`.

## Not tested
Live SSE/cursor latency and token burn per Agent turn (`Q-003`) were not measured directly.
