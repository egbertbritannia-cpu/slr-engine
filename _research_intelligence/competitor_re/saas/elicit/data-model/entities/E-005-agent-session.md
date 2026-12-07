# E-005: AgentSession

- **Schema Name**: `AgentSessionDetail` `[doc SRC-003]`
- **Purpose**: Conversational multi-turn Research Agent session (`POST /sessions/agents`) supporting Library-first retrieval, uploaded files, Skills, and downloadable artifacts `[doc SRC-003]` `[doc SRC-015]`.
- **Key Fields**:
  - `sessionId` (`string`), `type` (`string`), `title` (`string`), `url` (`string`), `createdAt` (`string`), `isPublic` (`boolean`) `[doc SRC-003]`.
  - `status` (`processing | pausedForInsufficientQuota | completed | failed | unknown`) `[doc SRC-003]`.
  - `source` (`user | api | mcp | agent_session`) `[doc SRC-003]`.
  - `links` (`SessionLinks`) `[doc SRC-003]`.
- **Relationships**: Owns `AgentArtifact` (`E-009`), binds `AgentSkill` (`E-010`), runs under `Routine` (`E-011`), and links to `Project` (`E-008`) `[doc SRC-003]`.
