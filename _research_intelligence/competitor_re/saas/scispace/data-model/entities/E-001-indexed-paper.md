# E-001: IndexedPaper

- **Purpose**: Scholarly record inside SciSpace's `280M+` citation index returned by Discovery (`S-001`), Literature Matrix (`S-002`), and Search API (`S-011`) `[doc SRC-004]` `[doc SRC-008]`.
- **Key Fields**:
  - `paper_id` (`string`), `title` (`string`), `abstract` (`string | null`), `doi` (`string | null`) `[doc SRC-008]`.
  - `full_text_pdf_url` (`string | null`), `open_access` (`boolean`), `retracted` (`boolean | null` — unobserved/unflagged per `PMC13134821`) `[doc SRC-008]` `[doc SRC-012]`.
- **Relationships**: Populates `LiteratureMatrixRow` (`E-002`) and `CitationLink` (`E-006`) `[doc SRC-004]`.
