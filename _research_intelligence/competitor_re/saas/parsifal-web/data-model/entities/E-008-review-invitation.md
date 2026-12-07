# E-008 ReviewInvitation
Product term: Manage Access Invite · Parent: E-002 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-007] |
| review_id | integer | yes | - | FK -> E-002 | [doc SRC-007] |
| invite_code | string | yes | - | Copyable code (`blog/20`) | [doc SRC-007] |
| email | string | no | null | Email invite target | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| grants_access_to | E-002 | N:1 | cascade | Target review | [doc SRC-007] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
