# E-002 User & Role Assignment
Product term: Organization Member / Project Member · Parent: E-001 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| organization_id | uuid | yes | - | FK to E-001 | [doc SRC-007] |
| email | text | yes | - | Unique user email; 18+ age attested | [doc SRC-029] |
| org_role | enum | yes | `member` | `owner \| administrator \| library_manager \| data_manager \| member` | [doc SRC-007] |
| project_role | enum | no | derived | `manager \| senior_researcher \| researcher \| librarian \| visitor` | [doc SRC-007] |
| can_claim_tasks | boolean | yes | true | False when replaced/removed from project or org | [doc SRC-014] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_org | E-001 | N:1 | cascade | [doc SRC-007] |
| assigned_to_project | E-003 | M:N | restrict | [doc SRC-007] |

## Lifecycle
Added by Administrator/Owner; project removal updates `can_claim_tasks=false` and triggers task reassignment [doc SRC-014], [doc SRC-023].

## Rules
- R-023

## Not tested
- Exact session token TTL and 2FA enrollment flags (L4 observe-only).
