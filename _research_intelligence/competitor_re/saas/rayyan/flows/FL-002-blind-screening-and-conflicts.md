# FL-002 Blinded Screening & Majority-Rule Adjudication Flow

```
[S-001] Set is_blind = true (POST /reviews/{id}/blind)
   v
[S-004] Reviewers screen independently (web / mobile / hotkeys / bulk)
   |--> POST /customize {article_id, plan:{included: 1|0|-1, __EXR__reason: 1}}
   |--> Optional: POST /calculate_ratings -> re-sort by relevance stars
   v
[S-004/S-005] Turn blind off -> Conflict facet shows "Maybe" & disagreed articles
   |--> Standard: Discussion & manual vote change
   '-- Advanced+: Majority rule conflict resolution resolves 3+ reviewer splits
```
Source: `[doc SRC-001]`, `[doc SRC-005]`, `[doc SRC-014]`.

## Step Details
1. `is_blind` hides peers' `included`, `__EXR__`, and custom label tags during independent screening (`[doc SRC-005]`).
2. `set_blind` is non-atomic on the wire (`POST /blind` toggles boolean), creating a race condition if two admins toggle simultaneously (`[doc SRC-005]`).
3. Advanced plan introduces automated Majority Rule resolution for multi-reviewer panels (`[doc SRC-001]`).

## Not tested
- Exact conflict tie-breaker when 2 reviewers disagree 1-vs-1 under Majority Rule (`Q-003`).
