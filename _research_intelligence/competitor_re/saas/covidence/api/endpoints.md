# Endpoints

Covidence does not publish a public developer REST API for external programmatic automation. All interactions occur via its web application (`app.covidence.org`), which integrates with reference-manager exports (`RIS`, `CSV`, `PubMed XML`, `EndNote XML`), `RevMan Web`, and internal EPPI-Centre ML/LLM pipelines (`[doc SRC-005]`, `[doc SRC-008]`, `[doc SRC-015]`).

| Method | Template | Triggered by | Request shape | Response shape | Evidence |
|---|---|---|---|---|---|
| POST | `/reviews/:id/imports` (inferred web action) | Import file upload | Multipart RIS/XML/CSV | Batch summary + dedup counts | [inf] Q-003 |
| POST | `/reviews/:id/votes` (inferred web action) | T&A / Full-text vote | `{reference_id, vote, exclusion_reason_id}` | Updated stage state | [inf] Q-003 |
