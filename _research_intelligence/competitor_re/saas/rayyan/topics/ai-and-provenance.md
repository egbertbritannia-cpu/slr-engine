# AI Architecture & Provenance: Rayyan

1. **Classical Active Learning (Free+)**: `calculate_ratings` trains a relevance model from human Include/Exclude decisions and surfaces 1-5 star predictions (`[doc SRC-001]`, `[doc SRC-005]`).
2. **ResearchPilot 5 Modes (Business/Academic+)**:
   - **AI Reviewer**: Virtual team member generating Include/Exclude votes + reasoning notes while honoring `is_blind` (`[doc SRC-003]`).
   - **AI Analyzer**: Non-binding criteria-based Include/Exclude suggestions with rationale (`[doc SRC-003]`).
   - **Chat with Your Data**: Corpus Q&A scored on a `0` to `1` relevance scale (`[doc SRC-003]`).
   - **Auto Extraction**: Extracts structured answers from PDFs/metadata, highlighting PDF spans and linking `source_excerpt` + `pages` in `/customize`, gated on human approval (`[doc SRC-003]`, `[doc SRC-005]`).
   - **Help Center Mode**: Free multilingual support assistant (`[doc SRC-003]`).
3. **Model Dispatch & Provenance Gaps**: `POST /ai_screeners` routes through `LlmBotsLoader::SUPPORTED_MODELS` (e.g. `gpt-4.1-mini` cloud models) (`[doc SRC-005]`), raising manuscript confidentiality concerns for researchers needing local/offline LLMs (`[doc SRC-015]`). Also, unlike `slr-engine`'s hard normalized-substring gate (`evidence.py`), Rayyan's API schema allows storing arbitrary `"text"` without enforcing verbatim substring match on manual edits (`[doc SRC-005]`).

## Not tested
- Prompt templates and confidence calibration thresholds inside `LlmBotsLoader` (`Q-004`).
