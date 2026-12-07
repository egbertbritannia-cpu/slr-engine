# Rules — Search, Literature Matrix & Corpus Hygiene (`scispace`)

### R-001: Natural-language search over 280M+ indexed papers
- **Given**: A user queries Discovery (`S-001`), Literature Review (`S-002`), or `Search API` `[doc SRC-004]` `[doc SRC-008]`.
- **When**: The query executes against SciSpace's `280M+` index `[doc SRC-004]` `[doc SRC-008]`.
- **Then**: SciSpace ranks top matching papers with titles, abstracts, DOIs, and available OA PDF links (`100` max per Search API call) `[doc SRC-008]`.

### R-002: Semantic breadth causes false-positive drift on niche topics
- **Given**: A researcher submits a specialized or narrow domain query (`S-002`) `[doc SRC-016]`.
- **When**: SciSpace ranks candidates without strict Boolean constraints `[doc SRC-016]`.
- **Then**: Broad/irrelevant papers enter top slots and summaries can drift from paper content (`6975c8d3...`) `[doc SRC-016]`.

### R-003: Literature Matrix auto-extracts structured columns per paper
- **Given**: A candidate table exists in `S-002` `[doc SRC-004]`.
- **When**: The user enables default or custom extraction columns (`C-002`) `[doc SRC-004]` `[doc SRC-013]`.
- **Then**: SciSpace populates tabular insights, methods, and statistics per paper, though trustpilot users report fabricated/mismatched statistics on fact-check (`68f6d37c...`) `[doc SRC-016]`.

### R-004: SLR workflow structures PICO/PICOS before query mapping
- **Given**: A user opens `S-004` (`Systematic Literature Review`) `[doc SRC-003]`.
- **When**: A new review is initialized `[doc SRC-003]`.
- **Then**: SciSpace guides PICO/PICOS framing, maps queries across Scholar/PubMed/arXiv, and structures downstream screening, RoB, and PRISMA counts `[doc SRC-003]` `[inf] Q-003`.

### R-005: Multi-database query translation targets Scholar, PubMed & arXiv
- **Given**: PICO criteria are defined in `S-004` `[doc SRC-003]`.
- **When**: The query mapper generates search expressions `[doc SRC-003]`.
- **Then**: SciSpace formats searches tailored to Google Scholar, PubMed, and arXiv alongside its internal `280M+` index `[doc SRC-003]`.

### R-006: Retracted articles lack automated exclusion or warning flags
- **Given**: A user runs a search or literature overview referencing a retracted study `[doc SRC-012]`.
- **When**: SciSpace synthesizes topic overviews or answers direct retraction-status prompts `[doc SRC-012]`.
- **Then**: In `PMC13134821`, SciSpace failed to produce a single `5/5` correct response set across 15 Retraction Watch articles and omitted retraction warnings in `>40%` of overviews `[doc SRC-012]`.
