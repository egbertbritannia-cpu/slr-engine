# E-002 Project
Product term: PICO Portal Project · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | Project number used in Support/Ask AI | [doc SRC-007], [doc SRC-010] |
| name | string | yes | - | Only required field on create | [doc SRC-005] |
| description | text | no | null | Feeds `ARCTIC` priority screening | [doc SRC-005] |
| search_criteria | text | no | null | Feeds `ARCTIC` priority screening | [doc SRC-005] |
| stage_workflows_json | json | yes | single | Per-stage workflow enum (`single`, `single_qc`, `dual`, `dual_principal`, `calibration`) | [doc SRC-005], [doc SRC-010] |
| preferences_json | json | yes | {} | `merge_duplicates`, `remove_non_rcts`, `likely_includes_first`, `libkey_org`, blinding | [doc SRC-006] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| owns_batches | E-003 | 1:N | cascade | Citation uploads | [doc SRC-008] |
| owns_citations | E-004 | 1:N | cascade | Project articles | [doc SRC-008] |
| owns_schemas | E-007 | 1:N | cascade | RoB & Extraction schemas | [doc SRC-010] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
