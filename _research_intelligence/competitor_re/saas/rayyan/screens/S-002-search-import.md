# S-002 Search Upload & Import Modal

Upload entry point allowing reviewers to attach bibliographic files exported from PubMed, Embase, Scopus, Web of Science, or reference managers (`[doc SRC-005]`, `[doc SRC-009]`).

## Visible Controls
- File dropzone supporting RIS, BibTeX, EndNote, and Rayyan CSV `[doc SRC-005]`
- Direct S3 upload progress bar driven by presigned AWS policy (`GET /searches/new` -> S3 POST -> `POST /searches`) `[doc SRC-005]`
- Uploaded Search Batches list with delete batch control (`DELETE /reviews/{id}/searches/{search_id}`) `[doc SRC-005]`

## Uses Components
- `C-001`

## Not tested
- Exact maximum upload file size and parser error messages for malformed RIS tags (`Q-002`).
