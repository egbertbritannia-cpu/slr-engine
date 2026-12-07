# API & Integration Surface — SciSpace

- **Developer API Status**: Early Access with `$5` free starter credits (`https://scispace.com/developer-api`) `[doc SRC-008]`.
- **Unobserved Detail**: Exact JSON OpenAPI schemas and bearer header format require Early Access onboarding (`[inf] Q-004`) `[doc SRC-008]`.

## Publicly Documented API Surfaces (`SRC-008`) `[doc SRC-008]`
1. **Search API (`~$0.015 / call`)**:
   - Queries SciSpace's `280M+` scientific paper index via natural language `[doc SRC-008]`.
   - Returns up to `100` ranked papers per call with abstracts, DOIs, and available full-text PDF links (`E-001`) `[doc SRC-008]`.
2. **Task API (`$0.001 – $1.00+ / run`)**:
   - Executes autonomous research tasks (e.g., cited literature review synthesis, structured evidence tables, reports) (`E-008`) `[doc SRC-008]`.
   - Supports **streaming**, **follow-up turns**, and **asynchronous polling** `[doc SRC-008]`.
3. **Knowledge Management API**:
   - Provisions hosted PDF folders (`E-005`) and document uploads (`E-004`) so downstream Task runs ground over proprietary/local PDF collections `[doc SRC-008]`.

## Ecosystem Integrations
- **MS Word Add-in (`Advanced+`)**: Applies Track Changes revisions directly in Word documents (`S-006`, `[inf] Q-005`) `[doc SRC-002]` `[doc SRC-006]`.
- **ResearchGPT (`ChatGPT GPT`)**: External GPT wrapper querying SciSpace's `280M+` index with backlinked citations `[doc SRC-017]`.
