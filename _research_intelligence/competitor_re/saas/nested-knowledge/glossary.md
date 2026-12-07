# Glossary: Nested Knowledge

| Term | Definition | Source |
|---|---|---|
| Nest | A unified project workspace containing both the internal curation pipeline (`AutoLit`) and the interactive reporting layer (`Synthesis`). | [doc SRC-008], [doc SRC-015] |
| AutoLit | Nested Knowledge's curation and workflow engine covering protocol, automatic/imported search, deduplication, screening, tagging, MA extraction, critical appraisal, and Study Inspector. | [doc SRC-015], [doc SRC-027] |
| Synthesis | Live interactive output suite auto-updating from AutoLit: Qualitative Sunburst/Dendrogram, Quantitative Summary/Distribution/NMA, Critical Appraisal Stoplight, PRISMA, Dashboard, and Manuscript. | [doc SRC-008], [doc SRC-016], [doc SRC-017] |
| Tag Hierarchy | Ontological parent-child tree of qualitative concepts (`Standard` tags) and quantitative `Intervention` / `Data Element` (yellow) tags replacing flat extraction spreadsheets. | [doc SRC-004], [doc SRC-027] |
| Bibliomine | Reference-mining tool using open-source `Cermine` to extract citations from uploaded PDFs and enrich them via PubMed/CrossRef into Nest records. | [doc SRC-001], [doc SRC-011] |
| RoboPICO | Fork of GPL `RobotReviewer` NER highlighting Population, Intervention/Comparator, and Outcome terms in abstracts and Search Exploration. | [doc SRC-001], [doc SRC-011] |
| Robot Screener | Per-nest ML classifier trained on >=50 adjudicated decisions (>=10 inclusions) using metadata, n-grams, OpenAI `ada-002` embeddings, and Scite citations to fill one Dual Screening reviewer seat. | [doc SRC-001], [doc SRC-002], [doc SRC-011] |
| Smart Screener | Zero-shot LLM evaluator answering configured Yes/No screening criteria on abstracts (`<=5,000`) or full texts (`<=1,000`), supporting bulk Thresholding or Dual Screening replacement. | [doc SRC-003] |
| Adaptive Smart Tags (AST) | Enterprise OpenAI LLM extraction across abstracts/full texts/supplements with optional `High Fidelity Mode` for tables, figures, and diagrams (`Recommend` vs auto-`Apply`). | [doc SRC-004] |
| Smart MA Extraction (SMAE) | Automated quantitative data extractor operating strictly on full-text tables for `<30` included studies, feeding pooled estimates and NMA. | [doc SRC-005] |
| Nest Version | Manual point-in-time snapshot of AutoLit + Synthesis allowing `Synthesis` to stay pinned to an older version while `AutoLit` ingests living-review updates. | [doc SRC-008] |
| Usage Rights | Organization-level matrix governing AI/ML processing permissions per abstract search engine and per journal ISSN (populated manually or via CCC RightFind). | [doc SRC-023] |
