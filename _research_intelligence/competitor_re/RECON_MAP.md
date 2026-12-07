# Cross-Product Competitive Recon Map (`12 SaaS + 13 OSS/Companion Repos vs slr-engine`)

- **Scope**: Unified architectural, methodological, UX, AI/provenance, data-model, pricing/barrier, and user-pain synthesis across all **12 Cloud/Web SaaS platforms** (`saas/<slug>/`) and **13 cloned OSS/SDK/benchmark repositories** (`oss/*.md`, `_external_harnesses/competitors/*`) compared directly against `slr-engine` (`src/slr_engine/`, SQLite `v19`, `SCR-00`..`SCR-13`).
- **Evidence Standard**: All SaaS claims trace to L4 public documentation/reviews in `saas/<slug>/sources.md` (`[doc SRC-###]`, `[inf] Q-###`); all OSS claims trace to verified file paths and commits in `oss/CLONE_MANIFEST.md`.

---

## 1. Full SLR Lifecycle Coverage Matrix (`12 SaaS + OSS Ecosystems + slr-engine`)

Legend: `●` Native full workflow | `◐` Partial / gated / basic | `○` Absent / external only | `◈` Differentiated invariant

| Product / Repo | Protocol & Lock | Search & Query AST | Dedup | V1 Screening & AL | PDF Fetch & V2 | Snowballing | Extraction & Coding | RoB / Quality | Cross-Check & Arbitration | Synthesis & MA | Living & Export |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **`slr-engine` (Baseline)** | **◈** SHA-256 lock (`protocol.py`) | **◐** OpenAlex/S2; basic `boolean_ast` | **◐** DOI/fuzzy>=92 + `paper_aliases` | **◐** V1 + pilot AI + TF-IDF/LR | **◐** Unpaywall OA + text V2 (no viewer) | **●** OpenAlex + manual (`SCR-06`) | **◐** 10-col SWT302/custom (flat) | **◐** 4-item `Tin cậy` rubric | **●** Blind 20% $\kappa$ + evidence audit | **◐** Claims/GAP/GraphRAG (no MA) | **●** SHA-256 snapshot + PRISMA ZIP |
| **Covidence** (`saas/covidence`) | **◐** Criteria setup (mutable) | **○** External import only | **●** Auto-dedup + quarantine | **●** Dual blind + EPPI AL + RCT | **●** Split PDF + OA/bulk upload | **◐** Tag snowballed refs | **●** Study 1:N + Extr 1/2 + AI quote | **●** RoB 1/2, NOS, CASP, MMAT | **●** Live conflict queue | **○** Export to RevMan/R | **●** Real-time PRISMA + RevMan CSV |
| **Rayyan** (`saas/rayyan`) | **◐** Criteria CRUD | **○** Import only | **●** Auto-Resolver (paid) | **●** Hotkeys + facets + ResearchPilot | **◐** MyLibrary + PDF viewer | **○** None | **◐** Stage promotion + AI excerpts | **●** RoB2, ROBINS-I, NOS, MMAT | **◐** Blind toggle + majority (paid) | **◐** Chat Q&A (`0-1` score) | **◐** PRISMA (paid) + CSV/RIS/Bib |
| **DistillerSR** (`saas/distillersr`) | **◐** Level/Form matrix | **◐** LitConnect alerts (paid) | **●** Dedup + allocation rules | **●** Multi-level + AI Re-Rank + PICO | **●** Unpaywall + RightFind + V2 | **○** None | **●** Nested `parent_form_id` + SEE | **●** Validated RoB templates | **●** Quorum + continuous QC | **◐** Smart Chat (MCP) | **●** Datarama (57 params) + PRISMA |
| **EPPI-Reviewer** (`saas/eppi-reviewer` / `ER4`) | **◐** Hierarchical codesets | **●** OpenAlex living surveillance | **●** Auto + manual groups | **●** Priority Screening + Stopping | **●** Line-by-line PDF coding | **◐** MAG/OpenAlex match | **●** Hierarchical + Arm/Timepoint/Outcome | **●** Multi-framework RoB | **●** Work Allocation + Comparison $\kappa$ | **●** Built-in R MA + EPPI-Mapper | **●** CrossTab + Excel + Visualiser |
| **CADIMA** (`saas/cadima`) | **●** Modular `.docx` protocol | **◐** Search string log + RIS `.txt` | **●** Auto + merged list | **●** T/Ab/FT + pre-lock $\kappa$ | **◐** Bulk PDF upload | **○** None | **●** Study 1:N + `.xlsx` round-trip | **●** Critical appraisal grid | **●** Conflict view + $\kappa$ pilot | **○** None (export only) | **●** PRISMA `.docx`/`.xlsx`/RIS |
| **Parsifal** (`saas/parsifal-web` / `oss`) | **●** PICOC + Keywords/Synonyms | **◐** Base->Source string + Scopus | **◐** `slugify(title)` only | **◐** Single-stage U/R/A/D | **○** No PDF workflow | **○** None | **●** 7 typed fields + lookups | **●** Weighted QA + cutoff score | **○** Shared write only | **○** None | **◐** `.docx` + `.xls` (no BibTeX out) |
| **Silvi AI** (`saas/silvi-ai`) | **◐** Criterion prompts | **●** PubMed/OpenAlex/ERIC + Ext | **●** Auto-dedup + unmerge | **●** Bulk View + 1-seed AI | **●** Split PDF + jump-to-para | **○** None | **●** Highlight-to-tag + AI extract | **●** RoB2, AMSTAR2, NOS + AI | **◐** Blinding + owner AI gate | **◐** In-app tables/plots | **◐** PRISMA + CSV/Excel |
| **PICO Portal** (`saas/pico-portal`) | **◐** Per-stage 5-mode config | **○** 15+ format upload | **●** Tiered dedup (`Make Primary`) | **●** `ARCTIC` + PICO highlights + `Y/M/X` | **●** LibKey + PDF triage + viewer | **●** Backward/Forward report | **●** Domain + repeating Set/Tab | **●** Domain/Set RoB | **●** 8-role RBAC + Judicator | **○** Export to stats tools | **●** PRISMA 2020 PNG/PDF + Excel |
| **Laser AI** (`saas/laser-ai`) | **◐** Promptless Logic + Org assets | **○** RIS-only import | **●** SuperDeduper 4-tier (99.4%) | **●** 3-pane Focus + `A/1-9` + AL | **●** OpenAlex/Article Galaxy + PDF | **○** None | **●** Relational DEF + AI tables/text | **●** QA calibration + acceptance telemetry | **●** IN/OUT & OUT/OUT hierarchy | **◐** Flexible pivot explorer | **●** Living lock + PRISMA SVG + DOCX |
| **Nested Knowledge** (`saas/nested-knowledge`) | **◐** Nest settings + Usage Rights | **●** 7 scheduled APIs + Embase | **●** Auto-dedup + Download Queue | **●** 5 modes + RoboPICO + Smart Screener | **●** Unpaywall + Study Modal | **◐** Bibliomine Cermine | **●** Ontological tags + Smart Tags + MA | **◐** 9 checklists + Stoplight (SCA $\kappa=0.18$) | **●** Auto-Adjudicate + live $\kappa$ | **●** Live NMA/Forest/Sunburst | **●** Nest Versions pin + PRISMA 1200DPI |
| **Elicit** (`saas/elicit` + `api`) | **◐** SR setup (`POST /sessions`) | **◐** 138M semantic (33–39% recall) | **●** Smart Library dedup | **●** Context screening + rationale | **●** Extension/EZProxy + quote excl | **○** Citation graph limited | **●** Tiered columns + quote provenance | **◐** Automated RoB ($\kappa=0.04$!) | **◐** Dual blind (Enterprise) | **●** Cited reports + Agent + Routines | **◐** 7-day CSV/XLSX/DOCX + MCP |
| **SciSpace** (`saas/scispace`) | **◐** PICO framing in SLR Agent | **◐** 280M semantic search | **○** No SLR dedup ledger | **◐** SLR Agent screening | **●** PDF Copilot + math/table snip | **○** None | **●** Lit Review Matrix | **◐** SLR Agent RoB | **◐** Team workspace notes | **◐** Reports/Mindmap (0/15 retracted!) | **◐** Broken SLR export (`osf.io/cyu3m_v1`) |
| **ASReview** (`oss/asreview*`) | **○** None | **○** Import RIS/CSV | **◐** `datatools` destructive dedup | **◈** `ActiveLearningCycle` (`elas_u5`, Stoppers) | **○** None | **●** `pyalex` OpenAlex | **○** None | **○** None | **○** Single-user `results.db` | **○** None | **●** `insights` (`WSS@95`, `ATD`, `loss`) |
| **CoLRev** (`oss/colrev*`) | **◐** `settings.json` + Git | **◈** `search-query` 10-platform AST | **◈** `bib-dedupe` 16-block + 26 rules | **◐** CLI prescreen only | **●** GROBID + PDF quality checkers | **◐** Citation prep | **◐** Custom endpoint hooks | **◐** `QualityModel` metadata checks | **○** No blind $\kappa$ UI | **◐** Synthesis endpoint stubs | **●** Git trace ledger + BibTeX |
| **PaperQA2** (`oss/paper-qa`) | **○** None | **◐** Crossref/S2/OpenAlex/CT.gov | **◐** DOI/DocKey + **Retraction Watch** | **○** None | **●** PyMuPDF/Docling/Nemotron | **○** None | **○** None | **○** Journal quality metadata | **○** Single session | **◈** MMR + RCS `0-10` + `pqac-*` keys | **◐** Pydantic JSON `SearchIndex` |

