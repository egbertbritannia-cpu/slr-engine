# Reconnaissance Summary — SciSpace

SciSpace (`https://scispace.com/`, formerly `typeset.io`, operated by PubGenius Inc., Milpitas, CA) is a broad academic AI workbench built atop a **280M+ paper index** that expands well beyond systematic reviews into PDF Copilot Q&A, AI Writer, MS Word Track Changes, AI Detector/Humanizer, Slides/Poster/Figure generation, and Early Access Search/Task/Knowledge Management APIs `[doc SRC-001]` `[doc SRC-002]` `[doc SRC-004]` `[doc SRC-008]`.

## Core Architecture Observed
1. **Multi-Tool Horizontal Suite (`S-001`..`S-009`)**:
   - **Literature Review Matrix (`S-002`)**: Natural-language search over `280M+` indexed papers feeding a multi-column comparison matrix (`SRC-004`) `[doc SRC-004]`.
   - **PDF Copilot (`S-003`)**: Interactive side-by-side PDF chat featuring bounding-box **math equation & table snipping** plus personal PDF Library uploads (`SRC-005`, `SRC-017`) `[doc SRC-005]` `[doc SRC-017]`.
   - **Systematic Literature Review (`SLR`) Agent (`S-004`)**: Dedicated workflow targeting PICO/PICOS framing, screening, extraction, risk-of-bias, and PRISMA flow diagrams (`SRC-003`, `SRC-010`) `[doc SRC-003]` `[doc SRC-010]`.
   - **Research Agents Gallery (`S-005`)**: Deep Research, Biomedical Agent, Peer Review Support, Slides/Figures/Poster generation, and parallel agent threads (`8` on Advanced, `16` on Max) (`SRC-002`, `SRC-010`) `[doc SRC-002]` `[doc SRC-010]`.
   - **Writing & Integrity Suite (`S-006`, `S-007`)**: AI Writer with citation insertion, MS Word Track Changes (`Advanced+`), Paraphraser, AI Detector, and Humanizer (`SRC-006`, `SRC-007`) `[doc SRC-006]` `[doc SRC-007]`.
2. **Developer API (`S-011`)**:
   - Early Access endpoints (`$5` free credits): Search API (`~$0.015/call`, up to `100` papers), Task API (`$0.001–$1.00+/run`, streaming, follow-ups, async polling), and Knowledge Management API for hosted PDF folders (`SRC-008`) `[doc SRC-008]`.
3. **Critical Empirical & Operational Risks**:
   - **SLR Export Futility (`SRC-011`)**: Independent 3-SLR replication (`osf.io/cyu3m_v1`) terminated its SciSpace evaluation *"on the grounds of futility following critical data export issues"* `[doc SRC-011]`.
   - **Retracted Literature Blindness (`SRC-012`)**: Pragmatic trial `PMC13134821` reported SciSpace failed to produce a single `5/5` correct response set across 15 retracted studies (`>40%` error rate omitting warnings) `[doc SRC-012]`.
   - **Credit Burn & Refund Trap (`SRC-009`, `SRC-016`)**: Multiple 1*–3* Trustpilot users report single agent tasks exhausting entire `1,200`–`3,000+` credit balances, re-downloading prior searches costing hundreds of tokens, missing full-text PDF access without institutional logins, and rigid `24-hour / <300-credit` refund rejections `[doc SRC-009]` `[doc SRC-016]`.
