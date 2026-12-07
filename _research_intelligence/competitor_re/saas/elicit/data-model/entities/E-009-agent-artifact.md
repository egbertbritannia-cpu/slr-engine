# E-009: AgentArtifact

- **Schema Name**: `PublicAgentArtifact` `[doc SRC-003]`
- **Purpose**: Deliverable file or export produced by a Research Agent session (`GET /sessions/agents/{sessionId}/artifacts`) `[doc SRC-003]`.
- **Key Fields**:
  - `artifactId` (`string`), `filename` (`string`), `format` (`string | null`), `contentType` (`string | null`), `sizeBytes` (`number | null`), `createdAt` (`string | null`) `[doc SRC-003]`.
  - `kind` (`agent-saved-file | agent-delivered-file | prose-export | presentation-export | figure-export | report-asset | report-citation`) `[doc SRC-003]`.
- **Relationships**: Owned by `AgentSession` (`E-005`) and downloadable via 30-minute signed URLs `[doc SRC-003]`.
