# E-010 Critical Appraisal Assessment
Product term: Critical Appraisal · Parent: E-006 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| study_id | uuid | yes | - | FK to E-006 (included studies only) | [doc SRC-013] |
| system | enum | yes | - | `sign_2011 \| sign_2019 \| rob1 \| rob2 \| jbi_2020 \| nos \| robins_i \| quadas_2 \| robis \| robias \| roboas` | [doc SRC-013] |
| scope | enum | yes | `entire_study` | `entire_study \| outcome` | [doc SRC-013] |
| outcome_id | uuid | no | null | Target outcome if `scope = outcome` | [doc SRC-013] |
| item_judgments | jsonb | yes | `{}` | Per-domain ratings, comments, and SCA annotations | [doc SRC-013], [doc SRC-020] |
| sca_suggested | boolean | yes | false | True if populated by Smart Critical Appraisal (never overwrites human) | [doc SRC-020] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| appraises_study | E-006 | N:1 | cascade | [doc SRC-013] |

## Lifecycle
Enabled in `S-014` -> Optional SCA draft on full-text studies -> Human autosaved appraisal (Single/Dual) -> Stoplight visuals (`S-013`) [doc SRC-013], [doc SRC-020].

## Rules
- R-019, R-020

## Not tested
- Domain-to-overall-judgment rollup formulas across all 9 systems (L4 observe-only).
