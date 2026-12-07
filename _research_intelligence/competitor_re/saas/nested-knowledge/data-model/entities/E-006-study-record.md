# E-006 Study Record & Deduplication Queue Item
Product term: Study / Reference / Duplicate · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Internal study ID + Nest Ref ID | [doc SRC-019] |
| nest_id | uuid | yes | - | FK to E-003 | [doc SRC-019] |
| title | text | no | null | Study title | [doc SRC-006] |
| abstract | text | no | null | Study abstract | [doc SRC-011] |
| doi | text | no | null | DOI | [doc SRC-006] |
| pmid | text | no | null | PubMed ID | [doc SRC-006] |
| pmcid | text | no | null | PubMed Central ID | [doc SRC-006] |
| issn | text | no | null | Journal ISSN checked against Usage Rights | [doc SRC-023] |
| origin_kind | enum | yes | `search` | `search \| expert_addition \| bibliomine` | [doc SRC-012] |
| dedup_queue_type | enum | no | null | `duplicate \| match` (null if active in nest) | [doc SRC-006] |
| inclusion_probability | numeric | no | null | Robot Screener / Screening Model probability `[0..1]` | [doc SRC-002] |
| full_text_status | enum | yes | `none` | `none \| uploaded \| no_full_text_found` | [doc SRC-012] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_nest | E-003 | N:1 | cascade | [doc SRC-019] |
| has_screening | E-007 | 1:N | cascade | [doc SRC-007] |
| has_tags | E-008 | M:N | cascade | [doc SRC-004] |
| has_appraisals | E-010 | 1:N | cascade | [doc SRC-013] |

## Lifecycle
Retrieved/Bibliomined -> Auto-deduped (or queued in `S-006`) -> Screened -> Tagged/MA Extracted -> Appraised -> Synthesis [doc SRC-006], [doc SRC-012].

## Rules
- R-005, R-006, R-021, R-024

## Not tested
- Study vs Report parent-child grouping representation for multi-publication trials (`SRC-012`) (L4 observe-only).
