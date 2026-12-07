# E-005 ScreeningDecision
Product term: Decision / Adjudication · Parent: E-004 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| cite_id | integer | yes | - | FK -> E-004 | [doc SRC-009] |
| user_id | uuid | yes | - | FK -> E-001 (`Reviewer` or `Judicator`) | [doc SRC-007] |
| stage | enum | yes | abstract | `abstract` \| `full_text` | [doc SRC-009] |
| vote | enum | yes | yes | `yes` \| `maybe` \| `exclude` | [doc SRC-009] |
| exclude_reason | string | no | null | `P`/`I`/`C`/`O`/`S`/custom/`Omit`/`Other` | [doc SRC-009] |
| is_final_consensus | boolean | yes | false | Superseding `Judicator` decision | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| votes_on | E-004 | N:1 | cascade | Target citation | [doc SRC-009] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