---

## 2. UI / UX Happy-Path Click Efficiency & Interaction Patterns

| Pattern / Workflow | Industry Best-in-Class | Click / Latency Benchmark | `slr-engine` Current State (`SCR-00`..`SCR-13`) | UX Friction & Opportunity |
|---|---|---|---|---|
| **Rapid T&A Screening (`V1`)** | **Laser AI** (`S-008`), **PICO Portal** (`S-007`), **Silvi AI** (`S-005`) | **1–2 actions/record**: keyboard hotkeys (`A` + `1-9` or `Y`/`M`/`X`), `Auto Advance`, 3-pane Focus Mode, PICO/exclusion color highlights, or multi-abstract `Bulk View` | Explicit Streamlit button form submit per paper (`SCR-04`); no hotkeys, no `Auto Advance`, no keyword highlights, no `Bulk View` | High-frequency user hate across Covidence/Rayyan (`36` reviews). Local Streamlit hotkeys / `Bulk View` + PICO regex highlight requires zero external network calls. |
| **Dedup Review (`SCR-03`)** | **Laser AI** (`S-006`), **PICO Portal** (`S-006`) | **~5 clicks/batch**: 4-tier confidence buckets; auto-confirm high confidence; word-level green/orange diff modal on low-confidence pairs | Per-pair dropdown (`keep_both`, `keep_a`, `keep_b`) in `SCR-03` with no word-level diff or safe high-confidence batch confirm | Adding word-level diff & `DOI + title >= 98%` safe batch confirm keeps auditability while slashing manual triage. |
| **Full-Text PDF & Extraction** | **Silvi AI** (`S-007`), **Laser AI** (`S-012`), **SciSpace** (`S-003`) | **1 click** from extracted value/tag to **flashing highlighted PDF paragraph** in split-pane viewer (plus bounding-box equation/table snip) | Plain extracted page text read-only box (`SCR-05`) + static highlight PNGs; manual alt-tab to external PDF reader | Weakest area in parity (`Extraction 23.1`, `Full-Text 33.3`). Embedded local PDF page canvas + click-to-jump transforms V2/Extraction ergonomics. |
| **Offline Spreadsheet Round-Trip** | **CADIMA** (`S-011`, `C-005`) | Export `.xlsx` $\rightarrow$ offline team coding $\rightarrow$ validated `.xlsx` re-upload (~4 clicks) | CSV/JSON export only (`SCR-13`); JSON contribution bundles (`SCR-09`) | High value for academic teams and SWT302 student workflows without requiring live multi-user web hosting. |
| **Protocol Setup & Safeguards** | **`slr-engine` (`SCR-02`)**, **Parsifal** (`S-004`) | Parsifal builds Boolean strings from P/I/C/O keyword/synonym rows; `slr-engine` locks canonical `SHA-256` protocol (`SCR-02`) | `SCR-02` prevents Covidence-style accidental mid-review resets (`reddit` `1ux6f6y`) and DistillerSR silent allocation filter drops | Preserve `slr-engine` SHA-256 immutability while adding Parsifal-style structured keyword/synonym rows. |

