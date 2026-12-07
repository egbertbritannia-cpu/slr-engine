# E-007 AssessmentQuestion
Product term: Domain / Set / Category · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| project_id | integer | yes | - | FK -> E-002 | [doc SRC-010] |
| module | enum | yes | extraction | `rob` \| `extraction` | [doc SRC-010] |
| domain_name | string | yes | Default | Study-type `Domain` | [doc SRC-010] |
| set_name | string | no | null | Optional repeating `Set` | [doc SRC-010] |
| question_type | enum | yes | notes | `single_select` \| `multi_select` \| `notes` \| `instructions` | [doc SRC-010] |
| is_required | boolean | yes | false | Gates `Completed` (`*`) | [doc SRC-010] |
| ai_query_enabled | boolean | yes | false | `Enable AI Query` + prompt | [doc SRC-010] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| answered_in | E-008 | 1:N | cascade | Reviewer/AI answers | [doc SRC-010] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
