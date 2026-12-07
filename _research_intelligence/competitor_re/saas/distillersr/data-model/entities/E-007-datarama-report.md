# E-007 DataramaReport
Product term: Saved Datarama Report · Parent: E-001 Project · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`reports/datarama/{reportid}`) | `[doc SRC-005]` |
| project_id | integer | yes | - | FK -> E-001.id | `[doc SRC-005]` |
| name | text | yes | - | saved report title | `[doc SRC-005]` |
| report_format | text | no | null | export format | `[doc SRC-005]` |
| jmespath | text | no | null | JSON projection query | `[doc SRC-005]` |
| consensus_filter | text | no | null | conflict/consensus mode | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Project | N:1 | cascade | `[doc SRC-005]` |

## Lifecycle
Saved via `/projects/{id}/reports/datarama`, executed ad-hoc via `POST /datarama/query` (`[doc SRC-005]`).

## Rules
- `R-007`, `R-009`
