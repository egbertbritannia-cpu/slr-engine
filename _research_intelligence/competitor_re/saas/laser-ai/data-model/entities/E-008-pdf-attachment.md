# E-008 Full-Text PDF Attachment
Product term: PDF Attachment · Parent: E-004 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| reference_id | uuid | no | null | FK to E-004 (null until matched) | [doc SRC-025] |
| filename | text | yes | - | Parsed as `AuthorName-Year-Title.pdf` for auto-match | [doc SRC-025] |
| page_count | integer | yes | - | Auto-matching skipped if > 60 pages | [doc SRC-025] |
| is_image_only | boolean | yes | false | Auto-matching skipped if scanned image PDF | [doc SRC-025] |
| match_method | enum | yes | `manual` | `auto_filename \| manual` | [doc SRC-025] |
| storage_uri | text | yes | - | Project-scoped encrypted blob; deleted with project | [doc SRC-009] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| attached_to_reference | E-004 | N:1 | cascade | [doc SRC-025] |

## Lifecycle
Uploaded manually (post external OpenAlex/Article Galaxy fetch) -> Auto-matched or Manual queue -> Linked -> Deleted with project [doc SRC-008], [doc SRC-009], [doc SRC-025].

## Rules
- R-015, R-016

## Not tested
- Maximum file size in MB and exact text extraction parser (L4 observe-only).
