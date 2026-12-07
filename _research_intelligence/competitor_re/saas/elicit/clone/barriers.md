# Clone Barriers — Elicit

### BR-001: Proprietary 138M-paper deduplicated semantic + citation index
- **Barrier**: Elicit pre-merges Semantic Scholar (200M+), OpenAlex (243M), PubMed (33M+), and ClinicalTrials.gov (545k) into a 138M-paper hosted embedding & citation index updated weekly `[doc SRC-021]`.
- **Impact on `slr-engine`**: `slr-engine` stays offline/local-first and queries OpenAlex/Semantic Scholar live (`source_adapters.py`) rather than hosting a multi-terabyte dense vector corpus (`Q-001`).

### BR-002: Cloud Frontier LLM Inference Budget & Unified Credit Pool
- **Barrier**: Elicit routes multi-step extraction, full-text screening, and long-context Agent reasoning to frontier commercial LLM APIs billed via unified monthly pools and `$100` overage blocks `[doc SRC-002]` `[doc SRC-023]` `[inf] Q-004`.
- **Impact on `slr-engine`**: Local `qwen3.5:4b` via Ollama (`core/ollama.py`) avoids token costs and cloud leakage, at the cost of slower CPU/consumer-GPU throughput on `5,000+` full texts.

### BR-003: Multimodal Figure & Table Extraction (Scale+ Tier)
- **Barrier**: Parsing complex PDF figures, charts, and multi-page tables relies on heavy cloud VLM/OCR pipelines (`Premium PDF parsing` and Scale figure extraction) `[doc SRC-002]` `[doc SRC-012]`.
- **Impact on `slr-engine`**: Local PyMuPDF/text extraction cannot parse charts/figures without adding a local VLM pipeline.

### BR-004: Paywalled Full-Text Fetch via Signed Browser Extension + EZProxy
- **Barrier**: Adding `+30pp` full-text PDF coverage relies on distributing signed Chrome/Edge extensions interacting with active university publisher cookies and EZProxy redirects `[doc SRC-024]` `[inf] Q-009`.
- **Impact on `slr-engine`**: `slr-engine` (`documents.py`) currently fetches open-access PDFs via Unpaywall and manual file imports without browser-extension session piggybacking.

### BR-005: Enterprise Zero-Training Contracts, SSO & Multi-User RBAC
- **Barrier**: Cloud multi-tenancy, SAML SSO, org weekly spend caps, and zero-training DPAs require hosted infrastructure `[doc SRC-002]` `[doc SRC-009]`.
- **Impact on `slr-engine`**: Out of scope for single-user offline Windows desktop SQLite architecture (`AGENTS.md`).

### BR-006: Hosted OAuth 2.0 MCP Server & Scheduled Cloud Routines
- **Barrier**: 24/7 cloud cron `Routines` (`S-011`) and `https://elicit.com/api/mcp` remote OAuth expose always-on endpoints `[doc SRC-003]` `[doc SRC-011]`.
- **Impact on `slr-engine`**: Desktop app only executes background worker jobs (`core/worker.py`) while the local process runs.

### BR-007: Stochastic Non-Determinism Conflicts with SLR Protocol Locks
- **Barrier**: Elicit acknowledges repeat queries return different answers due to model updates and sampling randomness `[doc SRC-023]`.
- **Impact on `slr-engine`**: Deliberately **not** replicated—`slr-engine` preserves `SHA-256` protocol/snapshot locking and deterministic human-gated review (`protocol.py`, `snapshot.py`).
