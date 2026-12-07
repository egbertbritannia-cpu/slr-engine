# Product Implications for `slr-engine`

1. **Adopt `V6.18.1.0` Radio-Button Rules Exactly**: EPPI-Reviewer's engineers documented why radio-button mutual exclusivity must forbid bulk-assign and parent-reparenting (`[doc SRC-004]`). Implementing those exact invariants prevents multi-coder data corruption in `slr-engine`.
2. **Bridge the "Meta-Analysis & Stats" Gap**: Reddit praised EPPI-Reviewer for offering "one login for everything including the stats" (`ovj2ci4`, `[doc SRC-011]`). Adding lightweight built-in meta-analysis (pooled effect, I-squared, forest plot) in `SCR-13` keeps users inside `slr-engine`.
3. **Never Charge Per-Project Collaboration Taxes**: Removing EPPI-Reviewer's `£35/mo/review` sharing penalty and read-only lockouts (`[doc SRC-001]`) is a major competitive advantage for student/academic teams.
