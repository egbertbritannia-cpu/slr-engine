# S-012 Review Settings & Account Profile
Features: F-001, F-012, F-013 · URL: `/:user/:slug/settings/, /settings/profile/` · Status: draft

## Purpose
Review `Manage Access` (invite by followed user, email, or copyable code `blog/20`), `Transfer Ownership` (`blog/17`), and user profile settings (no username edit `#126`, no account delete `#131`) (`[doc SRC-007]`, `[doc SRC-009]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-001]`, `[doc SRC-007]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-002`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Manage Access panel | Invite followed users, email invite, copyable invitation code, `Transfer Ownership` | C-002 | [doc SRC-007] |
| 2 | Account Profile | Contact email (hidden on public profile `blog/13`); picture upload broken (`#122`) | C-001 | [doc SRC-007], [doc SRC-009] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New review before BibTeX import | Empty study list; Data Extraction form unavailable until QA checklist created | [doc SRC-006] |
| Typical | Active SLR workspace | 3-phase tabs (`Planning`, `Conducting`, `Reporting`) | [doc SRC-007] |
| Error | Login (`parsif.al/login/`) or duplicate `DataExtraction` export | `HTTP 500` or `Error: get() returned more than one DataExtraction` | [doc SRC-009] |

## Not tested
- Live authenticated DOM inspection (`Q-002`, blocked by L4 rule and Nov 2026 `HTTP 500` login outage `SRC-009`).
