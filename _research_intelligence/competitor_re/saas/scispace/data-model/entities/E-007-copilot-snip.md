# E-007: CopilotSnip

- **Purpose**: Bounding-box region capture over an equation, algorithm, or table inside `CopilotDocument` (`E-004`) `[doc SRC-005]` `[doc SRC-017]`.
- **Key Fields**:
  - `snip_id` (`string`), `doc_id` (`string`), `page_number` (`integer`), `bbox_coords` (`object`), `snip_kind` (`equation | algorithm | table`) `[doc SRC-005]` `[doc SRC-017]` `[inf] Q-006`.
  - `explanation_markdown` (`string`) `[doc SRC-005]`.
- **Relationships**: Belongs to `CopilotDocument` (`E-004`) `[doc SRC-005]`.
