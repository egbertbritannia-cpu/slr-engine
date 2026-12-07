# Hidden Writes & Background Side Effects: Rayyan

1. **Direct-to-S3 Import Orphan Risk**: `GET /searches/new` issues presigned AWS S3 credentials before `POST /searches` commits metadata; failed client step 3 can leave unindexed files in S3 (`[doc SRC-005]`).
2. **Pre-populated Default Keywords on New Reviews**: PMC usability testing noted Rayyan inserts default Include/Exclude keywords into new reviews, distorting early workbench highlights until manually deleted (`[doc SRC-009]`).
3. **Flip-Toggle `POST /blind` Race Condition**: Calling `/blind` toggles the boolean server-side rather than setting an explicit target state, risking silent unblinding if two calls overlap (`[doc SRC-005]`).
4. **Full Replacement Semantics in `answer_question`**: Writing a stage extraction answer via `/customize` replaces all existing answers for that `(article_id, stage_id, question_id)` rather than appending (`[doc SRC-005]`).

## Not tested
- Exact S3 lifecycle expiry for aborted presigned uploads (`Q-002`).