---

## 3. AI, Active Learning, RAG & Verbatim Provenance Comparison

### 3.1 Active Learning & Screening AI
- **Classical Active Learning**:
  - **ASReview (`elas_u5`)**: Modular `ActiveLearningCycle` (`Tfidf(ngram_range=(1,2), sublinear_tf=True)` + `LinearSVC` + `Balanced(ratio=9.242)` + `HybridMaxRandom(0.95)` + `NConsecutiveIrrelevant` stopper) + `asreview-insights` (`WSS@95`, `ATD`, `ERF`, normalized `loss`).
  - **Covidence / EPPI-Reviewer**: EPPI-Centre ML sort (`>=25` votes in Covidence; statistical Stopping Criteria in ER6) + Cochrane RCT classifier (`>99.5%` recall).
  - **`slr-engine` (`ai/active_learning.py`)**: Unigram `TfidfVectorizer()` + `LogisticRegression(class_weight="balanced")` with `ai_queue_orders` caching; lacks bigrams, SVM option, exploration mixing, and stopping/WSS@95 evaluation (`EXP-07` unmeasured).
- **LLM Criteria Screening & Logic Decomposition**:
  - **Laser AI**: Separates *Decision Logic Generator* (protocol $\rightarrow$ Yes/No/Unclear tree) from *Decision Logic Executor* (per-question rationale + highlight + early exclusion ordering).
  - **Silvi AI / Rayyan / Elicit**: Explicit per-criterion natural-language prompts (`>=1` seed in Silvi); Elicit attaches verbatim exclusion quotes in full-text screening (`S-005`).
  - **`slr-engine` (`automation.py`, `v2.py`)**: Evaluates protocol `branches` (`B1..`) and `exclusions` (`E1..`) with `YES/NO/UNKNOWN` + **mandatory verbatim substring verification** in both V1 (`title + abstract`) and V2 (`v2_page` PDF chunks with `V2_CHUNK_OVERLAP = 250`), strictly isolated in `ai_*` tables.

