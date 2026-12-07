# E-004 Reference
Product term: Reference + Tags/Labels/Attachments · Parent: E-001 Project · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| refid | integer | yes | - | PK (`references/{refid}`) | `[doc SRC-005]` |
| project_id | integer | yes | - | FK -> E-001.id | `[doc SRC-005]` |
| author | text | no | null | author list | `[doc SRC-005]` |
| title | text | yes | - | reference title | `[doc SRC-005]` |
| abstract | text | no | null | reference abstract | `[doc SRC-005]` |
| level | integer | no | 1 | current review level | `[doc SRC-005]` |
| tags_json | json | no | `{}` | `TagResponse` (`DOI`, `Journal`, `ISSN`, etc.) | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Project | N:1 | cascade | `[doc SRC-005]` |
| has_many | E-006 ResponseSet | 1:N | cascade | `[doc SRC-005]` |

## Lifecycle
Imported via search upload or `/datarama/import`; annotated via `/tags`, `/labels`, and `/attachments` (`[doc SRC-005]`).

## Rules
- `R-001`
