# E-008 CriticalAppraisal
Product term: RoB Assessment · Parent: E-003 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| study_id | uuid | yes | - | FK -> E-003 | [doc SRC-012] |
| framework | enum | yes | RoB2 | `RoB2` \| `AMSTAR2` \| `NOS` | [doc SRC-012] |
| signaling_answers_json | json | yes | {} | Domain answers + AI rationale + highlight refs | [doc SRC-012] |
| overall_judgement | string | yes | - | Framework-computed RoB score | [doc SRC-012] |
| is_approved | boolean | yes | false | Human approval gate | [doc SRC-012] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| appraises | E-003 | N:1 | cascade | Target study | [doc SRC-012] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
