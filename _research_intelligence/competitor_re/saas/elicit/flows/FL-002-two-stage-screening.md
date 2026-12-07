# FL-002: Two-Stage Abstract & Full-Text Screening with Extension Fetch

- **Goal**: Screen candidate papers first by title/abstract and optionally by full text using quote-backed eligibility decisions and local institutional PDF retrieval `[doc SRC-004]` `[doc SRC-005]` `[doc SRC-024]`.
- **Screens**: `S-004` -> `S-013` / `C-007` -> `S-005`
- **Steps**:
  1. On `S-004`, researcher accepts or edits PICO-derived screening criteria in `C-005` (`R-007`, `R-008`) `[doc SRC-004]`.
  2. Elicit evaluates criteria across abstracts in `C-003`; papers failing criteria display reasoning and allow human review (`R-009`) `[doc SRC-004]` `[inf] Q-002`.
  3. Researcher clicks `"Define full-text screening"` (`S-005`) to supply stricter or distinct full-text eligibility rules (`R-010`) `[doc SRC-005]`.
  4. For included papers lacking OA PDFs, `C-007` triggers the local Chrome/Edge Browser Extension (`S-013`) using the user's browser logins and EZProxy (`R-011`) `[doc SRC-024]`.
  5. In `"Evaluate full-text screening"`, failing any criterion excludes the paper and attaches a verbatim full-text quote in `C-004` (`R-012`) `[doc SRC-005]`.

## Not tested
Live human bulk-override interactions and Enterprise dual-reviewer blinding (`Q-006`) were not observed directly.
