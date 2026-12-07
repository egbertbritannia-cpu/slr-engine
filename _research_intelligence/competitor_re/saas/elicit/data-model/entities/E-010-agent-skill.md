# E-010: AgentSkill

- **Schema Name**: `PublicAgentSessionSkill` `[doc SRC-003]`
- **Purpose**: Reusable `SKILL.md` prompt/instruction package active inside a Research Agent session (`GET /sessions/agents/{sessionId}/skills`) `[doc SRC-003]` `[doc SRC-017]`.
- **Key Fields**:
  - `skillId` (`string`), `source` (`elicit | user`), `displayName` (`string`), `description` (`string`), `revisionId` (`string | null`) `[doc SRC-003]`.
- **Relationships**: Attached to `AgentSession` (`E-005`) `[doc SRC-003]` `[doc SRC-017]`.
