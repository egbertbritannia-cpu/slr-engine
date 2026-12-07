# Project Overview (`slr-engine`)

## 1. Identity & Repository Metadata (`[VERIFIED]`)

- **Package Name & Version**: `slr-engine` `0.1.0` (`pyproject.toml#L1-L7`), packaged in `dist/` as `0.1.0-ai.16`, `0.1.0-prototype.1`, and `0.1.0-prototype.2`.
- **Git Remote & Branch**: `https://github.com/egbertbritannia-cpu/slr-engine.git`, branch `main` at `d059531662c7e4ac0d782ba038185417c16a2ac4` (`22` local commits vs `3` on `origin/main` `1d3aae1` = **`19` commits ahead**).
- **Secondary Worktree**: `.venv/worktrees/slr-test-tooling` (`848c076`).
- **Runtime Stack**: Python `3.11.16` (`.venv` & `.github/workflows/windows.yml`), SQLite `3.50.4` (`WAL`, `foreign_keys=ON`), Streamlit `1.68.0`, PyMuPDF `1.28.2`, RapidFuzz `3.14.7`, scikit-learn `1.9.1`, HTTPX `0.29.0`, local Ollama (`qwen3.5:4b`, `nomic-embed-text`).
- **Codebase Footprint**:
  - `src/slr_engine/`: `63` Python modules (`10,386` LOC), `1` CSS file (`81` LOC), `1` font notice, `4` pixel `.ttf` fonts.
  - `tests/`: `40` Python test modules (`2,618` LOC) + `14` fixtures (`12` text + `2` binary).
  - `scripts/`: `3` PowerShell scripts (`setup.ps1`, `start.ps1`, `package.ps1` = `85` LOC).
  - `docs/`: `33` Markdown specifications, implementation plans, maintenance logs, and acceptance reports.

## 2. Core Value Proposition (`[VERIFIED]`)

`slr-engine` enforces **deterministic database invariants around untrusted local LLM assistance**:
1. **Anti-HARKing Protocol Freeze**: Canonical JSON `SHA-256` protocol lock required before official search, screening, extraction, synthesis, or export (`workflows/protocol.py`).
2. **Zero-Silent-Drop Ingestion**: Raw search/import files hashed on disk; malformed records routed to `source_errors`; exact-DOI merges separated from human-reviewed `RapidFuzz >= 92` fuzzy candidates (`workflows/search/`).
3. **Human-Gated AI Proposals**: AI outputs land strictly in `ai_*` proposal tables (`v1_paper`, `v2_page`, `evidence_page`, `critic_evidence`, `graph_pair`, `rag_question`) and require verbatim substring verification + explicit human promotion before entering official PRISMA/evidence state.
4. **Coursework & PRISMA Readiness Gates**: Operationalizes FPT University SWT302 Week 7 RBL-1 & RBL-2 gates (`P1`–`P5`, blind 20% V1 cross-check $\kappa$, $\ge 20\%$ evidence audit, `GAP-T/M/D/C`).
