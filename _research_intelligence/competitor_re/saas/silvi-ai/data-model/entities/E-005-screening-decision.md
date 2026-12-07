# E-005 ScreeningDecision
Product term: Decision / AI Suggestion · Parent: E-003 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| study_id | uuid | yes | - | FK -> E-003 | [doc SRC-007] |
| user_id | uuid | no | null | FK -> E-001 (null if AI suggestion) | [doc SRC-008] |
| source_kind | enum | yes | human | `human` \| `ai_suggestion` | [doc SRC-008] |
| decision | enum | yes | include | `include` \| `exclude` | [doc SRC-007], [doc SRC-008] |
| criterion_id | uuid | no | null | FK -> E-004 | [doc SRC-008] |
| assigned_to_user_id | uuid | no | null | Bulk `Assign to user` | [doc SRC-011] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| decides_on | E-003 | N:1 | cascade | Target study | [doc SRC-007] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
