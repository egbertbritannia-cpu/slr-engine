# Fix Plan & User Pain Synthesis: CADIMA

Sample: `11` verbatim items from `1` peer-reviewed evaluation source class (`4` distinct peer-reviewed papers: Kohl et al. 2018, Harrison et al. 2020, Cowie et al. 2022, Syst Rev 2026) — zero B2B G2/Capterra/Trustpilot/Reddit listings found for CADIMA. Because sample < 30 (`reviews.py`), findings indicate directional evidence rather than statistical ranking (`[doc SRC-006]`, `[doc SRC-008]`, `[doc SRC-009]`, `[doc SRC-010]`).

## What users hate
1. **Rigid team membership locked across screening stages** (`2` reviews across `1` source class): `"although the linear structure of the application has so far precluded adjustments to review team membership between screening stages."` (`https://link.springer.com/article/10.1186/s13750-018-0115-5`)
2. **Missing custom screening labels beyond binary Include/Exclude** (`1` review): `"In particular, CADIMA did not have many of the screening features that were considered very important by the systematic reviewers we consulted, such as, allowing users to add additional labels and categories other than simply include and exclude."` (`https://link.springer.com/article/10.1186/s12874-020-0897-3`)
3. **Lack of automated duplicate removal in earlier builds & RIS-only friction** (`1` review in `reviews.csv` + `SRC-002`): `"Duplicates are detectable within CADIMA, but cannot be automatically removed in the current version."` (`https://link.springer.com/article/10.1186/s13750-018-0115-5`) — later addressed in v3.0 (`[doc SRC-001]`), though RIS `.txt`-only import persists (`[doc SRC-002]`).

## What is missing
1. **AI-aided title/abstract screening & prioritization** (`1` review): `"CADIMA and LitReview were excluded because they did not support AI-aided title and abstract screening during the study period."` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC13821834/`)
2. **Built-in literature search and quantitative meta-analysis** (`1` review): `"excluding built-in searching and quantitative synthesis."` (`https://link.springer.com/article/10.1186/s13750-018-0115-5`)

## What is unsolved
- **Interdisciplinary screening agility + local/offline workflows**: Users praised `"The ability to export files and work offline easily with CADIMA"` (`https://link.springer.com/article/10.1186/s13750-018-0115-5`) and full-text PDF screening (`https://link.springer.com/article/10.1186/s12874-020-0897-3`), yet CADIMA's rigid stage-locked teams and lack of AI prioritization leave rapid/living reviews underserved.

## Clean-Room Takeaways for `slr-engine`
- Keep `slr-engine`'s local-first offline execution + Ollama AI active learning (`active_learning.py`) + multi-format ingestion (`source_adapters.py`).
- Add `.xlsx` offline extraction round-trip (`S`–`M`), `1:N` article-to-study support (`M`), and `.docx`/`.xlsx` PRISMA/audit exports (`S`).
