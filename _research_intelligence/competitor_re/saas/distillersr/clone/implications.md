# Product Implications for `slr-engine`

1. **Never hide imported references behind silent allocation filters**: DistillerSR's biggest real-user support confusion (`1r2h3m9`, `[doc SRC-010]`) stemmed from a gap between total uploaded papers and queued review items. Always show exact arithmetic (`uploaded = unique_in_queue + merged_duplicates + excluded_by_filter`).
2. **Adopt `LevelSettings` declarative rigor, skip enterprise bloat**: Making conflict thresholds, QC sampling rates, and required reviewer counts explicit per stage in `protocol_versions` brings DistillerSR-grade methodological rigor to `slr-engine` without enterprise UI complexity.
3. **Expose local GraphRAG via MCP**: DistillerSR highlights Smart Chat + MCP (`[doc SRC-003]`); exposing `slr-engine`'s read-only `evidence_values` + snapshot-locked GraphRAG over local MCP gives researchers safe external LLM interoperability.
