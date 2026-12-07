# E-002 Project
Product term: Review Project · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| owner_id | uuid | yes | - | FK -> E-001 (sees AI Suggestions) | [doc SRC-015] |
| title | string | yes | - | Mutable project title | [doc SRC-003] |
| description | text | no | null | Used as context for AI screening | [doc SRC-008] |
| blinding_config_json | json | no | null | Per-user/artifact blinding rules | [doc SRC-011] |
| rob_framework | enum | no | null | `none` \| `RoB2` \| `AMSTAR2` \| `NOS` | [doc SRC-012] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| contains_studies | E-003 | 1:N | cascade | Imported studies | [doc SRC-003] |
| defines_criteria | E-004 | 1:N | cascade | Exclusion criteria | [doc SRC-008] |
| defines_tags | E-006 | 1:N | cascade | Extraction schema tags | [doc SRC-009] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
