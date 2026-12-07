# S-001 Auth & Account Portal
Features: F-022 · URL: `/login` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Authenticates subscribers and non-commercial free users into `nested-knowledge.com`, enforcing 18+ eligibility, password/MFA policies, and Organization invite acceptance [doc SRC-026].

## Entry points
- Direct URL (`nested-knowledge.com`) or `Try` CTA on `about.nested-knowledge.com`.

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Auth Form | Email, password, MFA verification, sign-up / invite link | - | [doc SRC-026] |
| 2 | Plan / Pilot Link | First Nest free tier or Stripe subscription checkout | - | [doc SRC-025] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Initial load | Email/password fields | [doc SRC-026] |
| Typical | Valid login | Redirects to `S-002` Nests Homepage | [doc SRC-015] |

## Rules
- R-026

## Not tested
- Live MFA flow, SSO enterprise redirect, and session expiration UI (L4 observe-only).
