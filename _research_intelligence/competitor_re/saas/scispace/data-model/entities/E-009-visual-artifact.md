# E-009: VisualArtifact

- **Purpose**: Generated presentation deck, scientific figure, conference poster (`Advanced+`), or PDF-to-mindmap artifact (`S-008`) `[doc SRC-001]` `[doc SRC-002]` `[doc SRC-010]`.
- **Key Fields**:
  - `artifact_id` (`string`), `task_id` (`string`), `kind` (`slides | figure | poster | mindmap`), `export_url` (`string | null`) `[doc SRC-001]` `[doc SRC-002]`.
- **Relationships**: Emitted by `AgentTaskRun` (`E-008`) `[doc SRC-010]`.
