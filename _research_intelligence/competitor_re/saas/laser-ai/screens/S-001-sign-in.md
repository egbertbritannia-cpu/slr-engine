# S-001 Sign-In & Auth Portal
Features: F-001 · URL: `/login` [inf] Q-006 · Status: L4-doc-reconstructed

## Purpose
Authenticate organization and project users into the Laser AI cloud workspace (`app.laser.ai`), enforcing 18+ age eligibility and organization membership routing [doc SRC-029].

## Entry points
- Direct URL navigation or `Sign up and sign in` help flow [doc SRC-026].

## Anatomy
| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | Auth Card | Email/password credentials, sign-in submit, registration link | - | [inf] Q-006 |
| 2 | Legal Footer | Links to Privacy Policy and DPA | - | [doc SRC-029] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | Initial load | Blank credential inputs | [inf] Q-006 |
| Error | Invalid credentials or <18 restriction | Auth error / account deactivation notice | [doc SRC-029] |
| Typical | Valid user login | Redirects to `S-002` My Projects List | [doc SRC-026] |

## Rules
- R-021 (Organization/project role enforcement post-auth) [doc SRC-007].

## Not tested
- Live DOM, SSO/SAML options, 2FA challenge flows, password reset emails, and keyboard tab order (L4 observe-only).
