# Fixes & Competitive Takeaways: Laser AI

> **Sample honesty note**: Public consumer review sites yielded `0` reviews on Trustpilot (`trustpilot.com/review/laser.ai`), while Capterra/G2 storefront review pages were gated behind interactive Cloudflare security challenges (left untouched per L4 policy). `reviews.csv` therefore holds `3` verbatim peer-reviewed comparative/validation paper excerpts (`peer-reviewed-paper`, `reviews.py` exit `0`, thin single-source sample). Pain points below combine `feedback.md` with documented platform friction in `findings.md` (`B-001`..`B-007`).

## What users hate
1. **Manual data extraction & cross-tool interoperability bottleneck (thin)** — `2` reviews across `1` source (`peer-reviewed-paper`): *"Yet filling these repositories with data extractions has remained a manual process and connecting the various tools together in one interoperable workflow remains challenging."* (`https://europepmc.org/article/PMC/PMC12004489`); *"Dual manual data extraction is a critical but labor-intensive and error prone step in the systematic review process."* (`https://doi.org/10.17605/osf.io/x6tsa`).
2. **RIS-only bibliographic ingestion & irreversible automation locks** (`B-001`, `B-002` — documented in official KB `SRC-016`, `SRC-020`): Only `.ris`/`.txt`-RIS imports are accepted, and automated task distribution cannot be disabled once activated.
3. **Enterprise-only pricing floor ($3,000/project or $3,000/user/year)** (`B-006` — `SRC-027`): Prohibitive for individual researchers, students, and unfunded academic labs.

## What is missing
- **Native BibTeX / CSV / direct OpenAlex & PubMed search inside reference importer**: Documented gap (`B-001`, `SRC-016`).
- **Independent multi-domain LLM extraction accuracy benchmarks**: Highlighted by `https://doi.org/10.17605/osf.io/x6tsa` (*"evidence on its accuracy remains limited"*).
- **Local/offline execution & zero-cost academic access**: Cloud-only subscription model (`BR-001`, `B-006`).

## What is unsolved
- **Interoperable end-to-end extraction-to-repository pipelines without manual re-entry**: Cited in `https://europepmc.org/article/PMC/PMC12004489` alongside manual PDF fetching across paywalled publisher portals (`B-004`, `BR-006`).

## Top Clean-Room Takeaways for `slr-engine`
1. **Adopt 4-tier SuperDeduper confidence bucketing (`F-004`, `R-003`)** in `src/slr_engine/workflows/search/dedup.py` (size `M`).
2. **Adopt promptless Screening Decision Logic decomposition (`F-006`, `R-007`)** in `protocol.py` + `screening/automation.py` (size `M`).
3. **Adopt relational arm/outcome/timepoint extraction subsections + AI acceptance-rate calibration (`F-014`, `F-018`)** in `extraction.py` / `SCR-07` (size `L`).
4. **Preserve `slr-engine`'s free local-first execution, multi-format ingestion (OpenAlex/S2/RIS/BibTeX/CSV), and SHA-256 anti-HARKing locks** as decisive advantages over `$3,000/yr` cloud SaaS.
