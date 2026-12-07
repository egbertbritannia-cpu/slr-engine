# FL-003 Line-by-Line PDF Coding & Outcome Extraction Flow

```
[S-002] Attach full-text PDFs (via Reference Manager / manual upload)
   v
[S-004] Open Item Details -> Line-by-line PDF text highlighting & thematic codes
   |--> Enter RoB judgments (radio-button siblings: Yes / No / Unclear)
   '-- Enter Outcome codes & numerical effect sizes
```
Source: `[doc SRC-003]`, `[doc SRC-004]`.

## Step Details
1. All data edits transmit quasi-real-time to central SQL Server (`[doc SRC-002]`).
2. Line-by-line PDF coding links exact text excerpts to qualitative themes (`[doc SRC-003]`).
3. Quantitative reviews enter structured `Outcome Codes` and effect sizes directly inside the same interface (`[doc SRC-003]`, `[doc SRC-011]`).

## Not tested
- Offline Coding App conflict merge when reconnecting (`Q-001`).
