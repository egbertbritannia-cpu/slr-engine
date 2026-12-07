# E-004: CopilotDocument

- **Purpose**: Uploaded personal PDF or OA paper opened inside PDF Copilot (`S-003`) for text highlight and math/table bounding-box Q&A `[doc SRC-005]` `[doc SRC-017]`.
- **Key Fields**:
  - `doc_id` (`string`), `folder_id` (`string | null`), `filename` (`string`), `source_type` (`upload | oa_url | library_proxy`) `[doc SRC-008]` `[doc SRC-016]`.
  - `language` (`string`), `parsed_status` (`ready | failed`) `[doc SRC-005]`.
- **Relationships**: Linked to `KnowledgeFolder` (`E-005`) and `CopilotSnip` (`E-007`) `[doc SRC-005]` `[doc SRC-008]`.
