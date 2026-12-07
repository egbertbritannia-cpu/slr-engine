# E-008 SynthesisExport
Product term: Protocol / Final Review Artifact · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-007] |
| synthesis_id | integer | yes | - | FK -> E-002 | [doc SRC-007] |
| artifact_kind | enum | yes | prisma_docx | `protocol` \| `prisma_docx` \| `ref_xlsx` \| `ref_ris` \| `screening_xlsx` \| `extraction_xlsx` \| `appraisal_xlsx` | [doc SRC-006], [doc SRC-007] |
| file_path | string | yes | - | Downloadable / public file | [doc SRC-004], [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| generated_for | E-002 | N:1 | cascade | Parent synthesis | [doc SRC-007] |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
