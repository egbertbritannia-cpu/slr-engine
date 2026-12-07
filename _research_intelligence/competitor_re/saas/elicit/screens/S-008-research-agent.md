# S-008: Research Agent Session Canvas

- **Route**: `/agents/{id}` `[doc SRC-003]` `[doc SRC-015]`
- **Purpose**: Interactive conversational research agent executing multi-step search, Library-first retrieval, file analysis (`POST /files`), Skills invocation, and artifact generation `[doc SRC-003]` `[doc SRC-015]` `[doc SRC-017]`.
- **Features**: `F-013`, `F-014`, `F-021`, `F-022`
- **Components**: `C-001`, `C-004`, `C-006`, `C-008`
- **Key Elements**:
  - Incremental agent event timeline (`C-006`) fed by `GET /sessions/agents/{id}/events` showing reasoning steps, tool calls, and explicit separation of **Library sources** vs **wider search sources** (`PublicAgentSessionSource`) `[doc SRC-003]` `[doc SRC-015]`.
  - Follow-up composer (`POST /sessions/agents/{id}/messages`), file upload attachment (`<= 100` files, `<= 30 MiB` each), Skill selector (`PublicAgentSessionSkill`), and Stop execution button (`POST .../stop`) `[doc SRC-003]` `[doc SRC-015]` `[doc SRC-017]`.
  - Artifact panel listing generated reports, CSVs, and charts with signed 30-minute download URLs (`PublicAgentArtifact`) `[doc SRC-003]`.
- **Flows**: `FL-004`
- **Rules**: `R-016`, `R-017`, `R-018`

## Not tested
Live multi-turn long-context failure modes and mid-turn `stop` cancellation latency were not executed.
