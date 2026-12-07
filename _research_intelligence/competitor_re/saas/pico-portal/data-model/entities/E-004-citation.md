# E-004 Citation
Product term: Article / CiteID · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| cite_id | integer | yes | auto | Unique `CiteID` shown in UI & exports | [doc SRC-009], [doc SRC-011] |
| project_id | integer | yes | - | FK -> E-002 | [doc SRC-008] |
| batch_id | integer | yes | - | FK -> E-003 | [doc SRC-008] |
| title | text | yes | - | Citation heading | [doc SRC-009] |
| abstract | text | no | null | Highlighted by PICOS keywords | [doc SRC-009] |
| doi | string | no | null | Used for LibKey & linkout | [doc SRC-009] |
| arctic_score | float | no | null | `Likely Includes First` ranking [inf] Q-003 | [doc SRC-006], [inf] Q-003 |
| dup_cluster_id | integer | no | null | Primary vs pending duplicate cluster | [doc SRC-008] |
| triage_label | string | no | null | `Full-Text Triage` batch class | [doc SRC-009] |
| pdf_blob_url | text | no | null | Uploaded or OA/LibKey PDF | [doc SRC-009] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| receives_votes | E-005 | 1:N | cascade | Screening votes & consensus | [doc SRC-009] |
| tagged_with | E-006 | N:M | cascade | Classification tags | [doc SRC-009] |
| has_assessments | E-008 | 1:N | cascade | RoB & Extraction answers | [doc SRC-010] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
