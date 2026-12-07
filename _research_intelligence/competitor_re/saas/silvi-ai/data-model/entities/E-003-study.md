# E-003 Study
Product term: Study / Paper · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| project_id | uuid | yes | - | FK -> E-002 | [doc SRC-003] |
| source_db | string | no | null | `pubmed` \| `openalex` \| `eric` \| `ris` \| `plugin` | [doc SRC-004], [doc SRC-005] |
| title | text | yes | - | Paper title | [doc SRC-003] |
| abstract | text | no | null | Editable inline via `Edit` | [doc SRC-013] |
| doi | string | no | null | Used for OA PDF & lookup | [doc SRC-013] |
| pdf_url_or_blob | text | no | null | Auto OA or manual PDF upload | [doc SRC-013] |
| duplicate_group_id | uuid | no | null | Grouping key for `Studies with duplicates` | [doc SRC-006] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_decisions | E-005 | 1:N | cascade | Screening votes & AI suggestions | [doc SRC-007] |
| has_extractions | E-007 | 1:N | cascade | Highlight-anchored extracted values | [doc SRC-010] |
| has_rob_assessments | E-008 | 1:N | cascade | Critical appraisal scores | [doc SRC-012] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
