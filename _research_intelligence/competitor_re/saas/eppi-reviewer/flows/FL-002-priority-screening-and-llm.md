# FL-002 Priority Screening, Stopping Criteria & LLM Evaluation Flow

```
[S-003] Create Include/Exclude Radio-button Screening Tool (V6.18.1.0)
   |--> Optional: Train Priority Screening + monitor Stopping Criteria
   |--> Optional: Run Automated LLM coding (GPT 5.6 / Claude / Llama 3.3) + Evaluate LLM
   v
[S-004/S-005] Work Distribution Wizard -> Double Coding -> Comparison & Reconciliation
```
Source: `[doc SRC-003]`..`[doc SRC-005]`.

## Step Details
1. Radio-button codes (`V6.18.1.0`) finally enforce mutual exclusivity on Include vs Exclude codes without relying on reviewer discipline (`[doc SRC-004]`).
2. `Priority Screening` pairs active learning with `Stopping Criteria` and `Check Screening` to audit potentially missed includes (`[doc SRC-003]`).
3. `Evaluate LLM` (`V6.18.0.0`) lets teams benchmark LLM automated coding before scaling (`[doc SRC-005]`).

## Not tested
- Whether LLM automated coding respects radio-button mutual exclusivity natively (`Q-004`).
