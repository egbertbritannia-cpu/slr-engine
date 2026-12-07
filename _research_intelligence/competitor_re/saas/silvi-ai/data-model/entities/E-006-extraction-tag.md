# E-006 ExtractionTag
Product term: Tag · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| project_id | uuid | yes | - | FK -> E-002 | [doc SRC-009] |
| title | string | yes | - | Column name in Analysis | [doc SRC-009] |
| tag_type | enum | yes | text | `text` \| `numeric` \| `category` | [doc SRC-009] |
| color | string | yes | - | Visual highlight color | [doc SRC-009] |
| ai_description | text | no | null | Extraction prompt | [doc SRC-010] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| values | E-007 | 1:N | cascade | Extracted highlights | [doc SRC-010] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
