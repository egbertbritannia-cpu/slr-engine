# Feature Parity Assessment: Rayyan vs `slr-engine`

Run `parity.py` against `features.csv` to track numeric parity (`Parity: X / 100`). Key structural takeaways:
- **Where `slr-engine` already leads**: Local-first SQLite WAL storage + offline Ollama LLMs (vs cloud-only & `$2,500/yr` ResearchPilot paywall `[doc SRC-001]`), hard human-gated `ai_*` separation, verbatim substring quote enforcement (`evidence.py`), cryptographic SHA-256 protocol/snapshot locks, and backward/forward OpenAlex snowballing (`SCR-06`).
- **Where Rayyan leads**: Programmable keyboard hotkeys & mobile triage (`Essential+`), 15+ workbench facets & keyword highlights, one-click Systematic Auto-Resolver, multi-stage custom extraction forms with PDF viewer, built-in RoB frameworks (ROB2/NOS/MMAT/ROBINS-I), and graphical PRISMA diagram export (`[doc SRC-001]`, `[doc SRC-004]`, `[doc SRC-005]`).