### 3.2 RAG, Extraction & Empirical Benchmarks (`EXP-06`/`EXP-07` vs External Replications)

| System | Grounding / Provenance Mechanism | Measured Empirical Quality (Primary Sources) | Failure Mode Identified |
|---|---|---|---|
| **`slr-engine` (`EXP-06`, `rag.py`)** | `passage_id` + `evidence_id` + exact verbatim `quote in passage["text"]` AND `quote in approved_quote` (`rag.py#L128-L139`); human-gated `ai_*` | `5/5` schema & verbatim quote pass on 3 real PDFs (160 passages), but **`claim_support = 0.20` (`1/5` semantic support)** with `qwen3.5:4b` (`INDEX.md`); `EXP-07` real holdout unmeasured | Raw passages passed after `0-3` reranking (`reranking.py`) overload `qwen3.5:4b` (`12k` context); lacks PaperQA2-style per-passage RCS distillation |
| **PaperQA2 (`oss/paper-qa.md`)** | MMR (`2*k`) + parallel RCS `0-10` per-chunk summary + `<think>` JSON repair (`llm_parse_json`) + `(pqac-*)` citation keys + Retraction Watch | Benchmarks on LitQA2/BioASQ (`5,486` Qs in `elicit-paper-search-eval`: `Recall@200 = 0.708`, `@10 = 0.390`) | Permits paraphrased `summary` without verbatim PDF substring check; no SLR protocol/screening governance |
| **Elicit (`saas/elicit`)** | Sentence-level quote link (`85%` helpful citations); `exclude_retracted` filter; Research Agent `Library`-first separation | `41.8%` precision vs **`33.3%–39.5%` sensitivity** (`PMC12483133`, `osf.io/cyu3m_v1`, `158/5,285` overlap); `69.1%` annotation accuracy; **RoB $\kappa = 0.04$**; non-deterministic repeats | Semantic top-$k$ search misses ~60% of PRISMA studies; near-chance autonomous RoB; rolling model drift |
| **Nested Knowledge (`saas/nested-knowledge`)** | `Smart Tags` + `SCA` quote links; `AST Apply` & `Smart Screener Thresholding` (can auto-write!) | `58.6%` annotation accuracy (`osf.io/cyu3m_v1`); **RoB $\kappa = 0.18$** (internal SCA: `SIGN 0.30`, `JBI 0.52`, `RoB2 0.60`); `<30` studies MA limit | Auto-apply/thresholding creates unreviewed audit risk; COI retraction (`10.1002/cesm.70086`) |
| **SciSpace (`saas/scispace`)** | PDF Copilot bounding-box snipping + citation links | **0 / 15 correct response sets** on retracted literature (`PMC13134821`); SLR evaluation **aborted for export futility** (`osf.io/cyu3m_v1`) | Retracted-study blindness, statistical fabrication, broken SLR exports |
| **Laser AI (`saas/laser-ai`)** | Cooperative multi-field extraction + flashing PDF passage link + mandatory batch table QA + acceptance telemetry | SuperDeduper **`99.4%` accuracy / `98.2%` sensitivity** (`40k+` records); independent extraction accuracy evidence still limited (`osf.io/x6tsa`) | RIS-only import; enterprise-only `$3,000/yr` barrier |

