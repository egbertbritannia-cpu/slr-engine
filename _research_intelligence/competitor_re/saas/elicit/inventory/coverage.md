# Coverage

Values: `todo`, `partial`, `done`, `blocked`, `n/a`. L4 observe-only study grounded in OpenAPI v2.0.0 (`SRC-003`), Help Center (`SRC-004`..`SRC-024`), and empirical studies (`SRC-027`..`SRC-031`).

| Feature | Anatomy | States | Interactions | Rules | Data | Network | Keyboard and a11y | Persistence | Design | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F-001 | partial | partial | partial | done | done | done | n/a | done | n/a | OpenAPI `/search/papers` (`R-001`, `R-005`, `R-006`) |
| F-002 | partial | partial | partial | done | done | done | n/a | done | n/a | OpenAPI `/search/trials` (`E-002`) |
| F-003 | partial | partial | partial | done | done | n/a | n/a | done | n/a | Multi-tab Gather (`R-002`, `S-003`) |
| F-004 | partial | partial | partial | done | done | done | n/a | done | n/a | `PaperFilters.retracted` (`R-003`) |
| F-005 | partial | partial | partial | done | done | done | n/a | done | n/a | Smart deduplication (`R-004`, `Q-001`) |
| F-006 | partial | partial | partial | done | done | done | n/a | done | n/a | 6-stage SR state machine (`E-003`) |
| F-007 | partial | partial | partial | done | done | n/a | n/a | done | n/a | Abstract screening (`R-007`, `R-009`, `Q-002`) |
| F-008 | partial | partial | partial | done | done | n/a | n/a | done | n/a | Full-text screening quotes (`R-008`, `R-010`) |
| F-009 | partial | partial | partial | done | done | n/a | n/a | done | n/a | Tiered column extraction (`R-013`, `Q-005`) |
| F-010 | partial | n/a | n/a | done | n/a | n/a | n/a | done | n/a | Scale+ figure/table extraction (`R-013`) |
| F-011 | partial | partial | partial | done | done | n/a | n/a | done | n/a | Sentence-level quote links (`R-014`, `C-004`) |
| F-012 | partial | partial | partial | done | done | done | n/a | done | n/a | Research Report (`E-004`, `R-015`) |
| F-013 | partial | partial | partial | done | done | done | n/a | done | n/a | Research Agent (`E-005`, `R-016`, `R-018`) |
| F-014 | partial | partial | partial | done | done | done | n/a | done | n/a | Reusable `SKILL.md` Skills (`E-010`, `R-017`) |
| F-015 | partial | partial | partial | done | done | done | n/a | done | n/a | Scheduled Routines (`E-011`, `R-023`, `R-024`) |
| F-016 | partial | partial | partial | done | n/a | n/a | n/a | done | n/a | Browser Extension + EZProxy (`R-011`, `Q-009`) |
| F-017 | partial | partial | partial | done | done | done | n/a | done | n/a | Library, Zotero, 30-day trash (`E-006`, `E-007`, `R-019`) |
| F-018 | partial | partial | partial | done | n/a | n/a | n/a | done | n/a | Premium PDF parsing toggle (`R-020`) |
| F-019 | partial | partial | partial | done | done | done | n/a | done | n/a | Shared Projects & context files (`E-008`, `R-021`, `R-022`) |
| F-020 | partial | n/a | n/a | done | n/a | n/a | n/a | n/a | n/a | Scale collab / Enterprise dual review (`R-012`, `Q-006`) |
| F-021 | partial | partial | partial | done | done | done | n/a | done | n/a | Multi-format exports (`R-015`, `S-007`) |
| F-022 | partial | partial | partial | done | done | done | n/a | done | n/a | Public & private session shares (`E-012`, `R-021`) |
| F-023 | done | done | n/a | done | done | done | n/a | done | n/a | OpenAPI v2.0.0 (`48` paths) + MCP (`R-025`) |
| F-024 | partial | partial | partial | done | done | done | n/a | done | n/a | Unified usage pool & `pausedForInsufficientQuota` (`R-026`) |
