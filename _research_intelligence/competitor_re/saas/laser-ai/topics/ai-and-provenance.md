# Topic: AI Architecture, Grounding & Provenance
Features: F-004, F-006, F-008, F-012, F-013, F-016, F-017, F-018 · Status: L4-doc-reconstructed

## Summary
Laser AI positions itself as a modular, Human-in-the-Loop (HITL) evidence synthesis engine rather than a monolithic chatbot [doc SRC-003], [doc SRC-012]. Every AI output—from screening decisions to extracted table cells—is persisted as a *suggestion* linked to highlighted source evidence and audited via acceptance-rate telemetry [doc SRC-005], [doc SRC-013], [doc SRC-014].

## Behavior
1. **SuperDeduper Confidence-Banded Deduplication**: Combines normalized metadata comparison (`Title`, `DOI`, `Authors`, `Journal`, `Pages`, `Volume`, `Abstract`) into four confidence tiers (`>=0.9`, `>=0.7`, `>=0.4`, `>=0.01`). Clusters take their *lowest* pairwise confidence score (`R-003`). Validation across 40,000+ records showed 99.4% accuracy, 98.2% sensitivity, >99.9% specificity, and 0 false positives in the top three tiers (all 12 FPs fell in `Low and Mixed`) [doc SRC-001], [doc SRC-002].
2. **Modular Screening Ecosystem**: Four separate models—*Screening Decision Logic Generator* (converts narrative protocol criteria into structured Yes/No/Unclear trees without prompt engineering), *Decision Logic Executor* (returns per-question answers, rationales, and highlights), *Record Prioritization* (active learning queue), and *Abstract Formatting* [doc SRC-003]. Full-Text screening disables Prioritization and Abstract Formatting and evaluates criteria sequentially for early exclusion [doc SRC-004].
3. **Cooperative Relational Extraction & Flashing PDF Provenance**: Instead of one-column prompts, specialized models cooperate on multi-part concepts (`Outcome name`, `Measure`, `Variance type`, `Value`, `Variance`) [doc SRC-005], [doc SRC-015]. Clicking any suggestion scrolls to and flashes the underlined passage in the PDF viewer (`C-005`) [doc SRC-014].
4. **AI Table Extraction (`SRC-006`, `SRC-032`)**: Detects table geometry (rows/columns/cells), requires human mapping to DEF fields, extracts values, and enforces **mandatory human validation** for batch table extractions [doc SRC-006], [doc SRC-012].
5. **Pilot Calibration Telemetry**: Tracks field-level *AI suggestion acceptance rate* (`S-012`) so managers can refine low-acceptance DEF field definitions or vocabularies before scaling [doc SRC-013].
6. **Zero-Training Privacy**: Evidence Prime contractually prohibits training or fine-tuning foundation models on customer PDFs; deleting a project deletes its documents and derived text [doc SRC-009].

## Scope and configuration
| Setting | Scope | Default | Evidence |
|---|---|---|---|
| AI Screening Hints & Decision Logic | Stage setup (`S-007`, `S-010`) | Manager-enabled | [doc SRC-003], [doc SRC-019] |
| AI Extraction Models | Per DEF field (`S-011`) | Unassigned | [doc SRC-005] |
| Batch Table Validation | Extraction (`S-012`) | Mandatory human review | [doc SRC-012] |
| Customer PDF Model Training | Organization/Project | Prohibited | [doc SRC-009] |

## Rules
- R-003, R-007, R-011, R-017, R-020, R-021, R-022

## Not tested
- Underlying LLM/encoder model architectures (`Q-002`), live precision/recall on non-clinical corpora, and latency per 100 PDFs (L4 observe-only).
