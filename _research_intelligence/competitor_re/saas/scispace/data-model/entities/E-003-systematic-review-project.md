# E-003: SystematicReviewProject

- **Purpose**: Guided SLR workspace (`S-004`) encapsulating PICO/PICOS framing, multi-database query mappings, dual screening, RoB, and PRISMA flow counts `[doc SRC-003]` `[inf] Q-003`.
- **Key Fields**:
  - `slr_id` (`string`), `research_question` (`string`), `picos_json` (`object`), `target_databases` (`Scholar | PubMed | arXiv`) `[doc SRC-003]`.
  - `prisma_counts_json` (`object`), `rob_checklist_type` (`string | null` `[inf] Q-010`) `[doc SRC-003]`.
- **Relationships**: Contains screened `IndexedPaper` (`E-001`) records and feeds `ExportJob` (`E-010`) `[doc SRC-003]` `[doc SRC-011]`.
