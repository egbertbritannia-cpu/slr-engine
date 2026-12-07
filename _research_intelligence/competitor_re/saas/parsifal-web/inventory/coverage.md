# Coverage

Values: `todo`, `partial`, `done`, `blocked`, `n/a`. L4 observe-only coverage (`SRC-001`..`SRC-011`).

| Feature | Anatomy | States | Interactions | Rules | Data | Network | Keyboard and a11y | Persistence | Design | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| F-001 Auth & Profile | done | partial | partial | done | done | n/a | blocked | partial | done | Public `/login/`, `/signup/` & `#122`/`#126`/`#163` (`SRC-001`, `SRC-009`) |
| F-002 Planning: Protocol | partial | partial | partial | done | done | n/a | blocked | partial | partial | PICOC, RQs, Sources, IC/EC (`SRC-004`, `SRC-007`) |
| F-003 Planning: Search | partial | partial | partial | done | done | n/a | blocked | partial | partial | Keywords/Synonyms & Suggested String (`SRC-008`, `SRC-009`) |
| F-004 Planning: QA | partial | partial | partial | done | done | n/a | blocked | partial | partial | Weighted answers & cutoff (`SRC-005`) |
| F-005 Planning: Extraction | partial | partial | partial | done | done | n/a | blocked | partial | partial | 7 field types (`SRC-006`) + `#123` newline bug |
| F-006 Conducting: Import | partial | partial | partial | done | done | n/a | blocked | partial | partial | BibTeX file + raw paste (`SRC-007`) |
| F-007 Conducting: API Search | partial | partial | partial | done | n/a | n/a | blocked | n/a | partial | Scopus/ScienceDirect broken (`#54`, `#149`) |
| F-008 Conducting: Selection | partial | partial | partial | done | done | n/a | blocked | partial | partial | Single-reviewer status (`#95`), no PDF stage (`#159`) |
| F-009 Conducting: QA | partial | partial | partial | done | done | n/a | blocked | partial | partial | Gates extraction (`#129`) |
| F-010 Conducting: Extraction | partial | partial | partial | done | done | n/a | blocked | partial | partial | Duplicate row bug `#162`, empty Done bug `#130` |
| F-011 Reporting & Export | partial | partial | partial | done | done | n/a | blocked | partial | partial | `.docx` & `.xlsx` exports (`SRC-007`, `#128`) |
| F-012 Collaboration | partial | partial | partial | done | done | n/a | blocked | partial | partial | `Manage Access` & `Transfer Ownership` (`SRC-007`) |
| F-013 Public SLRs | done | partial | partial | done | n/a | n/a | blocked | partial | done | Public landing pitch (`SRC-001`) |
