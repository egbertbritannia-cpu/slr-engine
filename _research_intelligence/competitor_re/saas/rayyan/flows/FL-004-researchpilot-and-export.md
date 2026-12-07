# FL-004 ResearchPilot AI Screening & Export Flow

```
[S-005] Admin defines Criteria (POST /reviews/{id}/criteria)
   |--> AI Reviewer: POST /ai_screeners {extra, ai_model_name} (conforms to is_blind)
   |--> AI Analyzer: On-demand justification cards (human accepts/deletes)
   |--> Chat with Data: Filter subset + relevance threshold (0..1) Q&A
   v
[S-008] Export bundle: GET /reviews/{id}/export.{csv|ris|bib|enw}?include_decisions=1&all_decisions=1&include_questions=1
   '-- Essential+: Generate PRISMA flow diagram
```
Source: `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`.

## Step Details
1. Structured `Criteria` records feed ResearchPilot AI Reviewer and AI Analyzer prompts (`[doc SRC-003]`, `[doc SRC-005]`).
2. Note: `include_exclusion_reasons_col` requires `all_decisions=1` in `ExportFilters` (`[doc SRC-005]`).
3. Community R users reported archived reviews (`409` status) block `set_blind` and mutations until unarchived (`[doc SRC-008]`, `[doc SRC-005]`).

## Not tested
- Rate-limit headers and async polling cadence for long `ai_screeners` runs (`Q-004`).
