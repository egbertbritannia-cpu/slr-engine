# S-005 Conflict Resolution & Continuous QC Queue

Adjudication workspace surfaced when reviewer responses fail `agreement_level` or when items are routed to QC (`enable_qc`, `enable_continuous_qc`, `qc_select_response`) (`[doc SRC-005]`).

## Visible Controls
- Conflict/Disagreement filter (`POST /levels/{lid}/form-status` + Datarama `disagreements` & `consensus_filter`) `[doc SRC-005]`
- Reviewer response comparison & final resolver (`disagreement_result`, `bypass_final_reviewer`) `[doc SRC-005]`
- Audit flag indicator (`audited` boolean in `DataramaRequest`) `[doc SRC-005]`

## Uses Components
- `C-002`

## Not tested
- Side-by-side diff UI for multi-select checkbox conflicts (`Q-001`).
