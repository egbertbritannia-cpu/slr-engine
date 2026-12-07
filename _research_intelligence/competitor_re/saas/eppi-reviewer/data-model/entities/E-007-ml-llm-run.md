# E-007 ML & LLM Automation Run
Product term: Priority Screening / Classifier / LLM Coding Run · Parent: E-001 Review · Status: clean-room-inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | clean-room PK | `[inf] Q-004` |
| review_id | integer | yes | - | FK -> E-001.id | `[doc SRC-003]` |
| engine_type | enum | yes | priority_screening | priority_screening \| classifier \| clustering \| llm_coding | `[doc SRC-003]`, `[doc SRC-005]` |
| model_name | text | no | null | e.g. `GPT 5.6 terra`, `Claude Fable 5`, `Llama 3.3` | `[doc SRC-004]` |
| stopping_metric | float | no | null | statistical stopping score | `[doc SRC-003]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | `[doc SRC-003]` |

## Lifecycle
Triggered from Machine Learning / LLM tabs; evaluated via `Evaluate LLM` (`[doc SRC-003]`, `[doc SRC-005]`).

## Rules
- `R-012`
