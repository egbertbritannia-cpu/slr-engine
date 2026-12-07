# E-011 Usage Rights Rule (Engine / ISSN)
Product term: Usage Rights · Parent: E-001 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| organization_id | uuid | yes | - | FK to E-001 | [doc SRC-023] |
| tier | enum | yes | - | `abstract_engine \| full_text_issn` | [doc SRC-023] |
| target_key | text | yes | - | Search engine name or Journal ISSN | [doc SRC-023] |
| origin | enum | yes | `manual` | `manual \| rightfind` | [doc SRC-023] |
| ai_ml_use | enum | yes | `unrestricted` | `unrestricted \| grant \| deny \| unknown` | [doc SRC-023] |
| print_right | enum | no | `unknown` | `grant \| deny \| unknown` (Full Text only) | [doc SRC-023] |
| digital_use | enum | no | `unknown` | `grant \| deny \| unknown` (Full Text only) | [doc SRC-023] |
| reactive_share | enum | no | `unknown` | `grant \| deny \| unknown` (Full Text only) | [doc SRC-023] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| governed_by_org | E-001 | N:1 | cascade | [doc SRC-023] |

## Lifecycle
Populated manually/CSV or synced from CCC RightFind -> Checked prior to AI tool execution when enforcement enabled [doc SRC-023].

## Rules
- R-026

## Not tested
- Exact conflict resolution if CSV upload overwrites RightFind rows (`SRC-023` notes CSV overwrites RightFind) (`Q-007`).
