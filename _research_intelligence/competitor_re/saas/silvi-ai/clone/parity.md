# Parity Acceptance Tests: Silvi AI

| Rule | Acceptance check | Evidence |
|---|---|---|
| R-003 | Selecting multiple records displays their abstracts simultaneously with highlighted keywords before bulk Include/Exclude. | [doc SRC-007], [doc SRC-014] |
| R-004, R-006 | AI screening accepts natural-language exclusion criteria prompts with minimal seeds (`>=1` each) and stores predictions separately until human approval. | [doc SRC-008], [doc SRC-014] |
| R-010 | Clicking an AI-extracted evidence value jumps to the exact source page/highlighted passage before human `Approve`. | [doc SRC-010] |
| R-011 | Critical appraisal computes `RoB2` / `AMSTAR2` / `NOS` domain judgements with grounded rationale. | [doc SRC-012] |
