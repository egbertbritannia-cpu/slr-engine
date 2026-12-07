# E-001 Organization
Product term: Organization · Parent: none · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| name | text | yes | - | Organization display name | [doc SRC-007] |
| default_ris_mapping | jsonb | no | `{}` | Owner-configurable RIS field map | [doc SRC-007], [doc SRC-023] |
| default_project_settings | jsonb | no | `{}` | Owner-configurable project defaults | [doc SRC-007], [doc SRC-023] |
| role_overrides | jsonb | no | `{}` | Owner-customized project role permissions | [doc SRC-007] |
| created_at | timestamp | yes | now() | UTC timestamp | [inf] Q-009 |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| owns_projects | E-003 | 1:N | cascade | [doc SRC-007] |
| has_members | E-002 | 1:N | cascade | [doc SRC-007] |
| owns_vocabularies | E-010 | 1:N | cascade | [doc SRC-021] |

## Lifecycle
Created during tenant onboarding; Owner manages lifecycle of other Owners and settings [doc SRC-023].

## Rules
- R-023

## Not tested
- Live tenant ID structure and SSO identity provider link (L4 observe-only).
