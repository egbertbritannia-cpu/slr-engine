# E-006 KeywordOrTag
Product term: Keyword / Tag Group · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| project_id | integer | yes | - | FK -> E-002 | [doc SRC-009] |
| kind | enum | yes | tag | `keyword` \| `tag` | [doc SRC-009] |
| group_name | string | no | null | Tag group (cascade deletes tags) | [doc SRC-005] |
| pico_bucket | enum | no | other | `P` \| `I` \| `C` \| `O` \| `S` \| `Other` | [doc SRC-009] |
| polarity | enum | no | include | `include` \| `exclude` (keywords) | [doc SRC-009] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| classifies | E-004 | N:M | cascade | Tagged citations | [doc SRC-009] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
