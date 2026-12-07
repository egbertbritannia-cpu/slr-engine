# Charter — SciSpace Reverse Engineering

- **Target product**: SciSpace (`https://scispace.com/`, formerly `typeset.io`) `[doc SRC-001]` `[doc SRC-017]`
- **Vendor**: PubGenius Inc. (Milpitas, CA) `[doc SRC-001]`
- **Access tier**: **L4 Observe-Only** — public pricing page (`scispace.com/pricing`), search-indexed product/SLR/API/refund docs, independent peer-reviewed evaluation studies, Trustpilot (`scispace.com` 1*–5* pages), and Hacker News practitioner comments. No account creation, no login, and no AWS WAF CAPTCHA bypass performed.
- **Comparison target**: `slr-engine` (local-first Windows desktop SLR workbench, Python 3.11, SQLite WAL v19, 79 tables, Streamlit Classic Mac UI `SCR-00`..`SCR-13`, local Ollama).
- **Primary research questions**:
  1. How does SciSpace combine a 280M+ literature index, Copilot PDF math/table snipping, Research Agents, and a PRISMA/PICO SLR workflow across Free/Premium/Advanced/Max tiers? `[doc SRC-002]` `[doc SRC-003]` `[doc SRC-005]`
  2. Why do independent evaluations show both strong Copilot reading UX (`SRC-017`) and severe failure modes (`"terminated our evaluation for SciSpace on the grounds of futility following critical data export issues"` in `SRC-011`, and failure to flag retracted studies in `SRC-012`)? `[doc SRC-011]` `[doc SRC-012]`
  3. What billing, credit-burn, and refund-gate patterns (`24h / <300 credits`) drive SciSpace's polarized 1* vs 5* Trustpilot feedback, and what must `slr-engine` explicitly avoid? `[doc SRC-009]` `[doc SRC-016]`
