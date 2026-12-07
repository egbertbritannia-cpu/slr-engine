# S-002 Nests Homepage & Org Folders
Features: F-022 · URL: `/nests` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Lists personal and organization-owned Nests grouped into folders, provides Demo Nests (`CER`, `HTA`, `ACE/ARB`) and `Create Nest`, and links to Organization Management (`S-003`) [doc SRC-015], [doc SRC-025].

## Entry points
- Post-login default or AutoLit home breadcrumb.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Org & Folder Tree | Organization folders, personal Nests, Demo Nests | - | [doc SRC-015] |
| 2 | Nest List & Actions | Nest cards, `Create Nest`, `Subscriptions` link | - | [doc SRC-025] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Free Tier | Free account (1 Nest) | Collaboration controls disabled; 1 active Nest | [doc SRC-015], [doc SRC-025] |
| Post-Cancel | Cancelled Stripe/License plan | Existing Nests readable & exportable; add/update disabled | [doc SRC-022] |

## Rules
- R-026

## Not tested
- Live DOM layout and folder nesting depth (L4 observe-only).
