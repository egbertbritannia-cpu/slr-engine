# Fix Plan & User Pain Synthesis: Parsifal (Web Flow)

Sample: `37` verbatim rows across `2` public sources (`35` real user issues on `github.com/vitorfs/parsifal/issues` from 2018–2026 + `2` quotes from Harrison et al. 2020 *BMC Med Res Methodol*) (`[doc SRC-009]`, `[doc SRC-010]`, `[doc SRC-011]`).

## What users hate
1. **Hosted server crashes (`HTTP 500`) & login lockouts** (`9` bugs/crashes + `2` login issues across `github-issues`): `"Hello Parsifal Support Team, I am experiencing an HTTP 500 Internal Server Error when trying to log in to Parsifal."` (`https://github.com/vitorfs/parsifal/issues/165`); `"Erro 500... Não posso perder toda a minha pesquisa."` (`https://github.com/vitorfs/parsifal/issues/137`).
2. **Data extraction crashes, duplicate-row corruption & validation paradoxes** (`8` issues): `"The affected study's row in the Articles sheet (A114) still shows Error: get() returned more than one DataExtraction -- it returned 2!."` (`https://github.com/vitorfs/parsifal/issues/162`); `"Deleting one question deletes all data on: Conducting. 5. Data Extraction."` (`https://github.com/vitorfs/parsifal/issues/133`); `"it is not possible to do the 'Data Extraction' unless you do a 'Quality Assessment' first."` (`https://github.com/vitorfs/parsifal/issues/129`).
3. **Import/export & Scopus/ScienceDirect breakage** (`5` dedup/import + `8` integration requests): `"Science@Direct search doesn't work"` (`https://github.com/vitorfs/parsifal/issues/54`); `"All articles that I have imported to Parsifal have the 'Bibtex Key' column totally blank."` (`https://github.com/vitorfs/parsifal/issues/127`).

## What is missing
1. **Filtered & BibTeX exports** (`github-issues`): `"Add the option to export to bibtex."` (`https://github.com/vitorfs/parsifal/issues/98`); `"I would like to export only the accepted subset"` (`https://github.com/vitorfs/parsifal/issues/97`).
2. **Full-text retrieval stage & PDF workflow** (`github-issues`): `"Add 'text retrieval' stage between Study Selection and Quality Assessment"` (`https://github.com/vitorfs/parsifal/issues/159`).
3. **Independent blind multi-reviewer screening & priority ranking** (`github-issues` + `Harrison 2020`): `"Multiple reviewers setting study status independently"` (`https://github.com/vitorfs/parsifal/issues/95`); `"another suggestion is to have a reading priority option within the article selection."` (`https://github.com/vitorfs/parsifal/issues/138`).

## What is unsolved
- **Software engineering researchers want PICOC + typed extraction + local reliability**: Hosted `parsif.al` feels abandoned (`v2.2.1` since 2021, `#120`), suffers recurring `HTTP 500` outages (`#163`–`#165`), and lacks full-text PDF handling (`#159`), AI screening (`#138`), and blind dual review (`#95`).

## Clean-Room Takeaways for `slr-engine`
- `slr-engine` already solves Parsifal's top 4 failures (local-first = zero `HTTP 500` outages; `SCR-05` full-text PDF workflow; `SCR-04` active learning priority; `SCR-08` blind cross-check).
- High-ROI additions for `slr-engine`: typed extraction field validators (`S`), weighted QA rubric cutoff (`S`), raw BibTeX paste (`S`), and filtered `.bib` export (`S`).
