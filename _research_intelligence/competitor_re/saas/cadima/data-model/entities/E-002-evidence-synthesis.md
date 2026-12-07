# E-002 EvidenceSynthesis
Product term: Evidence Synthesis · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-004] |
| title | string | yes | - | Publicly listed title | [doc SRC-004], [doc SRC-007] |
| synthesis_type | enum | yes | systematic_review | `systematic_review` \| `systematic_map` | [doc SRC-004], [doc SRC-007] |
| question_type | enum | yes | PICO | `PICO` \| `PIT` \| `PO` | [doc SRC-007] |
| coordinator_id | integer | yes | - | FK -> E-001 (`RC`) | [doc SRC-007] |
| status | enum | yes | in_progress | `protocol` \| `in_progress` \| `completed` \| `published` | [doc SRC-004] |
| is_public | boolean | yes | false | Controls listing on `S-001` | [doc SRC-004], [doc SRC-006] |
| updated_at | date | yes | now() | Shown in public registry | [doc SRC-004] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| owns_searches | E-003 | 1:N | cascade | Search batches | [doc SRC-002] |
| owns_records | E-004 | 1:N | cascade | Merged references | [doc SRC-002] |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
