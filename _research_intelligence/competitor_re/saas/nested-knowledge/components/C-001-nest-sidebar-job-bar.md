# C-001 Nest Left Sidebar & Background Job Indicator
Product name: Nest Menu & 3-bars progress icon · Used in: S-004, S-005, S-006, S-007, S-008, S-009, S-010, S-011, S-012, S-013, S-014 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Module Nav | Links to Home, Activity, Protocol, Literature Search, Screening, Tagging, MA Extraction (toggleable), Critical Appraisal, Study Inspector, Editors, Settings, Synthesis | [doc SRC-005], [doc SRC-007], [doc SRC-014] |
| 2 | Background Job Indicator | Top-right 3-bars icon displaying async Smart Screener / AST / SMAE job progress | [doc SRC-005] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Role/Mode-conditional | `Adjudicate Screening` shown only to Admins in Dual mode; `MA Extraction` hidden unless toggled on | [doc SRC-005], [doc SRC-007] |

## Not tested
- Exact polling interval of the 3-bars progress indicator (L4 observe-only).
