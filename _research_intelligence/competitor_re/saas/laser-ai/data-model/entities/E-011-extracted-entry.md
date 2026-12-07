# E-011 Extracted Entry & Linked Evidence Span
Product term: Extracted Entry · Parent: E-004 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| reference_id | uuid | yes | - | FK to E-004 | [doc SRC-015] |
| form_version_id | uuid | yes | - | FK to E-009 | [doc SRC-014] |
| field_id | text | yes | - | Target DEF field | [doc SRC-015] |
| subsection_instance_id | uuid | no | null | Identifies repeating arm/outcome/timepoint instance | [doc SRC-015] |
| value_text | text | no | null | Human-verified or AI-suggested extracted value | [doc SRC-005], [doc SRC-012] |
| vocabulary_term_id | uuid | no | null | Mapped term from E-010 | [doc SRC-012], [doc SRC-021] |
| pdf_span_anchor | jsonb | no | null | Page & character/bounding-box span for flashing PDF highlight | [doc SRC-005], [doc SRC-014] |
| ai_suggestion_status | enum | yes | `manual` | `manual \| ai_pending \| ai_accepted \| ai_modified \| ai_rejected` | [doc SRC-013] |
| qa_status | enum | yes | `pending` | `pending \| validated \| cleaned` | [doc SRC-018] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| extracted_from_ref | E-004 | N:1 | cascade | [doc SRC-015] |
| anchored_to_pdf | E-008 | N:1 | set null | [doc SRC-005] |

## Lifecycle
AI suggested (text/table) or manual entry -> Accepted/Modified/Rejected -> QA validated -> Exported (`Simplified`/`Statistical`/Flexible Analysis) [doc SRC-012], [doc SRC-013], [doc SRC-018].

## Rules
- R-020, R-021, R-022, R-025

## Not tested
- Exact JSON shape of `pdf_span_anchor` coordinates (`Q-006`) (L4 observe-only).
