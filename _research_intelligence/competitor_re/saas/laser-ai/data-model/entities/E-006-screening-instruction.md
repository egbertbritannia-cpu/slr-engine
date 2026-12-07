# E-006 Screening Instruction & Decision Logic
Product term: Screening Instruction / Decision Logic · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| project_id | uuid | yes | - | FK to E-003 | [doc SRC-003] |
| stage | enum | yes | - | `tiab \| full_text` | [doc SRC-003], [doc SRC-004] |
| version | integer | yes | 1 | Incremented on major edits / AI rerun | [doc SRC-014] |
| status | enum | yes | `draft` | `draft \| approved` | [doc SRC-014] |
| narrative_criteria | text | yes | - | Protocol eligibility text | [doc SRC-003] |
| decision_questions | jsonb | yes | `[]` | Ordered questions (`Yes`/`No`/`Unclear` -> outcome + exclusion reason) | [doc SRC-003], [doc SRC-004] |
| exclusion_reasons | jsonb | yes | `[]` | Ordered hierarchy for `OUT vs OUT` resolution | [doc SRC-017] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_project | E-003 | N:1 | cascade | [doc SRC-003] |

## Lifecycle
Draft -> Approved by team -> Versioned on update (unstarted tasks reprocessed) [doc SRC-003], [doc SRC-014].

## Rules
- R-007, R-008, R-010, R-017

## Not tested
- Exact JSON schema of individual `decision_questions` nodes (L4 observe-only).
