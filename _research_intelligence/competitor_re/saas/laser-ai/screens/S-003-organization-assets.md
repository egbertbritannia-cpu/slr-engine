# S-003 Organization Settings & Reusable Assets Hub
Features: F-001, F-002, F-015, F-024 · URL: `/organization/settings` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Centralizes organization-wide governance: user lifecycle, 5 organization roles, RIS mapping defaults, project role permission overrides, reusable screening instructions, highlight sets, DEF templates, report templates, and hierarchical Controlled Vocabularies [doc SRC-007], [doc SRC-021], [doc SRC-023].

## Entry points
- Global main navigation rail (`C-001`) for `Owner`, `Administrator`, `Data Manager`, or `Library Manager` roles.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Global Nav Rail | Links to `Vocabularies`, `Templates`, `Highlight Sets`, `Org Settings`, `Team` | C-001 | [doc SRC-021], [doc SRC-023] |
| 2 | Controlled Vocabulary Tree | Left: suggested terms from prior projects + import/export; Center: Parent/Child/Sibling tree; Right: term editor | C-006 | [doc SRC-021] |
| 3 | Org Settings & Role Matrix | User role assignments, RIS field mapping defaults, default project settings | - | [doc SRC-007], [doc SRC-023] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Typical | Open as Owner/Admin/Data Manager | Editable vocabularies, templates, and member list | [doc SRC-021], [doc SRC-023] |
| No permission | Open as `Member` | Hidden from nav / restricted from modifying org assets | [doc SRC-007] |

## Rules
- R-019 (Controlled vocabulary hierarchy & role gating) [doc SRC-021].

## Not tested
- Live DOM controls for RIS mapping editor, vocabulary import/export file formats, and Owner-only promotion flows (L4 observe-only).
