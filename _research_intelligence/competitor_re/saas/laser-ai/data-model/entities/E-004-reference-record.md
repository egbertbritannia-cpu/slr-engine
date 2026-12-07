# E-004 Reference Batch & Reference Record
Product term: Batch / Reference · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| project_id | uuid | yes | - | FK to E-003 | [doc SRC-016] |
| batch_id | uuid | yes | - | FK to import batch (RIS/TXT) | [doc SRC-016] |
| batch_distributed | boolean | yes | false | Locks batch-level delete once true | [doc SRC-016] |
| title | text | no | null | Normalized & raw title | [doc SRC-001] |
| authors | text | no | null | Normalized author string | [doc SRC-001] |
| doi | text | no | null | Digital Object Identifier | [doc SRC-001] |
| journal | text | no | null | Journal name | [doc SRC-001] |
| volume | text | no | null | Volume number | [doc SRC-001] |
| pages | text | no | null | Page range | [doc SRC-001] |
| abstract | text | no | null | Abstract text | [doc SRC-001] |
| dedup_status | enum | yes | `unique` | `unique \| primary \| duplicate` | [doc SRC-002] |
| ai_generated_ref | boolean | yes | false | True if extracted from orphan PDF pending human approval | [doc SRC-012] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_project | E-003 | N:1 | cascade | [doc SRC-016] |
| in_cluster | E-005 | N:1 | set null | [doc SRC-002] |
| has_pdfs | E-008 | 1:N | cascade | [doc SRC-025] |

## Lifecycle
Imported in RIS batch -> Deduplicated (`primary` or `duplicate`) -> Distributed to Screening -> Screened -> Extracted [doc SRC-002], [doc SRC-016].

## Rules
- R-001, R-002, R-005, R-006

## Not tested
- Exact character limit of RIS custom notes fields (L4 observe-only).
