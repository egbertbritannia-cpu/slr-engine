# E-002: LiteratureMatrixRow

- **Purpose**: Extracted row inside Literature Review Matrix (`S-002`) pairing an `IndexedPaper` (`E-001`) with dynamic LLM extraction columns `[doc SRC-004]` `[doc SRC-013]`.
- **Key Fields**:
  - `row_id` (`string`), `matrix_id` (`string`), `paper_id` (`string`) `[doc SRC-004]`.
  - `columns_json` (`record<string, string>`), `extracted_at` (`timestamp`), `model_tier` (`Lite | Pro | Expert | Max Thinking`) `[doc SRC-002]` `[doc SRC-004]`.
- **Relationships**: Exported via `ExportJob` (`E-010`) `[doc SRC-011]` `[doc SRC-016]`.
