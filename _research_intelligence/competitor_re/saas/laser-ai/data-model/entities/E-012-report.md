# E-012 Report & Section Lock
Product term: Report / Chapter / Section · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| project_id | uuid | yes | - | FK to E-003 | [doc SRC-011] |
| title | text | yes | - | Report title | [doc SRC-011] |
| is_template | boolean | yes | false | Reusable via `Save as template` | [doc SRC-011] |
| chapters | jsonb | yes | `[]` | Nested chapters and sections | [doc SRC-011] |
| active_section_lock_user_id | uuid | no | null | Pessimistic lock while user edits section | [doc SRC-011] |
| citation_style | text | no | null | Selected bibliography format for auto-references | [doc SRC-014] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_project | E-003 | N:1 | cascade | [doc SRC-011] |

## Lifecycle
Created from template or blank -> Section-locked editing with autosave -> Exported as DOCX/PDF [doc SRC-011], [doc SRC-014].

## Rules
- R-026

## Not tested
- Lock expiration timeout (`Q-007`) (L4 observe-only).
