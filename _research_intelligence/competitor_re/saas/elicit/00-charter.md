# Charter — Elicit Reverse Engineering

- **Target product**: Elicit (`https://elicit.com/`, `https://elicit.com/api/v2`, `https://elicit.com/api/mcp`) `[doc SRC-001]` `[doc SRC-003]`
- **Vendor**: Elicit Research Inc. (spun out of Ought) `[doc SRC-025]` `[doc SRC-033]`
- **Access tier**: **L4 Observe-Only** — public website, pricing page, 81-article Intercom Help Center (`support.elicit.com`), full OpenAPI 3.1.0 v2.0.0 JSON specification (`elicit_openapi.json`), official GitHub repositories, peer-reviewed evaluation studies, Trustpilot, and Hacker News. No account creation, no login, and no paywall circumvention performed.
- **Comparison target**: `slr-engine` (local-first Windows desktop SLR workbench, Python 3.11, SQLite WAL v19, 79 tables, Streamlit Classic Mac UI `SCR-00`..`SCR-13`, local Ollama).
- **Primary research questions**:
  1. How does Elicit architect its 6-stage Systematic Review pipeline, interactive Research Agent, Routines, and Projects across its OpenAPI v2 schemas (`48` paths, `78` schemas)? `[doc SRC-003]` `[doc SRC-004]`
  2. How does Elicit enforce citation/quote grounding and why do independent benchmarks measure 33.3%–39.5% search sensitivity despite high precision? `[doc SRC-008]` `[doc SRC-028]` `[doc SRC-029]`
  3. Which Elicit patterns (sentence-level extraction provenance, EZProxy browser retrieval, `SKILL.md` extraction templates, async quota-pausable sessions) strengthen or violate `slr-engine`'s local-first human-gated invariants?
