# S-003 Organization Management, Integrations & Usage Rights
Features: F-003, F-022, F-023 · URL: `/organizations/:id` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Centralizes org-level seats (user-agnostic swapping), team management, org templates, Embase API Key + Institutional Token setup, CCC RightFind integration, and the `Usage Rights` AI/ML permission matrix (per search engine & per ISSN) [doc SRC-010], [doc SRC-015], [doc SRC-023], [doc SRC-025].

## Entry points
- `Organization Management` menu from `S-002`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Integrations Panel | Elsevier Embase (`API Key` + `Institutional Token`), CCC RightFind | - | [doc SRC-010], [doc SRC-023] |
| 2 | Usage Rights Matrix | `Abstract` tab (engine -> `Unrestricted`/`Grant`/`Deny`) & `Full Text` tab (ISSN -> `Print`/`Digital`/`AI-ML`/`Reactive Share` + enforcement toggle + CSV upload) | - | [doc SRC-023] |
| 3 | Org Nests & Templates | Org-owned Nests, Hierarchy Templates, user seat manager | - | [doc SRC-015], [doc SRC-025] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Enforcement Off (Default) | Default `Usage Rights` state | Full texts unrestricted across Nests | [doc SRC-023] |
| Enforcement On | Admin toggles Full Text Usage Rights ON | Blocks AI tools on `Deny` and missing (`Unknown`) ISSNs | [doc SRC-023] |

## Rules
- R-003, R-026

## Not tested
- Live CSV upload validation errors in `Usage Rights` and Embase credential verification error copy (L4 observe-only).
