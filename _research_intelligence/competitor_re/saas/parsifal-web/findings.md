# Findings

## Problems

| ID | Finding | Severity | Where | Evidence |
|---|---|---|---|---|
| B-001 | Recurring `HTTP 500 Internal Server Error` on `parsif.al/login/` (2024–Nov 2026) locks users out of hosted reviews. | critical | Auth (`S-002`) | [doc SRC-009] |
| B-002 | Deleting a Quality Assessment question silently wipes Data Extraction data (`#133`). | critical | Planning (`S-005`, `S-006`) | [doc SRC-009] |
| B-003 | Duplicate `DataExtraction` records crash Excel export (`get() returned more than one DataExtraction`, `#162`) and prevent updates. | high | Extraction & Export (`S-010`, `S-011`) | [doc SRC-009] |
| B-004 | No multi-reviewer independent blind screening or conflict adjudication (`#95`); reviewers overwrite shared status. | high | Study Selection (`S-008`) | [doc SRC-010] |
| B-005 | No full-text PDF viewer, PDF storage, or text-retrieval stage (`#159`); relies solely on external article URL link. | high | Conducting (`S-008`, `S-009`) | [doc SRC-007], [doc SRC-009] |
| B-006 | Built-in Elsevier Scopus / ScienceDirect search integration is broken or unclear (`#54`, `#109`, `#149`). | high | Search (`S-007`) | [doc SRC-009], [doc SRC-010] |
| B-007 | Clicking `"Suggested search string"` overwrites/clears the user's saved search string (`#132`). | medium | Protocol (`S-004`) | [doc SRC-009] |
| B-008 | Missing BibTeX export (`#98`), missing filtered article export (`#97`), raw Excel serial dates (`#128`), and blank `Bibtex Key` column (`#127`). | medium | Reporting (`S-011`) | [doc SRC-009], [doc SRC-010] |
| B-009 | Data Extraction `Done` toggle lacks proper gating: impossible if QA skipped (`#129`), yet allowed on completely empty forms (`#130`). | medium | Extraction (`S-010`) | [doc SRC-009] |
| B-010 | Editing `Select One` / `Select Many` fields strips line breaks (`#96`, `#107`, `#123`) and Keywords list ignores PICOC order / allows duplicates (`#124`, `#125`). | medium | Planning (`S-004`, `S-006`) | [doc SRC-009], [doc SRC-010] |
| B-011 | Hosted app appears unmaintained (`© 2021 Simple Complex`, `v2.2.1`, last blog post Sep 2021, `#120`); lacks username change (`#126`), account deletion (`#131`), and i18n (`#88`). | medium | Hosted Ops (`S-001`, `S-012`) | [doc SRC-001], [doc SRC-007], [doc SRC-009] |

## Strengths
- Clean, textbook **3-phase Kitchenham & Charters workflow** (`Planning` -> `Conducting` -> `Reporting`) widely adopted by software engineering researchers (`[doc SRC-002]`, `[doc SRC-004]`).
- Built-in **PICOC decomposition** linked directly to Keywords/Synonyms and Boolean search string builder (`[doc SRC-004]`, `[doc SRC-008]`).
- **Typed Data Extraction Form validation** (`Boolean`, `String`, `Float`, `Integer`, `Date`, `Select One`, `Select Many`) enforces structured data hygiene (`[doc SRC-006]`).
- **Weighted Quality Assessment Checklist with Cutoff Score** automatically disconsiders primary studies scoring below threshold (`[doc SRC-005]`).
- Supports **raw BibTeX paste** alongside file upload, **copyable invitation codes** (`Manage Access`), and **Ownership Transfer** (`[doc SRC-007]`).
