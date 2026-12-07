# E-005: KnowledgeFolder

- **Purpose**: Personal or team PDF collection managed in `/library` (`S-009`) and Knowledge Management API (`S-011`) `[doc SRC-008]` `[doc SRC-017]`.
- **Key Fields**:
  - `folder_id` (`string`), `name` (`string`), `workspace_id` (`string`), `visibility` (`private | team`) `[doc SRC-008]` `[inf] Q-009`.
- **Relationships**: Groups `CopilotDocument` (`E-004`) uploads for Agent Task (`E-008`) grounding `[doc SRC-008]`.
