# FL-002 Multi-Level Screening, AI Re-Rank & Continuous QC Flow

```
[S-004] Level 1 Queue (AI Re-Rank + Smart PICO/AE highlights)
   |-- Human reviewer submits ResponseSet (include / exclude / draft)
   |-- Optional: AI double-checks exclusions (ai_suggestions) OR DAISY auto-submits
   v
[S-005] LevelSettings check (users_to_process, agreement_level, enable_continuous_qc)
   |-- Disagreement -> Conflict queue (disagreement_result)
   '-- Agreed Include -> Promoted to next Level (Full-Text / Extraction)
```
Source: `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`.

## Step Details
1. Each Level independently sets reviewer count (`users_to_process`), agreement threshold (`agreement_level`), and continuous QC sampling (`enable_continuous_qc`) (`[doc SRC-005]`).
2. `enable_rerank` continuously reorders unscreened references based on incoming reviewer decisions (`[doc SRC-003]`, `[doc SRC-005]`).

## Not tested
- Exact conflict routing state transitions when `bypass_final_reviewer=true` (`Q-001`).
