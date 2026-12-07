# FL-004 CrossTab, R Meta-Analysis & EPPI Visualiser Flow

```
[S-007] Generate Frequency / CrossTab / Configurable Excel Reports
   |--> Run built-in R Meta-Analysis on Outcome Codes
   |--> Render conceptual relationship diagram from PDF coding
   '-- [S-008] Export to EPPI-Mapper (Evidence Gap Map) or rate-limited EPPI Visualiser
```
Source: `[doc SRC-003]`, `[doc SRC-004]`, `[doc SRC-008]`, `[doc SRC-011]`.

## Step Details
1. Unlike Covidence/Rayyan (which force export to RevMan/R), EPPI-Reviewer provides native R meta-analysis inside the same login (`[doc SRC-003]`, `[doc SRC-011]`).
2. External public sharing runs through `EPPI-Mapper` (Evidence Gap Maps) and rate-limited `EPPI Visualiser` (`[doc SRC-004]`, `[doc SRC-008]`).

## Not tested
- Export format validation between ER6 and standalone `EPPI-Mapper` (`Q-003`).
