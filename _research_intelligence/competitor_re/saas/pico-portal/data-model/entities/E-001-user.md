# E-001 User
Product term: Member / User · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| email | string | yes | - | Work/school email for free academic tier | [doc SRC-002] |
| name | string | yes | - | Displayed on decisions & Lead analytics | [doc SRC-007] |
| plan_tier | enum | yes | free | `free` \| `individual` \| `team` \| `enterprise` | [doc SRC-002] |
| last_login_at | datetime | no | null | Visible to Owner in Team Metrics | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| holds_roles | E-002 | N:M | restrict | Project membership via 8-role matrix | [doc SRC-007] |

## Lifecycle
Ingested via `E-003` into `E-004` (`CiteID`), voted in `E-005`, and extracted/appraised in `E-008` (`[doc SRC-008]`–`[doc SRC-010]`).

## Not tested
- Exact SQL Server/Postgres Azure schema types (`Q-001`, `Q-002`).
