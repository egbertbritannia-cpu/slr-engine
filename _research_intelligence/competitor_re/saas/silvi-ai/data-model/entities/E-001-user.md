# E-001 User
Product term: Account / Reviewer · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | auto | PK [inf] Q-001 | [inf] Q-001 |
| first_name | string | yes | - | GDPR stored personal data | [doc SRC-002] |
| last_name | string | yes | - | GDPR stored personal data | [doc SRC-002] |
| email | string | yes | - | Login & Stripe customer link | [doc SRC-002] |
| plan_tier | enum | yes | basic | `basic` \| `plus_individual` \| `plus_team` \| `enterprise` | [doc SRC-001] |
| deleted_at | datetime | no | null | 3-month grace period before purge | [doc SRC-002] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| participates_in | E-002 | N:M | restrict | Owner or collaborator | [doc SRC-011], [doc SRC-015] |

## Lifecycle
Ingested into `E-003`, screened (`E-005`), extracted with clickable PDF anchors (`E-007`), and appraised (`E-008`) (`[doc SRC-008]`, `[doc SRC-010]`, `[doc SRC-012]`).

## Not tested
- Exact backend DB engine, UUID vs integer keys, and PDF coordinate anchor schema (`Q-001`, `Q-004`).
