# E-007 Screening Decision & Adjudication
Product term: Screening Decision · Parent: E-006 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| study_id | uuid | yes | - | FK to E-006 | [doc SRC-007] |
| pass | enum | yes | `abstract` | `abstract \| full_text` | [doc SRC-007], [doc SRC-014] |
| reviewer_type | enum | yes | `human` | `human \| robot_screener \| smart_screener \| adjudicator` | [doc SRC-002], [doc SRC-003], [doc SRC-007] |
| reviewer_id | uuid | no | null | User ID if human/adjudicator | [doc SRC-007] |
| decision | enum | yes | - | `advance \| include \| exclude` | [doc SRC-003], [doc SRC-007] |
| exclusion_reason_id | uuid | no | null | Required when `decision = exclude` | [doc SRC-007] |
| criteria_answers | jsonb | no | `[]` | Smart Screener Yes/No + source annotations | [doc SRC-003] |
| is_adjudicated | boolean | yes | false | True when finalized in Dual mode | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| evaluates_study | E-006 | N:1 | cascade | [doc SRC-007] |

## Lifecycle
Reviewer 1 + Reviewer 2 (Human/Robot/Smart) -> Auto-Adjudicate (`Any`/`Exact`/`Shared`) or Admin manual adjudication -> Final PRISMA status [doc SRC-007].

## Rules
- R-007, R-008, R-010, R-011, R-012, R-013, R-014

## Not tested
- Audit trail retention of overridden reviewer calls post-adjudication (L4 observe-only).
