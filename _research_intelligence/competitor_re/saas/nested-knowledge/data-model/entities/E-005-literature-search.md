# E-005 Literature Search & Schedule
Product term: Automatic Search / Import · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| nest_id | uuid | yes | - | FK to E-003 | [doc SRC-009] |
| source_type | enum | yes | - | `api_search \| file_import \| bibliomine \| manual` | [doc SRC-009], [doc SRC-011] |
| search_engine | enum | yes | - | `pubmed \| europepmc \| clinicaltrials \| doaj \| maude \| openalex \| embase \| ris` | [doc SRC-009], [doc SRC-010] |
| query_string | text | yes | - | Locked after creation | [doc SRC-009] |
| date_filter | jsonb | no | null | Locked after creation | [doc SRC-009] |
| schedule_cron | text | no | null | Editable recurring schedule (e.g., monthly) | [doc SRC-009] |
| notify_admins | boolean | yes | false | Email on recurring auto-run only | [doc SRC-009] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_nest | E-003 | N:1 | cascade | [doc SRC-009] |
| retrieves_studies | E-006 | M:N | set null | [doc SRC-009] |

## Lifecycle
Created (query/engine/date locked) -> Recurring schedule fires -> New studies deduplicated & queued [doc SRC-009].

## Rules
- R-001, R-002, R-003, R-004

## Not tested
- Exact PRISMA duplicate-count override field (`SRC-009`) (L4 observe-only).
