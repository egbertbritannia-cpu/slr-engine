# Topic: AI, Active Learning & Provenance Mechanics
Features: F-005, F-006, F-007, F-009, F-011 · Status: draft

## Summary
CADIMA is a **deterministic, human-only** evidence synthesis platform:
- **Zero Production AI / ML Screening**: Although Kohl et al. (2018) prototyped text mining via RapidMiner (`[doc SRC-006]`), the 2026 comparative AI screening study (`[doc SRC-010]`) explicitly excluded CADIMA because it did not support AI-aided title/abstract screening.
- **Provenance & Audit Trail**: Rigor is enforced deterministically via mandatory search-string-to-RIS source linkage, Cohen's $\kappa$ pilot calibration (`F-006`), explicit criterion-linked rejection reasons (`F-007`), `1:N` article-to-study separation (`F-008`), co-displayed extracted metadata during critical appraisal (`F-010`), and automated PRISMA `.docx` + `.xlsx` audit exports (`F-011`) (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact automated duplicate matching heuristics in CADIMA v3.0 (`Q-003`) and whether any internal text-mining prototype exists behind login (`Q-010`).
