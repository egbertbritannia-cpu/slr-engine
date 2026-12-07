# E-002 Org/Nest Member & Role
Product term: Member / Collaborator · Parent: E-001 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| organization_id | uuid | no | null | FK to E-001 | [doc SRC-015] |
| nest_id | uuid | no | null | FK to E-003 | [doc SRC-015] |
| access_surface | enum | yes | `autolit` | `autolit \| synthesis` | [doc SRC-015] |
| role | enum | yes | `user` | `owner \| admin \| user \| viewer` | [doc SRC-015] |
| seat_tier | enum | yes | `free` | `free \| academic \| business_essentials \| enterprise \| enterprise_plus` | [doc SRC-025] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to_org | E-001 | N:1 | cascade | [doc SRC-015] |
| accesses_nest | E-003 | M:N | cascade | [doc SRC-015] |

## Lifecycle
Invited to Org/Nest -> Org Admins auto-inherit Nest Admin (cannot be demoted per-nest) -> User-agnostic seat swappable [doc SRC-015], [doc SRC-025].

## Rules
- R-026

## Not tested
- Exact permissions of collaborator orgs vs direct individual invites (L4 observe-only).
