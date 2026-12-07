# Fixtures: Rayyan

Because this study operates in L4 observe-only mode without an authenticated Rayyan workspace, test fixtures rely on public reference exports and Rayyan's documented Python SDK structures:
- Synthetic bibliographic fixture shapes: RIS, BibTeX (`.bib`), EndNote (`.enw`), and Rayyan CSV import/export schemas documented in `ReviewExports` (`csv`, `ris`, `bib`, `enw`) and `ExportFilters`. `[doc SRC-005]`
- Public MyLibrary PDF attachment metadata structure (`key`, `size`, `metadata.metadata_signature`, `titles`, `type: "pdf"`) from `ReviewImporters.import_pdf_to_review_article`. `[doc SRC-005]`
- Public answer payload fixture format (`{"text": ..., "source_excerpt": ..., "pages": [...]}`) from `ReviewCustomizations.answer_question`. `[doc SRC-005]`
