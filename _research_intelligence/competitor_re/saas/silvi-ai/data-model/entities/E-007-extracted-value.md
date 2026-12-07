# E-007 ExtractedValue
Product term: Tagged PDF Highlight · Parent: E-003 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| study_id | uuid | yes | - | FK -> E-003 | [doc SRC-010] |
| tag_id | uuid | yes | - | FK -> E-006 | [doc SRC-010] |
| value | text | yes | - | Extracted text/number/category | [doc SRC-009] |
| pdf_anchor_json | json | no | null | Page & paragraph highlight coords [inf] Q-004 | [doc SRC-010], [inf] Q-004 |
| provenance_status | enum | yes | approved | `ai_pending` \| `approved` | [doc SRC-010] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_study | E-003 | N:1 | cascade | Source study | [doc SRC-010] |
| uses_tag | E-006 | N:1 | cascade | Tag schema | [doc SRC-010] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
