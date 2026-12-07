# E-005 ScreeningRating
Product term: Rating / Consistency Check · Parent: E-004 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-006] |
| record_id | integer | yes | - | FK -> E-004 | [doc SRC-006] |
| reviewer_id | integer | yes | - | FK -> E-001 | [doc SRC-007] |
| stage | enum | yes | title | `kappa_pilot` \| `title` \| `abstract` \| `full_text` | [doc SRC-006], [doc SRC-007] |
| decision | enum | yes | include | `include` \| `exclude` | [doc SRC-008] |
| exclusion_reason | string | no | null | Criterion-linked rejection reason | [doc SRC-006] |
| is_conflict | boolean | yes | false | Auto-flagged on disagreement | [doc SRC-006] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| rates | E-004 | N:1 | cascade | Target citation | [doc SRC-006] |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
