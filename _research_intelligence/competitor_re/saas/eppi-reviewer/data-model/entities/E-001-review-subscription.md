# E-001 Review & Subscription
Product term: Review (Non-shareable / Shareable) · Parent: none · Status: clean-room-inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | clean-room PK | `[inf] Q-001` |
| title | text | yes | - | review title | `[doc SRC-003]` |
| is_shareable | boolean | yes | false | `£35/mo` review fee if true | `[doc SRC-001]` |
| subscription_status | enum | yes | trial | trial \| active \| read_only_expired | `[doc SRC-001]` |
| expires_at | date | no | null | triggers read-only lock | `[doc SRC-001]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_many | E-002 ReferenceItem | 1:N | cascade | `[doc SRC-003]` |
| has_many | E-003 CodingTool | 1:N | cascade | `[doc SRC-003]` |
| has_many | E-006 WorkAssignment | 1:N | cascade | `[doc SRC-003]` |

## Lifecycle
Created under User account (`£10/mo`) or Shareable plan (`£35/mo`); degrades to read-only upon expiration (`[doc SRC-001]`).

## Rules
- `R-001`, `R-002`, `R-008`
