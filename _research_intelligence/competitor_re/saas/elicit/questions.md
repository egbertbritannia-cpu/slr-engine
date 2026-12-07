# Open Questions (`[inf]` Ledger) — Elicit

### Q-001: Exact deduplication threshold without DOI or Elicit ID
Fuzzy string threshold and semantic embedding cosine cutoff used by `POST /library/sources` `onDuplicate` and `Smart De-duplication` when DOI and Elicit ID are absent (docs mention title similarity & semantic matching without exposing numeric thresholds) `[doc SRC-003]` `[doc SRC-007]`.

### Q-002: Live authenticated React SPA layout inside Screening & Extraction tables
Exact visual layout and inline quote-highlight drawer behavior inside the authenticated Systematic Review `screening_abstract` and `screening_fulltext` React tables (observed only via Help Center descriptions and `ReviewData` CSV/XLSX export shape) `[doc SRC-003]` `[doc SRC-004]` `[doc SRC-005]`.

### Q-003: Exact per-action credit consumption weights
Exact credit-cost weights per workflow action (Standard vs Premium PDF parsing, SR screening per paper, extraction per column, Research Agent tool calls) — Elicit intentionally hides fixed per-action unit prices behind a single unified usage pool `[doc SRC-012]` `[doc SRC-032]`.

### Q-004: Internal multi-provider LLM routing
Exact internal LLM routing across GPT/Claude/Gemini families for extraction vs synthesis vs agent planning (docs state multiple LLM APIs with rolling updates; HN discusses long-context Gemini models) `[doc SRC-023]` `[doc SRC-033]`.

### Q-005: Extraction column cap upgrade UI
Exact column cap enforcement UI when moving from Pro (`20` columns) to Scale (`30` columns) or Enterprise (`40` columns) inside an existing Systematic Review `[doc SRC-002]` `[doc SRC-004]`.

### Q-006: Enterprise dual-review inter-rater kappa calculation
Whether `Enterprise` dual-review mode computes inter-rater Cohen's kappa automatically inside the UI or only exports dual reviewer decisions to CSV/XLSX `[doc SRC-002]` `[doc SRC-016]`.

### Q-007: Live Projects session attachment controls
Exact UI controls inside the authenticated `Projects` view for attaching/detaching existing sessions and editing project summary prompts (`GET /projects/{id}/summary` schema is public; interactive UI layout is inferred) `[doc SRC-003]` `[doc SRC-019]`.

### Q-008: Interactive near-duplicate merge modal
Exact visual conflict-resolution modal when `POST /library/sources` flags a near-duplicate during RIS/BibTeX upload vs bulk PDF drag-and-drop `[doc SRC-007]` `[doc SRC-022]`.

### Q-009: Browser Extension publisher DOM selectors
Exact browser extension DOM selector fallback strategy across Elsevier/Wiley/Springer/IEEE publisher paywalls when fetching PDFs via EZProxy `[doc SRC-024]`.

### Q-010: Trash deletion propagation lag to cached session chunks
Exact retention/deletion propagation delay between `DELETE /library/sources/{id}` (30-day trash) and cached full-text chunks inside active Research Agent sessions or `Project` summaries `[doc SRC-003]` `[doc SRC-009]` `[doc SRC-022]`.