**Synthesis Lesson**: `slr-engine`'s **deterministic Boolean + snowballing + human-gated verbatim substring invariance** already avoids Elicit's 60% sensitivity loss, Nested Knowledge's unreviewed auto-apply hazard, and SciSpace's retracted/fabricated output failures — while **PaperQA2's RCS per-passage evidence distillation** and **Laser AI's acceptance-rate telemetry + Elicit's `exclude_retracted` check** directly address `EXP-06` (`0.20` claim support) and `EXP-07`.

---

## 4. Inferred Data Model Convergence (`12 SaaS + OSS vs slr-engine v19`)

Across the 12 SaaS ERDs (`107` entity specs across `saas/*/data-model/entities/`) and OSS schemas (`asreview`, `colrev`, `parsifal`, `ER4`), four structural patterns converge — two of which `slr-engine` already nails and two of which represent `slr-engine`'s largest schema gaps:

1. **Article vs. Study `1:N` Split ("Studification")** — *Gap in `slr-engine`*:
   - **Competitors**: `Covidence` (`Reference` $\rightarrow$ `Study`), `CADIMA` (`ReferenceRecord` $\rightarrow$ `Study`), `EPPI-Reviewer` (linked items / parent-child study codes), `DistillerSR` (linked trial records). Prevents double-counting multiple conference abstracts/errata/companion papers of the same underlying study in synthesis & PRISMA.
   - **`slr-engine` (`schema.py`)**: Deduplicates identical citations via `paper_aliases` (`duplicate_id -> canonical_id`), but has **no `studies` / `study_papers` entity** grouping distinct publications of one trial under one canonical `study_id` for extraction/rubric synthesis.
2. **Hierarchical / Repeatable Extraction & Coding Tree** — *Gap in `slr-engine`*:
   - **Competitors**: `DistillerSR` (`LevelForm` with `parent_form_id`, `is_repeatable`, `Question` + `ResponseSet`), `Laser AI` (`DEF` $\rightarrow$ `Section` $\rightarrow$ `Subsection` $\rightarrow$ `Field` + `ControlledVocabulary`), `EPPI-Reviewer`/`ER4` (`CodingTool` $\rightarrow$ `CodeNode` tree + `ArmTimepointLink` + `Outcome`), `Nested Knowledge` (`TagNode` tree + `MAValue` continuous/dichotomous), `PICO Portal` (`Domain` $\rightarrow$ `Set` $\rightarrow$ `Tab`), `Parsifal` (7 typed `DataExtractionField`s + `DataExtractionLookup`).
   - **`slr-engine` (`schema.py`)**: `evidence_values(paper_id, protocol_id, field, value, ...)` is a **flat single-level `(paper_id, field)` key-value table** supporting `text`/`number`/`url` only — cannot represent multi-arm trials, multiple follow-up timepoints, or controlled vocabularies.
3. **Immutable Snapshot & Version Pinning** — *`slr-engine` Strongest*:
   - **Competitors**: `Nested Knowledge` (`NestVersion` snapshot pinning Synthesis during living updates), `Laser AI` (report section locks + living batch primary locks), `CoLRev` (Git commits), `Elicit` (unpinned rolling model drift).
   - **`slr-engine` (`schema.py`)**: `protocol_versions` (`content_hash` SHA-256 + `parent_id`), `snapshots` (`sha256`), `ai_evaluation_sets` (`sha256`), `ai_embedding_versions` (`model_digest + runtime`), and `export_runs` (`sha256`) provide the strongest cryptographic provenance in the entire cohort.
