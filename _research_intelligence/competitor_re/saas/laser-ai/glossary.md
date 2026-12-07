# Glossary: Laser AI

| Term | Definition | Source |
|---|---|---|
| SuperDeduper | Rule-based + similarity bibliographic deduplication engine that groups duplicate clusters into four confidence buckets (`Very High >= 0.9`, `High >= 0.7`, `Medium >= 0.4`, `Low and Mixed >= 0.01`) using the lowest pairwise score in the cluster. | [doc SRC-001], [doc SRC-002] |
| Screening Decision Logic Generator | AI component that converts narrative review protocol eligibility criteria into structured, ordered screening questions with explicit Yes/No/Unclear branching and exclusion reasons without requiring prompt engineering. | [doc SRC-003], [doc SRC-004] |
| Decision Logic Executor | AI component that evaluates each title/abstract or full-text PDF against the approved decision logic, returning per-question answers, rationale, highlighted text, and overall decision hints. | [doc SRC-003], [doc SRC-004] |
| Focus Mode | Three-pane screening workspace (left bibliographic/list/instructions/settings pane, center formatted abstract or PDF pane, right decision/logic/comment pane) with live active-learning reranking and keyboard shortcuts (`A`, `1-9`). | [doc SRC-019] |
| Send decision | Explicit batch commit action required to publish locally staged screening decisions to the project manager and trigger conflict detection; locks decisions against researcher edits once sent. | [doc SRC-019] |
| Data Extraction Form (DEF) | Relational extraction schema organized into `Tabs -> Sections -> Subsections -> Fields` with dynamically repeatable entity groups (e.g., arms, outcomes, timepoints). | [doc SRC-015], [doc SRC-022] |
| Cooperative Models | Modular specialized AI extraction models that jointly populate multi-part outcome/baseline records (e.g., Outcome Name + Measure + Variance Type + Value + Variance) rather than a single flat column. | [doc SRC-015] |
| Controlled Vocabulary | Organization-level hierarchical term dictionary (`Parent -> Child -> Sibling`) managed by Owner/Admin/Data Manager roles and mapped to DEF vocabulary fields to standardize extracted values. | [doc SRC-021] |
| Flexible Extraction Analysis | Interactive pivot/reporting workspace under `Results` allowing grouping (`Study ID`, `Study Arm Name`, `Country`), column freezing, type casting (`A`/`123`), filtering, view saving, and CSV export. | [doc SRC-024] |
| Statistical vs Simplified Export | Two DEF CSV export formats: `Simplified` flattens rows per tab/section without full many-to-many connections; `Statistical` preserves full relational connections across selected DEF sections. | [doc SRC-018] |
| AI Suggestion Acceptance Rate | Project and field-level metric on the Data Extraction dashboard measuring the percentage of AI-suggested values accepted by human reviewers for pilot calibration. | [doc SRC-013] |
