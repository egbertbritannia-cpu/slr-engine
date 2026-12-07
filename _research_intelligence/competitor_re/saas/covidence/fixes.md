# User Pain Points & Clean-Room Fix Plan: Covidence

Grounded in `feedback.md` (`109` verbatim public reviews across `reddit` and `peer-reviewed-paper`, `reviews.py` exit `0`).

## What users hate
1. **Prohibitive out-of-pocket pricing & strict 500-record trial cap** (`9` reviews, `2` sources: `reddit`, `peer-reviewed-paper`):
   - "I used to pay covidence but it's very expensive." — [reddit](https://www.reddit.com/r/PhdProductivity/comments/1un78t8/systematic_review_and_meta_analysis/p9yac4c/)
   - "Several free text comments from the respondents mentioned the cost of using Covidence – “so expensive”, “I wouldn’t be able to choose to use this tool, since there is a cost”..." — [peer-reviewed-paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC6958795/)
2. **Rigid "frankenstack" workflow & tool-switching friction** (`23` PRISMA/export + `15` extraction schema reviews):
   - "covidence for screening plus zotero plus R is the standard frankenstack, nothing covers the whole pipeline well... the tool switching is where errors creep in" — [reddit](https://www.reddit.com/r/PhdProductivity/comments/1un78t8/systematic_review_and_meta_analysis/p0ndlyf/)
   - "My research partner... have already reset all the data in Covidence and we have hit rock bottom again." — [reddit](https://www.reddit.com/r/medschool/comments/1ux6f6y/help_what_to_do_my_research_partner_decided_to_do/)
3. **Tedious manual T&A screening & missing native keyboard shortcuts** (`15` reviews, `reddit`):
   - "Covidence keyboard shortcuts — Sharing this in case it's helpful for someone. Created a tampermonkey script that lets you use your keyboard to screen references in Covidence." — [reddit](https://www.reddit.com/r/research/comments/1tq05dm/covidence_keyboard_shortcuts/)
   - "You still need to manually check every title and abstract." — [reddit](https://www.reddit.com/r/research/comments/1sah95e/what_is_the_best_way_to_search_in_titles_and/odvppmo/)
4. **Full-text PDF handling & missing help/subtitles** (`13` PDF reviews, `2` sources):
   - "- Full-text review: Still mostly manual." — [reddit](https://www.reddit.com/r/PhdProductivity/comments/1nqaes7/i_did_a_systematic_review_im_looking_for_a_faster/o8qfu6z/)
   - "...no clear help function ...videos in help section didn’t have subtitles ...difficult to use if no volume/in office" — [peer-reviewed-paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC6958795/)

## What is missing
1. **Local-first / offline execution & local LLM privacy** (`2` explainable AI/Ollama reviews + `1` local-first review):
   - "While platforms like Covidence and Rayyan are powerful, the constant push toward expensive cloud subscriptions and uploading proprietary/sensitive data to external servers always bugged me." — [reddit](https://www.reddit.com/r/PhdProductivity/comments/1uhimgu/i_got_tired_of_expensive_cloud_subscriptions_for/)
   - "Ollama running locally is definitely the safest approach if you're concerned about data privacy." — [reddit](https://www.reddit.com/r/LLM/comments/1miia7y/question_re_ethical_concerns_associated_with/n74meyf/)
2. **Native keyboard-driven rapid triage & integrated Zotero/R statistical pipeline** (`47` integration reviews):
   - "...export RIS/BibTeX/CSV -> import into Zotero (for deduplication) -> export -> import into Rayyan (for screening) -> export -> import into Covidence (for data extraction). It works, but it’s clunky..." — [reddit](https://www.reddit.com/r/PhdProductivity/comments/1nqaes7/i_did_a_systematic_review_im_looking_for_a_faster/nga95tv/)
3. **Exportable voting history & pre-resolution conflict logs** (`[doc SRC-015]`).

## What is unsolved
1. **Eliminating the Zotero -> Rayyan -> Covidence -> RevMan/R frankenstack** without sacrificing Cochrane-grade auditability (`[reddit](https://www.reddit.com/r/PhdProductivity/comments/1un78t8/systematic_review_and_meta_analysis/p0ndlyf/)`).
2. **Preventing accidental mid-review resets** while allowing controlled protocol amendments (`[reddit](https://www.reddit.com/r/medschool/comments/1ux6f6y/help_what_to_do_my_research_partner_decided_to_do/)`).

## Clean-room takeaways for `slr-engine`
- Keep `slr-engine` local-first, zero-cost, and immutable-history (`protocol_versions` SHA-256 + append-only `screening_decisions`), directly solving Covidence's $339/yr paywall and accidental reset hazard.
- Adopt **studification** (merging multiple references into one canonical Study + un-merge), **reversible AI pre-screen quarantine**, **Extraction 2 live template versioning**, and **native keyboard shortcuts** in `SCR-04`.
