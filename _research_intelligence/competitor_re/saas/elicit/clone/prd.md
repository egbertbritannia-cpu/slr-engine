# Clone PRD — Selective Adoption of Elicit Patterns into `slr-engine`

## Objective
Adopt Elicit's highest-value **provenance, retrieval, and workflow resilience** mechanics (`F-003`, `F-004`, `F-008`, `F-011`, `F-014`, `F-016`, `F-024`) inside `slr-engine`'s local-first, human-gated architecture—while rejecting Elicit's low-sensitivity semantic-only search (`33%–39%`), opaque credit billing, and non-deterministic unpinned runs `[doc SRC-023]` `[doc SRC-028]` `[doc SRC-029]`.

## High-Value Target Capabilities
1. **Retraction Status Filter (`F-004` / `R-003`)**: Add explicit `retracted` metadata flag & search/screening filter (`exclude_retracted | include_retracted | only_retracted`) in `source_adapters.py` / `SCR-03` using OpenAlex/CrossRef retraction metadata.
2. **Stage-2 Quote-Backed Full-Text Screening (`F-008` / `R-010`)**: Extend `SCR-05` + `automation.py` so every AI exclusion proposal in Stage 2 (`screening_fulltext`) must pass normalized verbatim substring verification (`evidence.py`) and attach the exact disqualifying quote.
3. **Reusable Extraction/Review Skill Templates (`F-014` / `R-017`)**: Package custom `SKILL.md` / JSON extraction prompt schemas cleanly alongside SWT302 10-column templates (`extraction.py`).
4. **Local Institutional PDF / EZProxy Helper (`F-016` / `R-011`)**: Support optional user-supplied EZProxy prefix or local browser-downloaded watch folder in `documents.py` (`SCR-05`) to close paywalled PDF gaps without cloud upload.
5. **Quota / Resource-Pause Resume (`F-024` / `R-026`)**: Mirror `pausedForInsufficientQuota` semantics as `paused_resource_unavailable` in `core/jobs.py` when local Ollama stops mid-batch, resuming cleanly from the last checkpointed paper.
