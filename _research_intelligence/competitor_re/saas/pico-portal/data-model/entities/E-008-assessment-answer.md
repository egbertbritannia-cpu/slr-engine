# E-008 AssessmentAnswer
Product term: RoB / Extraction / AI Answer · Parent: E-004 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| cite_id | integer | yes | - | FK -> E-004 | [doc SRC-010] |
| question_id | integer | yes | - | FK -> E-007 | [doc SRC-010] |
| tab_name | string | no | null | Repeating `Tab` (`Outcome 1`, `Outcome 2`) | [doc SRC-010] |
| user_id | uuid | no | null | Reviewer, Judicator, or `Ask AI` | [doc SRC-010], [doc SRC-011] |
| answer_value | text | no | null | Autosaved selection/text | [doc SRC-010] |
| notes | text | no | null | Verbatim quote / justification | [doc SRC-010] |
| is_completed | boolean | yes | false | Form-level completion state | [doc SRC-010] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_cite | E-004 | N:1 | cascade | Target citation | [doc SRC-010] |
| answers_q | E-007 | N:1 | cascade | Question schema | [doc SRC-010] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
