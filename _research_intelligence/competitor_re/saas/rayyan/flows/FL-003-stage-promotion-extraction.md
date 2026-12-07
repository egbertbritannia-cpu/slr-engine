# FL-003 Multi-Stage Promotion, PDF Attachment & Extraction Flow

```
[S-006] POST /reviews/{id}/stages {name, phase:"extraction", type:"included"}
   |--> POST /stages/{stage_id}/import {extra:{mode:"included"}}
   |--> POST /my_library/import {review_id, article_id, file:{key, size, metadata_signature}}
   |--> POST /stages/{stage_id}/questions (define extraction schema)
   v
[S-006] Reviewer or ResearchPilot Auto Extraction populates JSON answers + excerpts
   '-- POST /customize {scope:"__SYSTEM__STAGE__{sid}__QUESTION__{qid}", plan:{included: "[{text, source_excerpt, pages}]"}}
```
Source: `[doc SRC-003]`, `[doc SRC-005]`.

## Step Details
1. Articles included at T&A are promoted into an explicit `Stage` rather than automatically flowing to a single hardcoded full-text bucket (`[doc SRC-005]`).
2. PDFs attach via My Library SHA/signature metadata (`metadata_signature`) (`[doc SRC-005]`).
3. ResearchPilot Auto Extraction highlights PDF spans and writes candidate answers requiring human approval before finalization (`[doc SRC-003]`).

## Not tested
- Whether updating a question definition retroactively migrates existing JSON answer keys (`Q-003`).
