# Topic: AI Provenance, Citation Tracing & SLR Reliability (`scispace`)

SciSpace illustrates a sharp divergence between **interactive single-paper reading UX** (`SRC-005`, `SRC-017`) and **PRISMA-grade systematic review integrity** (`SRC-011`, `SRC-012`, `SRC-016`) `[doc SRC-011]` `[doc SRC-012]` `[doc SRC-017]`:

## 1. Provenance & Citation Tracing Mechanisms
- **Repository-Anchored Citations (`C-006`)**: SciSpace Copilot, ResearchGPT, and AI Writer anchor claims to records inside its `280M+` index (`SRC-004`, `SRC-017`). In longitudinal citation testing (`uutfd.1870116`), specialized tools (Elicit & SciSpace) beat early general LLMs (`ChatGPT-3.5`, `Claude`) on reference authenticity `[doc SRC-014]` `[doc SRC-017]`.
- **Tiered `"Citation-verified reports"` (`R-014`)**: Additional verification is gated behind `Advanced` (`$70/$90`) and `Max` (`$160/$200`) subscriptions (`SRC-002`) rather than enforced uniformly across all plans `[doc SRC-002]`.
- **Equation & Table Bounding-Box Grounding (`F-007` / `R-008`)**: Copilot lets users highlight exact visual regions (math formulas, algorithms, tables) to constrain AI explanation context (`SRC-005`, `SRC-017`) `[doc SRC-005]` `[doc SRC-017]`.

## 2. Empirical Failures & Trust Breakdowns
- **Retracted Literature Blindness (`PMC13134821` / `R-006`)**: Across 15 Retraction Watch studies (`5` questions each), SciSpace failed to achieve a single `5/5` correct response set, repeatedly summarizing retracted studies without warnings (`>40%` error rate) `[doc SRC-012]`.
- **Critical SLR Export Futility (`osf.io/cyu3m_v1` / `R-018`)**: Independent systematic reviewers terminated their SciSpace evaluation early *"on the grounds of futility following critical data export issues"* `[doc SRC-011]`.
- **Statistical Fabrication & Niche Search Drift (`SRC-016`)**: Fact-checking Trustpilot reviewers document invented statistics absent from cited papers (`68f6d37c...`), irrelevant recommendations on narrow topics (`6975c8d3...`), and non-faithful summaries `[doc SRC-016]`.
- **Paid Subscription Paywall Friction (`R-009`)**: Subscribers paying `$20/mo` discover full-text PDFs still require institutional library authentication (`6af032e6...`), leaving extraction dependent on abstract/metadata snippets unless PDFs are manually uploaded `[doc SRC-016]`.

## 3. Direct Lessons for `slr-engine`
- **Adopt**: Bounding-box **equation & table region snipping** inside the local PDF viewer (`SCR-05` / `SCR-07`) so researchers can clarify dense formulas/tables via local Ollama vision or OCR (`F-007`).
- **Reject / Guard Against**: Tier-gating citation verification (`R-014`), omitting retraction checks (`PMC13134821`), or letting exports truncate (`osf.io/cyu3m_v1`). `slr-engine`'s universal normalized substring check (`evidence.py`) + deterministic SHA-256 export bundle (`exporting.py`, `snapshot.py`) already prevent these failure classes.

## Not tested
Live extraction accuracy deltas between `Lite`, `Pro`, `Expert`, and `Max Thinking` (`Q-001`) and exact CSV/RIS export bug payloads (`Q-002`) were not executed under L4 rules.
