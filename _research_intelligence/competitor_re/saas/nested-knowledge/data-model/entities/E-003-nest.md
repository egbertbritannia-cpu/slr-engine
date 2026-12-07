# E-003 Nest & Settings
Product term: Nest · Parent: E-001 · Status: L4-inferred

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | Primary key | [inf] Q-009 |
| owner_org_id | uuid | no | null | Single owning organization (E-001) | [doc SRC-015] |
| research_question | text | no | null | Propagated across Smart Search/Config/Tags/SMAE | [doc SRC-004], [doc SRC-005] |
| visibility | enum | yes | `private` | `public \| private \| protected` | [doc SRC-015], [doc SRC-016] |
| screening_mode | enum | yes | `standard` | `standard \| dual \| two_pass \| dual_two_pass \| criteria_based` | [doc SRC-007], [doc SRC-027] |
| smart_tags_enabled | boolean | yes | true | Toggles CST & AST visibility | [doc SRC-004], [doc SRC-024] |
| ma_extraction_enabled | boolean | yes | false | Toggles MA Extraction module | [doc SRC-005] |
| appraisal_systems | jsonb | yes | `[]` | Enabled systems (`rob2`, `robins_i`, `jbi`, `sign`, etc.) | [doc SRC-013] |
| pinned_version_id | uuid | no | null | FK to E-004 when Synthesis pinned | [doc SRC-008] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_versions | E-004 | 1:N | cascade | [doc SRC-008] |
| has_searches | E-005 | 1:N | cascade | [doc SRC-009] |
| contains_studies | E-006 | 1:N | cascade | [doc SRC-019] |
| has_tags | E-008 | 1:N | cascade | [doc SRC-024] |

## Lifecycle
Created -> Configured -> Active Living Review -> Read-only post-cancellation (retained for export) [doc SRC-022].

## Rules
- R-007, R-017, R-025, R-026

## Not tested
- Exact soft-delete retention policy for deleted Nests (L4 observe-only).
