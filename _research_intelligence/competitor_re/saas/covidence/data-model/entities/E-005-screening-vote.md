# E-005 ScreeningVote
Product term: Vote · Parent: E-003 · Status: inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | PK | [inf] Q-002 |
| reference_id | uuid | yes | - | FK -> E-003.id | [doc SRC-003] |
| reviewer_id | uuid | yes | - | user identifier | [doc SRC-003] |
| stage | enum | yes | title_abstract | title_abstract \| full_text \| conflict_resolution | [doc SRC-003] |
| vote | enum | yes | - | yes \| no \| maybe | [doc SRC-003] |
| exclusion_reason_id | uuid | no | null | FK -> E-006.id (required if full_text no) | [doc SRC-003] |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-003 Reference | N:1 | cascade | [doc SRC-003] |
| references | E-006 ExclusionReason | N:1 | restrict | [doc SRC-003] |

## Lifecycle
Created and mutated via web session workflows; trial data purged 7 days post-expiration. `[doc SRC-002]`

## Rules
- R-004, R-005, R-008

## Not tested
- Exact SQL column types and indexes on `app.covidence.org` (L4 observe-only).