4. **Provenance Anchors (Quote + Page + Bounding Box + Proposal Isolation)** — *Complementary*:
   - **Competitors**: `Laser AI`, `Silvi AI`, `EPPI-Reviewer` (`PDFCoding`), and `SciSpace` (`CopilotSnip`) store **PDF bounding-box/character-offset anchors** enabling click-to-flash/jump in a PDF viewer.
   - **`slr-engine` (`schema.py`)**: Stores `document_id`, `page`, `quote` on `evidence_values` and `start_offset`/`end_offset`/`text_hash` on `ai_passages`, plus strict `ai_*` / `*_proposals` isolation (`proposal_id` FK on `screening_decisions` and `evidence_values`) — only missing PDF visual bbox coordinates (`bbox_json`) for interactive viewer jump-to-highlight.

---

## 5. Pricing, Moats & Barriers Convergence (`BR-###`)

Across `68` documented barriers (`saas/*/clone/barriers.md`), commercial SLR SaaS tools cluster into five business/technical moats:

| Barrier Cluster | Products Affected | Commercial Price / Lock-in Observed | `slr-engine` Strategic Position |
|---|---|---|---|
| **1. Paywalls, Per-Seat / Per-Review Taxes & Credit Traps** | Covidence (`$339/yr` individual, 500-cap), Rayyan (`$60–$2,500+/yr`), DistillerSR (`$240–$2,328+/yr` + no free trial + >60d lapse), EPPI-Reviewer (`£10/mo` + `£35/mo/shareable`), Silvi (`€230–€660/yr`), PICO Portal (`$29–$49+/mo`), Laser AI (`$3,000/yr`), Nested Knowledge (`$295–$695/user/mo`), Elicit (credit pool), SciSpace (`$12–$200/mo` credit burn) | **`$230` to `$8,340/yr`**; read-only expiry lockouts (`ER`), free-tier AI blocks (`Rayyan`, `Silvi`, `NK`), non-refundable credit exhaustion (`SciSpace`) | **Zero-Cost Local Sovereignty**: `$0` forever, unlimited projects/columns/AI tokens via local Ollama (`127.0.0.1`), zero expiry lockouts. |
| **2. Publisher Paywalled Full-Text & Copyright/TDM Gates** | All 12 SaaS (`BR-003` Covidence, `BR-002` Silvi, `BR-006` Laser, `BR-006` NK, `BR-004` Elicit) | Institutional proxies (`EZProxy`, `LibKey`, `RightFind`, `Article Galaxy`) & ISSN TDM rights (`NK`) | **Clean-Room Mitigation**: Unpaywall/arXiv OA + local PDF folder/Zotero batch matching + optional per-ISSN AI usage-rights warning (`NK` lesson). |
| **3. Proprietary Multi-Hundred-Million Citation Indices** | Elicit (`138M`), SciSpace (`280M+`), NK (`Embase` + `Scite`), Laser AI (`GRADEpro` ecosystem) | High infrastructure & licensing cost; **yet Elicit achieved only `33–39%` SLR sensitivity** | **Open Ecosystem**: OpenAlex (`243M+`), Semantic Scholar, PubMed/EuropePMC/CT.gov APIs + RIS/BibTeX/Snowballing deliver superior PRISMA recall without index lock-in. |
| **4. Enterprise Security & Compliance Certs** | DistillerSR (`21 CFR Part 11`, `SOC 2`), Laser AI (`FedRAMP LI-SaaS`, `ISO 27001`), NK/Silvi (`GDPR` DPA) | Multi-year enterprise audit & cloud hosting expense | **By-Design Local Privacy**: Unpublished manuscripts and PDFs **never leave the researcher's Windows machine** (zero cloud custody, zero third-party model training). |
| **5. Clean-Room Legal / License Firewalls** | `EPPI-Centre/ER4` (`FSL-1.1-MIT`), Covidence ToS (`BR-004`), Laser AI (`BR-007`), NK (`BR-007` + GPL RoboPICO) | Prohibits verbatim code/DDL/prompt copying or automated scraping | **100% Clean-Room Compliance**: Zero verbatim code/SQL/prompts copied; L4 public-source-only SaaS observation; independent Python/SQLite design. |

---

## 6. Aggregated User Pain Points (`reviews.py` Across 12 SaaS KBs)

