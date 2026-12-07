# FL-002: PDF Copilot Library Upload & Math/Table Snipping

- **Goal**: Upload personal PDFs or open OA papers in Copilot (`S-003`), snip equations/tables, and resolve paywalled full texts via university library links `[doc SRC-005]` `[doc SRC-016]` `[doc SRC-017]`.
- **Screens**: `S-009` -> `S-003`
- **Steps**:
  1. User uploads PDFs into `S-009` or opens a search hit (`R-009`) `[doc SRC-008]` `[doc SRC-017]`.
  2. If a non-OA paper lacks full text even on paid `$20/mo` plans, `C-008` prompts institutional library login (`R-009`, `6af032e6...`) `[doc SRC-016]`.
  3. User highlights paragraphs or draws a bounding box over an equation/table in `C-003` (`R-007`, `R-008`) `[doc SRC-005]` `[doc SRC-017]`.
  4. Copilot returns structured step-by-step explanation and answers follow-up queries `[doc SRC-005]` `[doc SRC-017]`.

## Not tested
Live PDF size/page limits on Copilot uploads (`Q-006`) and institutional Shibboleth handoff were not exercised.
