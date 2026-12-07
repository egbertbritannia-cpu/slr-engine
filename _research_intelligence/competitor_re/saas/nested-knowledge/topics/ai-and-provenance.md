# Topic: AI Architecture, Model Cards & RAISE/PALISADE Provenance
Features: F-002, F-007, F-008, F-009, F-012, F-013, F-015, F-024 · Status: L4-doc-reconstructed

## Summary
Nested Knowledge embeds 8 distinct AI/ML subsystems across the SLR pipeline and is notable for publishing formal **Model Cards** (`Robot Screener`, `Smart Critical Appraisal`), explicit **RAISE** (Responsible AI in Evidence Synthesis) compliance mappings, and **PALISADE** disclosures [doc SRC-001], [doc SRC-002], [doc SRC-011], [doc SRC-020], [doc SRC-021].

## Behavior
1. **Smart Search**: Agentic LLM generator-critic loop turning refined research questions into 3 differently sized PubMed queries [doc SRC-011].
2. **RoboPICO & Bibliomine (Open-Source Lineage)**: `RoboPICO` forks GPL `RobotReviewer` NER to highlight PICOs in abstracts/Search Exploration; `Bibliomine` runs open-source `Cermine` to extract citations from PDFs and resolves metadata via PubMed then CrossRef [doc SRC-011].
3. **Screening Model & Robot Screener (`SRC-002`, `SRC-011`)**: Per-nest classifier trained dynamically once `>=50` adjudicated decisions and `>=10` inclusions exist. Inputs: bibliographic metadata, publication age, page count, keywords, abstract n-grams, OpenAI `ada-002` embeddings, and Scite supporting/contrasting citation counts. Published metrics: `AUC 0.88`, `Accuracy 0.92-0.93`, `Recall 0.76-0.81`, `Precision 0.40-0.44`, `F1 0.51-0.56` [doc SRC-002].
4. **Smart Screener (`SRC-003`)**: Zero-shot LLM answering configured Yes/No criteria (capped at `5,000` abstracts / `1,000` full texts) with `Annotations Required` on by default; supports `Thresholding` bulk auto-apply in Single mode or `all-Yes` Dual 2nd-reviewer replacement [doc SRC-003].
5. **Core & Adaptive Smart Tags (`SRC-004`, `SRC-024`)**: `Core` extracts PICOs/Type/Location/Size from abstracts; `Adaptive` (Enterprise OpenAI) extracts custom questions across abstracts/full texts/supplements (`250k`/`50k` question caps) with optional `High Fidelity Mode` (1-5+ min/study) reading tables, figures, and diagrams. Offers `Recommend` (human-in-the-loop review) vs `Apply` (zero-review auto-write) [doc SRC-004].
6. **Smart MA Extraction (`SRC-005`)**: Tables-only quantitative extraction capped at `<30` included studies with source table links [doc SRC-005].
7. **Smart Critical Appraisal (`SRC-020`)**: OpenAI LLM full-text appraisal never overwriting human decisions; internal expert IRR is modest (`RoB 2 = 0.60`, `JBI = 0.52`, `SIGN = 0.30`), matching independent replication findings (`kappa = 0.18` in `SRC-028`) [doc SRC-020], [doc SRC-028].

## Scope and configuration
| Setting | Scope | Default | Evidence |
|---|---|---|---|
| RoboPICO | User global toggle | On | [doc SRC-011] |
| Smart Tags (`CST` / `AST`) | Nest Settings | On (Enterprise for AST) | [doc SRC-004] |
| Annotations Required | `Smart Screener` & `AST` modal | On | [doc SRC-003], [doc SRC-004] |
| Training on Customer Data | All models (except per-nest Robot Screener) | Disabled | [doc SRC-011], [doc SRC-020] |

## Rules
- R-009, R-010, R-011, R-012, R-016, R-017, R-018, R-020

## Not tested
- Exact OpenAI model snapshots (`Q-003`) and live annotation span offset accuracy (L4 observe-only).