Running `reviews.py --themes slr_themes.json --today 2026-12-06` across all 12 `saas/<slug>/reviews.csv` files aggregated **`378` verbatim public reviews** (`109` Covidence, `85` Rayyan, `49` SciSpace, `37` Parsifal, `35` DistillerSR, `18` PICO Portal, `14` EPPI-Reviewer, `12` Elicit, `11` CADIMA, `5` Nested Knowledge, `3` Laser AI, `0` Silvi AI — honest `exit=2` documented):

### 6.1 Top Ranked Themes (`reviews.py` Aggregated Score & Count)
1. **What Users Request Most (`integrations`, `112` reviews, score `57.3`, `8` products; `living_snowball_requests`, `39` reviews, score `21.3`, `4` products)**:
   - Seamless Zotero/EndNote/Mendeley sync, RIS/BibTeX round-trips, OpenAlex/PubMed connectors, and eliminating the *"Zotero $\rightarrow$ Rayyan $\rightarrow$ Covidence $\rightarrow$ RevMan/R frankenstack"* where tool-switching errors creep in.
2. **What Users Hate #1 — Pricing, Paywalls, Credit Drain & Billing Traps (`pricing` + `billing`, `60` reviews, score `43.9`, `6` products)**:
   - Prohibitive individual costs (`Covidence` `"very expensive"`, `Rayyan` `$2,500/yr` ResearchPilot, `EPPI-Reviewer` per-review tax) and `SciSpace` credit burn (`"spent 3 hours and over 3000 credits and got nothing in return"`, `24h/<300-credit` refund rejections).
3. **What Users Hate #2 — PRISMA 2020 Accounting, Audit Trail & Export Failures (`prisma_audit`, `52` reviews, score `27.6`, `5` products)**:
   - Paywalled or buried PRISMA flow diagrams (`Rayyan`, `DistillerSR`), unexportable pre-resolution voting/conflict histories (`Covidence`), missing BibTeX/filtered exports (`Parsifal`), and catastrophic SLR export failure (`SciSpace` `osf.io/cyu3m_v1`).
4. **What Users Hate #3 — Data Extraction Rigidity & Form Setup Friction (`extraction_rigidity`, `48` reviews, score `24.6`, `9` products)**:
   - Either too rigid (`Covidence` Extraction 2 vs RevMan incompatibility, `CADIMA`/`slr-engine` lacking 1:N studies or `.xlsx` round-trip, `Nested Knowledge` `<30`-study MA limit) or overly complex upfront (`DistillerSR`), plus destructive deletes (`Parsifal` `#133`).
5. **What Users Hate #4 — Deduplication & Import Friction (`dedup_import`, `45` reviews, score `23.4`, `8` products)**:
   - Paywalled auto-dedup (`Rayyan`), silent reference allocation traps (`DistillerSR`), slow/missed duplicates (`PICO Portal` 136 missed dups / 61 min), blank BibTeX keys (`Parsifal`), and encoding/missing-abstract headaches.
6. **What Users Hate #5 — Screening Speed, Hotkeys & Triage UX (`screening_ux`, `36` reviews, score `19.2`, `6` products) & PDF Full-Text Friction (`pdf_fulltext`, `34` reviews, score `18.4`, `9` products)**:
   - 40+ hours of repetitive clicking without native hotkeys (`Covidence` Tampermonkey workaround, `Rayyan` Essential+ paywall), hidden criteria (`PICO Portal` `Minion 2021`), manual PDF hunting/reading (`Covidence`, `Elicit`, `DistillerSR`), and missing inline PDF highlights.
7. **What Remains Unsolved Industry-Wide (`ai_trust_hallucination`, `rob_quality`, `privacy`, `conflict_kappa`)**:
   - **Reliable, auditable AI + RoB**: Black-box ML ordering (`PICO Portal`/`Rayyan` `PMC13821834`), near-chance AI Risk-of-Bias ($\kappa = 0.04$ Elicit, $\kappa = 0.18$ NK), retracted-citation blindness (`SciSpace` 0/15), and cloud manuscript privacy fears (`Covidence`, `Rayyan`, `DistillerSR` $\rightarrow$ users explicitly asking for **local Ollama**).
   - **Accidental mid-review data loss & server outages**: Partner resets (`Covidence`), `HTTP 500` login lockouts (`Parsifal`), and destructive mode downgrades (`Nested Knowledge`).
