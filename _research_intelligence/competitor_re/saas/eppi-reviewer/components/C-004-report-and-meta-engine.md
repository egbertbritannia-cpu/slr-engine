# C-004 CrossTab Report, Meta-Analysis & Visualiser Engine

## Purpose
Generates Frequency, CrossTab, Configurable Excel, conceptual relationship, R meta-analysis, and `EPPI-Mapper` / `EPPI Visualiser` outputs from hierarchical coding data. `[doc SRC-003]`, `[doc SRC-004]`

## Behavior
- Reuses the single hierarchical Coding Tool taxonomy for screening counts, RoB tables, thematic maps, and quantitative outcome synthesis without re-importing into separate tools. `[doc SRC-003]`, `[doc SRC-011]`
- Since V6.18.1.0, `EPPI Visualiser` and API reporting endpoints apply server-side rate limiting for stability. `[doc SRC-004]`

## Used By
- `S-007`, `S-008`

## Not tested
- Exact CrossTab export latency under large multi-thousand study reviews (`Q-003`).
