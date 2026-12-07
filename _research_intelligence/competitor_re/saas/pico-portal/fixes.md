# Fix Plan & User Pain Synthesis: PICO Portal

Sample: `18` verbatim rows across `4` peer-reviewed PMC evaluation papers (`PMC9327594` Minion 2021, `PMC13821834` Syst Rev 2026, `PMC13732358` Res Synth Methods 2026, `PMC9746781` Cowie 2022) (`[doc SRC-012]`–`[doc SRC-015]`). Sample < 30 (`reviews.py`), providing strong qualitative + benchmark direction.

## What users hate
1. **Slow & higher-error deduplication at scale** (`2` reviews in `reviews.csv`): `"comparison of least-squares means identified that ASySD and Rayyan had the lowest error rates, followed by Deduklick, EPPI-Reviewer, and SRA Deduplicator: Focused, and then PICO Portal."` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC13732358/`, 61 min mean per dataset, 136 missed duplicates).
2. **Unintuitive onboarding, steep learning curve & hidden screening criteria** (`Minion 2021` `PMC9327594`): `"Where it stumbles is in its interface. The tool is not always intuitive to use and can be downright frustrating."`; `"Inability to see inclusion/exclusion criteria when screening individual records."` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC9327594/`). (Note: 2026 study `PMC13821834` observed improved UI intuitiveness.)
3. **Black-box priority screening reordering** (`PMC13821834` 2026): `"Reviewers using tools with prioritization features, such as PICO Portal and Rayyan, noted uncertainty regarding how the software reordered records based on relevance during screening."` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC13821834/`).

## What is missing
1. **Transparent data storage & security disclosures** (`PMC9327594`): `"No indication of where project data are stored or what systems are in place to ensure data security or back-up."` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC9327594/`).
2. **Automated PDF fetching without initial bundle or LibKey** (`PMC9327594`): `"Unless uploaded initially alongside search results, PDFs need to be pulled manually."` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC9327594/`).
3. **Self-serve `Ask AI` execution** (documented in `SRC-010`): Users must contact Support to run configured `Ask AI` queries.

## What is unsolved
- **Explainable active learning + refined non-PICO extraction + local data trust**: Even teams praising PICO Portal's dashboard and automated dedup (`PMC9327594`, `PMC13821834`) still struggle with black-box ML ordering, unrefined extraction (`"Less than refined (though still workable) data extraction process."`), and cloud storage opacity.

## Clean-Room Takeaways for `slr-engine`
- Keep `slr-engine`'s local-first Windows storage (zero cloud security opacity), self-serve Ollama queue (`worker.py`), and always-visible IC/EC criteria.
- Adopt PICO color-coded abstract highlights (`S`), `Auto Advance` + keyboard hotkeys (`S`), explainable active-learning recall/rank indicators (`S`–`M`), and repeating Outcome tabs (`M`).
