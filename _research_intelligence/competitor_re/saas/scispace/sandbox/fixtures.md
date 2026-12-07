# Reference Fixtures — SciSpace

No live authenticated runs were executed under L4 rules. Empirical baselines and schema fixtures come from independent evaluations and pricing/review records:

1. **3-SLR Comparative Replication (`osf.io/cyu3m_v1`)** `[doc SRC-011]`:
   - Evaluated Elicit, SciSpace, and Nested Knowledge across 3 systematic reviews.
   - Outcome for SciSpace: *"We terminated our evaluation for SciSpace on the grounds of futility following critical data export issues."* `[doc SRC-011]`
2. **Retracted Literature Pragmatic Trial (`PMC13134821`)** `[doc SRC-012]`:
   - Tested 9 GenAI tools against `15` Retraction Watch articles (`5` standardized questions each, repeated twice).
   - Outcome: Research-focused tools (`SciSpace`, `ScienceOS`, `Consensus`) failed to produce a single `5/5` fully correct response set; retracted studies appeared in topic overviews without warning (`>40%` error rate) `[doc SRC-012]`.
3. **Environmental Meta-Analysis Extraction Study (`adba.ai.2026023`)** `[doc SRC-013]`:
   - Benchmarked SciSpace vs DeepSeek-V3.2 across `20` environmental studies for design and quantitative/qualitative extraction.
4. **Pricing & Developer API Fixture (`SRC-002`, `SRC-008`)** `[doc SRC-002]` `[doc SRC-008]`:
   - Tiers: Free, Premium (`$12/$20`), Advanced (`$70/$90`), Max (`$160/$200`), Enterprise; Developer API (`$5` starter credit, Search `~$0.015/call`, Task `$0.001–$1.00+/run`).
