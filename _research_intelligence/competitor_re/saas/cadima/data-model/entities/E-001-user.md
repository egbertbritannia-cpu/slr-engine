# E-001 User
Product term: Registered User · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-006] |
| name | string | yes | - | Registration modal | [doc SRC-001] |
| lastname | string | yes | - | Registration modal | [doc SRC-001] |
| email | string | yes | - | Unique login identifier | [doc SRC-001] |
| password_hash | string | yes | - | Auth credential [inf] Q-002 | [inf] Q-002 |
| terms_accepted_at | datetime | yes | - | Mandatory JKI ToS gate | [doc SRC-001], [doc SRC-005] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| member_of | E-002 | N:M | restrict | Team membership | [doc SRC-007] |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
