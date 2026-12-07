# E-004 Nest Version Snapshot
Product term: Nest Version · Parent: E-003 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| nest_id | uuid | yes | - | FK to E-003 | [doc SRC-008] |
| name | text | yes | - | Editable version label | [doc SRC-008] |
| captured_at | timestamp | yes | now() | Must be current timestamp (no backdating) | [doc SRC-008] |
| total_records | integer | yes | 0 | Study count at snapshot | [doc SRC-008] |
| included_records | integer | yes | 0 | Included count at snapshot | [doc SRC-008] |
| is_synthesis_pinned | boolean | yes | false | Pins Synthesis display to this snapshot | [doc SRC-008] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| snapshots_nest | E-003 | N:1 | cascade | [doc SRC-008] |

## Lifecycle
Manually saved (`Save a Version`) -> Optionally pinned to Synthesis or forked (`Restore Copy`) -> Irreversibly deleted [doc SRC-008].

## Rules
- R-025

## Not tested
- Storage mechanism (copy-on-write vs full JSON blob) (`Q-009`) (L4 observe-only).
