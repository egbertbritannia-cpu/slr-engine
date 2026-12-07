# Clean-Room PRD: Rayyan-Parity Upgrades for `slr-engine`

1. **Keyboard-Driven Rapid Screening (`F-004`)**: Add single-key shortcuts (`I` Include, `E` Exclude, `M` Maybe, `J`/`K` next/prev) to `SCR-04` and `SCR-05` to match Rayyan Essential screening velocity (`[doc SRC-001]`, `[doc SRC-014]`).
2. **Dynamic Include/Exclude Keyword Highlighter (`F-003`)**: Add user-configurable (never pre-seeded with noisy defaults!) Include-green / Exclude-red keyword highlighting in `SCR-04` abstract cards (`[doc SRC-009]`).
3. **One-Click Auto-Resolve High-Confidence Duplicates (`F-002`)**: Extend `dedup.py` + `SCR-03` with an explicit rule-gated auto-merge action for exact DOI + normalized-title matches, preserving an audit log (`[doc SRC-001]`, `[doc SRC-009]`).
4. **Graphical PRISMA 2020 SVG/PNG Export (`F-015`)**: Upgrade `SCR-13` / `quality.py` from JSON/MD tables to downloadable PRISMA 2020 SVG/PNG flowcharts (`[doc SRC-001]`).
5. **Expanded Risk of Bias Frameworks (`F-014`)**: Add `ROB2`, `NOS`, `MMAT`, and `ROBINS-I` templates alongside the existing SWT302 4-item rubric (`[doc SRC-004]`).
