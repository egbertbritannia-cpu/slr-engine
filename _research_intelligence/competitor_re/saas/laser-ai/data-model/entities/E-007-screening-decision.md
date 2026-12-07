# E-007 Screening Task & Decision
Product term: Screening Task / Decision · Parent: E-004 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| reference_id | uuid | yes | - | FK to E-004 | [doc SRC-019] |
| stage | enum | yes | - | `tiab \| full_text` | [doc SRC-003], [doc SRC-004] |
| reviewer_id | uuid | no | null | Assigned user or claimed from open pool | [doc SRC-020] |
| distribution_mode | enum | yes | `manual` | `manual \| auto_proportional \| auto_individual \| open_pool` | [doc SRC-020] |
| decision | enum | no | null | `include \| exclude \| postpone` | [doc SRC-019] |
| exclusion_reason_id | text | no | null | Required when `decision = exclude` | [doc SRC-019] |
| ai_suggested_decision | enum | no | null | AI Decision Logic Executor hint | [doc SRC-003], [doc SRC-014] |
| ai_question_answers | jsonb | no | `[]` | Per-question answers, rationales, highlighted spans | [doc SRC-003] |
| is_sent | boolean | yes | false | True after `Send decision`; locks researcher edits | [doc SRC-019] |
| conflict_state | enum | yes | `none` | `none \| in_vs_out \| out_vs_out \| resolved` | [doc SRC-017] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| evaluates_reference | E-004 | N:1 | cascade | [doc SRC-019] |
| assigned_to_user | E-002 | N:1 | set null | [doc SRC-020] |

## Lifecycle
Distributed -> Drafted (unsent) -> Sent (`is_sent=true`, locked to researcher) -> Conflict Check -> Final Consensus [doc SRC-017], [doc SRC-019].

## Rules
- R-009, R-011, R-012, R-013, R-014

## Not tested
- Exact representation of structured comments vs free-text comments (L4 observe-only).
