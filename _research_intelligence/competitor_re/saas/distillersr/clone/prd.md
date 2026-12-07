# Clean-Room PRD: DistillerSR-Parity Upgrades for `slr-engine`

1. **Continuous QC Sampling Mode (`F-006`)**: Extend `crosscheck.py` beyond a single 20% post-hoc blind packet to support ongoing continuous QC sampling (`enable_continuous_qc` style) during live screening (`[doc SRC-005]`).
2. **Conditional / Repeatable Extraction Sub-Forms (`F-011`)**: Upgrade `SCR-07` (`extraction.py`) to support repeatable child rows per study (e.g., multiple intervention arms or outcome timepoints per paper) (`[doc SRC-005]`).
3. **Custom Query & JMESPath Report Builder (`F-014`)**: Add saved query presets and column/consensus filters to `SCR-13` (`exporting.py`) inspired by `DataramaRequest` (`[doc SRC-005]`).
4. **Living Search Auto-Sync (`F-002`)**: Add scheduled/incremental OpenAlex & Semantic Scholar delta checks in `discovery.py` analogous to `LitConnect` (`[doc SRC-001]`).
5. **Local MCP Server Adapter (`F-015`)**: Expose `slr-engine`'s snapshot-locked GraphRAG (`ai/rag.py`) and validated `evidence_values` as a read-only local MCP server for researchers' own IDE/LLM tools (`[doc SRC-003]`).
