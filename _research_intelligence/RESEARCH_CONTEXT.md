# Research Context & Literature Positioning

## 1. Pedagogical & Empirical Software Engineering Context (`[VERIFIED]`)

The primary domain specification in `references/coursework/week7_full_content.md` (`2,480` lines) defines FPT University's **SWT302 Software Testing Research-Based Learning (RBL)** curriculum:
- **RBL-1**: Systematic Literature Review (PICO, Boolean search across $\ge 3$ DBs, V1/V2 screening, 1-hop snowballing, 10-column evidence extraction, 4-question confidence rubric, blind 20% cross-check).
- **RBL-2**: RQ Validation & Gap Discovery (Quality gates `P1 >= 12` papers, `P2 >= 90%` Tool/LLM, `P3 >= 50%` numeric results, `P4 >= 50%` limitations, `P5 = 100%` specific metrics; `GAP-T/M/D/C` supported by $\ge 3$ distinct author groups and `0` solving papers; counter-evidence search).
- **RBL-3**: 8-section experimental research proposal with statistical power analysis and Wilcoxon/McNemar test plans (*not implemented in `slr-engine`, which terminates at RBL-2 export*).

## 2. Comparative Positioning Against Cloned Reference Systems (`[SUPPORTED]`)

The workspace holds untracked reference clones in `paper-qa/` and `specialists/` (`slr-prisma`, `storm`, `Research-Agent-Harness`, `autoresearch`, `llm-wiki-compiler`, `Vernier`, etc.), analyzed in `docs/architecture/SLR_Multi_Agent_Architecture.md`:
- **Autonomous Synthesis Systems (`PaperQA2`, `STORM`)**: Optimize free-form question answering over papers or web sources, but do not enforce PRISMA accounting, immutable pre-search protocol locks, blind inter-rater $\kappa$ packets, or holdout evaluation isolation.
- **CLI/Scripted SLR Helpers (`slr-prisma`)**: Lack crash-recoverable local desktop state, page-level PNG quote highlighting, and cascading claim retraction when underlying evidence or graph edges are revoked.
- **`slr-engine` Contribution**: Bridges classical PRISMA/SWT302 methodological rigor with small local Ollama models (`4B`–`8B`) via SQLite foreign-key/hash guardrails and pre-locked `ai_evaluation_sets`.

## 3. Embedded Domain Pilot Context (`[VERIFIED]`)

`EXP-05` & `EXP-06` (`artifacts/test-runs/20261205/real-rq-data/slr.sqlite3`) execute a bounded pilot SLR on **Visual Question Answering (VQA) in Cultural Heritage (2020–2023)**, synthesizing `3` open-access studies (*Bongini et al. 2020*, *Bongini et al. 2022* on Artpedia; *Becattini et al. 2023* on VISCOUNTH).
