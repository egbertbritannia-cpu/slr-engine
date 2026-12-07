# C-003 ML Priority & Line-by-Line PDF Coding Panel

## Purpose
Combines line-by-line PDF highlight coding with Priority Screening active learning, custom ML Classifiers, and LLM automated coding evaluation. `[doc SRC-003]`..`[doc SRC-005]`

## Behavior
- Saves every coded item change quasi-real-time to central SQL Server with connection-drop warning banners in the footer. `[doc SRC-002]`
- Supports statistical `Stopping Criteria` alongside `Priority Screening` and `Evaluate LLM` accuracy checks across newly added frontier and open-weights models (`GPT 5.6 terra/luna`, `Claude Fable 5`, `Claude Haiku 4.5`, `Llama 3.3`). `[doc SRC-003]`..`[doc SRC-005]`

## Used By
- `S-004`, `S-006`

## Not tested
- Exact active-learning retraining frequency during Priority Screening (`Q-004`).
