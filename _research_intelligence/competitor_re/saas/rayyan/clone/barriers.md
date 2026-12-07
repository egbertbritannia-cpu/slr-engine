# Clean-Room Clone & Adoption Barriers: Rayyan

### BR-001 Paywalled Essential Workflow Primitives
- **Observation**: PRISMA flow diagrams, Systematic Auto-Resolver, programmable keyboard shortcuts, and bulk multi-select actions sit behind the Essential paywall (`$4.99-$8.33/seat/mo`), while RoB (NOS/MMAT) and ResearchPilot require Advanced (`$8.33-$13.33/mo`) or Business (`$2,500/yr` min) (`[doc SRC-001]`, `[doc SRC-013]`).
- **Implication for `slr-engine`**: Keeping keyboard triage, automated dedup, PRISMA export, and RoB completely free and local-first eliminates Rayyan's biggest frustration for scoping/academic teams.

### BR-002 Non-Enterprise Support & Documentation Gaps
- **Observation**: Paid individual/lower-tier users report minimal support ("No assistance available whatsoever unless you buy the enterprise license", `[doc SRC-012]`), and PMC6958795 recorded Rayyan's worst score for finding/using Help (`[doc SRC-009]`).
- **Implication for `slr-engine`**: Offline embedded help guides and deterministic error diagnostics reduce support dependency.

### BR-003 API & Ecosystem Paywall Lock-In
- **Observation**: Official REST API & `rayyan-python-sdk` access requires Enterprise custom licensing (`[doc SRC-001]`, `[doc SRC-005]`), pushing non-Enterprise users into fragile unofficial scrapers/wrappers (`[doc SRC-007]`, `[doc SRC-008]`).
- **Implication for `slr-engine`**: Direct local SQLite + open Python module access removes API paywalls entirely.

### BR-004 Cloud LLM Data Governance
- **Observation**: ResearchPilot dispatches screening/extraction through cloud LLMs (`gpt-4.1-mini` etc., `[doc SRC-005]`), creating friction for confidential/unpublished manuscripts (`[doc SRC-015]`).
- **Implication for `slr-engine`**: Local Ollama (`qwen3.5:4b`) + `ai_*` staging tables preserve data sovereignty natively.
