# E-004 ExclusionCriterion
Product term: Exclusion Criterion · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| project_id | uuid | yes | - | FK -> E-002 | [doc SRC-008] |
| label | string | yes | - | Criterion name | [doc SRC-008] |
| ai_prompt | text | no | null | Natural-language description for AI | [doc SRC-008] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| referenced_by | E-005 | 1:N | set_null | Screening exclusions | [doc SRC-008] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
