# E-011: Routine

- **Schema Name**: `Routine` `[doc SRC-003]`
- **Purpose**: Scheduled recurring Research Agent automation (`POST /routines`) running daily or weekly in an IANA timezone `[doc SRC-003]` `[doc SRC-018]`.
- **Key Fields**:
  - `id` (`string`), `name` (`string`), `instruction` (`string`), `sessionId` (`string`) `[doc SRC-003]`.
  - `status` (`active | paused`), `pauseReason` (`string | null`), `removedAt` (`string | null`), `removedReason` (`user | session_removed | session_deleted | null`) `[doc SRC-003]`.
  - `schedule` (`object`: cadence + IANA timezone), `ownerNotificationLevel` (`all_runs | output_or_attention | attention_only | none`), `connectorAccess` (`boolean`) `[doc SRC-003]`.
- **Relationships**: Spawns `AgentSession` (`E-005`) runs tracked via `GET /routines/{id}/runs` `[doc SRC-003]`.
