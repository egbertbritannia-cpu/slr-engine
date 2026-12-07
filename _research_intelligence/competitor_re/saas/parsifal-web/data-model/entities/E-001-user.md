# E-001 User
Product term: Author / User · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-007] |
| username | string | yes | - | Immutable after signup (`#126`) | [doc SRC-007], [doc SRC-009] |
| email | string | yes | - | Login credential (hidden publicly `blog/13`) | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| owns_or_coauthors | E-002 | N:M | restrict | Review collaboration | [doc SRC-007] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
