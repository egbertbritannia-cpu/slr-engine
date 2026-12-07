# Topic: AI and Provenance Mechanics
Features: F-005, F-006, F-007, F-012 · Status: documented-L4

## Summary
Covidence deploys four distinct, strictly human-gated AI/ML mechanisms (`[doc SRC-008]`, `[doc SRC-009]`, `[doc SRC-010]`, `[doc SRC-011]`):
1. **Active Learning ("Most relevant" sort)**: EPPI-Centre model (Miwa 2014) reorders unscreened studies once >=25 votes (>=2 include, >=2 exclude) exist for corpora of 100..150,000 studies. Changes queue order only, never votes (`[doc SRC-008]`).
2. **Cochrane RCT Classifier**: Pre-trained model (>99.5% recall on health-science abstracts >=400 chars, titles >=14 chars) either tags `Possible RCT` / `Not RCT` or moves non-RCTs to a visible, reversible quarantine tab (`Auto-marked as ineligible`) (`[doc SRC-009]`).
3. **LLM Highlight Suggestions**: Generates inclusion (green) and exclusion (red) keywords from PICOS/PECOS/PCC criteria; requires human approval before adding each term (`[doc SRC-010]`).
4. **LLM Extraction Suggestions**: Reads uploaded full-text PDFs to suggest study characteristic values (Extraction 1 & 2) and intervention arms (Extraction 1) alongside a **supporting verbatim quote** from the PDF for reviewer verification (`[doc SRC-011]`).

## Scope and configuration

| Setting | Scope | Default | Evidence |
|---|---|---|---|
| Most relevant sort | Review (100..150k studies) | Opt-in sort dropdown | [doc SRC-008] |
| RCT auto-exclude | Health/Cochrane reviews | Disabled by default | [doc SRC-009] |
| Highlight & Extraction suggestions | Review settings | Opt-in; human acceptance required | [doc SRC-010], [doc SRC-011] |
| Review Data ML license | Global ToS | Perpetual non-commercial license on uploaded Review Data | [doc SRC-002] |

## Rules
- R-006, R-007, R-011

## Not tested
- Exact LLM model name, latency, and quote-matching tolerance inside `app.covidence.org` (L4 observe-only).
