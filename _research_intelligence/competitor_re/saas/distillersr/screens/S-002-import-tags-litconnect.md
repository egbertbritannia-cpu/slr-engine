# S-002 Reference Import, Tags & LitConnect Setup

Ingestion and metadata management surface for uploading bibliographic batches, managing custom `TagResponse` columns and `labels`, and scheduling continuous LitConnect database alerts (`[doc SRC-001]`, `[doc SRC-005]`).

## Visible Controls
- Bibliographic format selector (`GET /projects/{id}/bibliographic-formats`) & JSON import (`POST /datarama/import`) `[doc SRC-001]`, `[doc SRC-005]`
- Project Reference Fields inspector (`GET /projects/{id}/reference-fields`) `[doc SRC-005]`
- Custom Tag & Label managers (`GET/POST/PUT/DELETE /labels`, `/references/{refid}/tags`, `/labels`) `[doc SRC-005]`
- LitConnect alert connector (EBSCO, OVID, PubMed; Research Project+) `[doc SRC-001]`

## Uses Components
- `C-001`

## Not tested
- Duplicate reference threshold slider UX and why initial Reference Allocation Filters hide uploaded items from review queues (`[doc SRC-010]`, `Q-002`).
