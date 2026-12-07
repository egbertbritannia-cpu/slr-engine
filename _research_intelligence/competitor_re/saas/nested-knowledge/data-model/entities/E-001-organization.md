# E-001 Organization & Integrations
Product term: Organization · Parent: none · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| name | text | yes | - | Organization name | [doc SRC-015] |
| embase_api_key | text | no | null | Elsevier Developer Portal API key | [doc SRC-010] |
| embase_institutional_token | text | no | null | Manually issued Elsevier token tied to API key | [doc SRC-010] |
| rightfind_connected | boolean | yes | false | CCC RightFind feed enabled | [doc SRC-023] |
| full_text_rights_enforced | boolean | yes | false | Default false; blocks unknown ISSNs when true | [doc SRC-023] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| owns_nests | E-003 | 1:N | restrict | [doc SRC-015] |
| has_members | E-002 | 1:N | cascade | [doc SRC-015] |
| has_usage_rights | E-011 | 1:N | cascade | [doc SRC-023] |

## Lifecycle
Created for multi-user collaboration -> Connected to Stripe/License Agreement -> Hosts org templates & Nests [doc SRC-015], [doc SRC-025].

## Rules
- R-003, R-026

## Not tested
- Exact encryption-at-rest envelope for Elsevier Institutional Token (L4 observe-only).
