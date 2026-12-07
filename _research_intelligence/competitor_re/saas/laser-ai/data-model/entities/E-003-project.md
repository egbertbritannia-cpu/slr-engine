# E-003 Project
Product term: Project · Parent: E-001 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| organization_id | uuid | yes | - | FK to E-001 | [doc SRC-007] |
| folder_id | uuid | no | null | Optional project folder grouping | [doc SRC-007] |
| title | text | yes | - | Project name | [doc SRC-026] |
| description | text | no | `""` | Shown on S-004 dashboard | [doc SRC-026] |
| stages_config | jsonb | yes | - | Predefined review stages (Preliminary, TiAb, Full-Text, Extraction, QA) | [doc SRC-010], [doc SRC-020] |
| ai_acceptance_rate | numeric | no | null | Aggregated extraction AI acceptance % | [doc SRC-013] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| contains_references | E-004 | 1:N | cascade | [doc SRC-016] |
| has_instructions | E-006 | 1:N | cascade | [doc SRC-003] |
| has_forms | E-009 | 1:N | cascade | [doc SRC-014] |
| has_reports | E-012 | 1:N | cascade | [doc SRC-011] |

## Lifecycle
Created -> Active (Stages configured) -> Living Updates -> Deleted (purges uploaded PDFs and derived extracted text) [doc SRC-009].

## Rules
- R-026

## Not tested
- Soft-delete retention grace period prior to physical purge (L4 observe-only).
