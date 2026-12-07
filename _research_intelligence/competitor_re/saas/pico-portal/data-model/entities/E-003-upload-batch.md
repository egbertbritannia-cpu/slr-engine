# E-003 UploadBatch
Product term: Uploaded Batch · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | `Batch ID` in upload grid | [doc SRC-008] |
| project_id | integer | yes | - | FK -> E-002 | [doc SRC-008] |
| source_format | string | yes | generic | 15+ formats (`PubMed`, `RIS`, `EndNote`, etc.) | [doc SRC-008] |
| file_name | string | yes | - | Uploaded file name | [doc SRC-008] |
| record_count | integer | yes | 0 | `No of Records` | [doc SRC-008] |
| status | enum | yes | queued | `queued` \| `completed` \| `error` | [doc SRC-008] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-002 | N:1 | cascade | Parent project | [doc SRC-008] |
| yields | E-004 | 1:N | cascade | Imported citations | [doc SRC-008] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
