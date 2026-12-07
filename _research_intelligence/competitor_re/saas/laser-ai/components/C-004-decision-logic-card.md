# C-004 AI Decision Logic Tree & Rationale Card
Product name: Decision Logic Generator / Executor · Used in: S-007, S-008, S-010 · Status: L4-doc-reconstructed

## Anatomy
| # | Part | Content | Evidence |
|---|---|---|---|
| 1 | Question Sequence | Ordered single-concept questions (`Yes`/`No`/`Unclear` outcomes mapped to Include/Exclude/Unclear + Exclusion Reason) | [doc SRC-003], [doc SRC-004] |
| 2 | AI Hint & Rationale | Per-question suggested answer, plain-text rationale, and highlighted source passage | [doc SRC-003], [doc SRC-014] |

## States
| State | Visual change | Evidence |
|---|---|---|
| Draft vs Approved | Editable draft after protocol generation; locked operational version during screening | [doc SRC-003], [doc SRC-014] |

## Not tested
- Exact UI affordance for overriding individual question hints vs overall record decision (L4 observe-only).
