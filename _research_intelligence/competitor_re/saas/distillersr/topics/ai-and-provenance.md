# AI Architecture & Provenance: DistillerSR

1. **Multi-Engine AI Stack**:
   - **AI Re-Rank (`enable_rerank`)**: Continuous active-learning reordering of screening queues, claimed to cut screening effort up to 70% (`[doc SRC-003]`, `[doc SRC-005]`).
   - **Smart Screening + Independent Validation**: GenAI T&A screening (`Smart Screening` / `DAISY`) paired with an independent validating AI and exclusion double-check (`[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`).
   - **AI Classifier Manager**: Custom closed-ended classifiers built on existing review data (Institutional+, `[doc SRC-001]`, `[doc SRC-003]`).
   - **Smart Evidence Extraction (SEE)**: GenAI extraction from PDF tables and prose linking `ai_evidence` spans (`[doc SRC-003]`, `[doc SRC-005]`).
   - **Smart Chat + MCP**: Agentic RAG over validated repository evidence, optionally bridging customer-owned LLMs via Model Context Protocol (`MCP`) (`[doc SRC-003]`).
2. **Governance Contrast vs `slr-engine`**: DistillerSR adheres to NIST AI principles and FDA 21 CFR Part 11 audit trails on cloud tenants (`[doc SRC-003]`), whereas `slr-engine` enforces 100% local Ollama inference (`qwen3.5:4b`) + hard human-gated `ai_*` table isolation + normalized-substring quote verification (`evidence.py`).

## Not tested
- Exact underlying LLM provider(s) and token limits inside Smart Screening & SEE (`Q-004`).
