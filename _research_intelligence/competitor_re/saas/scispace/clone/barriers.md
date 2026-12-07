# Clone Barriers — SciSpace

### BR-001: Proprietary 280M+ Academic Corpus & Search Index
- **Barrier**: SciSpace maintains a hosted 280M+ paper index (`SRC-004`, `SRC-008`, `SRC-017`) larger than OpenAlex's 243M or Elicit's 138M deduplicated subset `[doc SRC-004]` `[doc SRC-008]`.
- **Impact on `slr-engine`**: `slr-engine` queries OpenAlex/Semantic Scholar APIs (`source_adapters.py`) and local RIS/BibTeX imports rather than hosting a 280M-document search cluster.

### BR-002: Multi-Tier Cloud Frontier Model Routing (`Lite` / `Pro` / `Expert` / `Max Thinking`)
- **Barrier**: Cloud model tiers (`$12`–`$200/mo`) and `8`–`16` parallel Agent threads require elastic cloud GPU inference `[doc SRC-002]`.
- **Impact on `slr-engine`**: Single-GPU / CPU local Ollama (`qwen3.5:4b`) runs sequentially via `core/worker.py` without parallel multi-tab commercial frontier reasoning.

### BR-003: Multimodal Bounding-Box Equation, Table & Poster Generation
- **Barrier**: Snipping math equations/tables (`C-003`) and generating slide decks/posters/figures (`S-008`) rely on cloud VLMs and LaTeX/diagram rendering pipelines `[doc SRC-002]` `[doc SRC-005]` `[inf] Q-006`.
- **Impact on `slr-engine`**: Local PyMuPDF (`documents.py`) extracts raw PDF text only and lacks visual bounding-box snipping or slide/poster export.

### BR-004: Horizontal Suite Scope (AI Writer, MS Word Add-in, Paraphraser, Detector)
- **Barrier**: SciSpace bundles manuscript drafting, MS Word Track Changes (`Q-005`), paraphrasing, and AI detection (`S-006`, `S-007`) `[doc SRC-006]` `[doc SRC-007]`.
- **Impact on `slr-engine`**: Deliberately out of scope for a rigorous PRISMA Systematic Literature Review workbench (`AGENTS.md`).

### BR-005: Early Access SaaS API & Hosted Knowledge Folders
- **Barrier**: Hosting multi-tenant `KnowledgeFolder` PDFs (`S-009`) and billing API consumers via Stripe (`$0.015/call`, `$0.001–$1/run`) requires cloud infrastructure `[doc SRC-008]`.
- **Impact on `slr-engine`**: Local SQLite workspace (`SCR-05`) stores PDFs strictly on disk with zero multi-tenant hosting.

### BR-006: Enterprise SSO/SCIM & Team Co-Editing
- **Barrier**: Organization-level SAML/SCIM provisioning and shared team workspaces (`S-012`) require cloud identity infrastructure `[doc SRC-002]`.
- **Impact on `slr-engine`**: Out of scope for single-user local Windows desktop deployment.

### BR-007: Credit-Metered Re-Downloads & Broken SLR Exports (`osf.io/cyu3m_v1`)
- **Barrier**: SciSpace's token-metered export (`R-019`) and critical SLR export defects (`R-018`) stem from cloud paywalling and unpinned generation `[doc SRC-011]` `[doc SRC-016]`.
- **Impact on `slr-engine`**: Explicitly **anti-pattern**—`slr-engine` guarantees free, repeatable, deterministic `SHA-256`-locked exports (`exporting.py`, `snapshot.py`).
