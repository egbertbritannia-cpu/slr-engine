# Weighted Feature Parity Report (`slr-engine` vs Competitor Ecosystem)

- **Generated**: `2026-12-07T03:50:08Z`
- **Source Matrix**: `_research_intelligence/competitor_re/features.csv` (`52` total rows: `45` scored canonical competitor capabilities + `2` explicitly out-of-scope `skip` rows + `5` unique `slr-engine` differentiators `original=no`)
- **Scorer**: `.\.venv\Scripts\python.exe "D:\reseach\specialists\harnesses\replica-skill\replica-diff\parity.py" "d:\project\slr-engine\_research_intelligence\competitor_re\features.csv" --markdown` (exit code `0`, `problems: []`)
- **Baseline Verified Against**: `src/slr_engine/` (`d059531662c7e4ac0d782ba038185417c16a2ac4`, SQLite `v19`, `79` tables)

---

## 1. Executive Parity Scorecard

- **Overall Deduplicated Ecosystem Parity**: **`43.8 / 100`** (`45` counted capabilities: `19` must-have, `19` should-have, `7` could-have; weighted sum `44.0 / 100.5` -> `43.8%`).
- **Must-Have Completion**: **`7 / 19` (`yes`)**, `9 / 19` (`partial`), `3 / 19` (`no`).
- **Interpretation**: `slr-engine` is already **methodologically competitive** in governance, cross-check, crash-safe local storage, and deterministic PRISMA/ZIP export (`Cross-Check & Collaboration 80.0`, `Reporting & Export 64.3`, `Platform & Automation 60.0`), while **lagging behind commercial SaaS leaders** in ergonomic full-text PDF UX, relational/hierarchical extraction schemas, rapid screening UX, and automated retraction/dedup guardrails (`Extraction & Coding 23.1`, `Protocol & Governance 25.0`, `Full-Text & PDF 33.3`, `Screening & Active Learning 38.9`).

---

## 2. Verbatim `parity.py --markdown` Output

## Parity: 43.8 / 100

features 43.8  (45 counted, must-haves 7 of 19 done)

Not shippable yet: 12 must-have features are not done.

## By area, weakest first
- Extraction & Coding           23.1  (5 features)
- Protocol & Governance         25.0  (3 features)
- Full-Text & PDF               33.3  (5 features)
- Screening & Active Learning   38.9  (8 features)
- Synthesis & Meta-Analysis     42.9  (4 features)
- Import & Deduplication        46.7  (6 features)
- Snowballing & Citations       50.0  (1 features)
- Quality & Risk of Bias        50.0  (1 features)
- AI Grounding & Evaluation     50.0  (1 features)
- Search & Query                55.6  (4 features)
- Platform & Automation         60.0  (2 features)
- Reporting & Export            64.3  (3 features)
- Cross-Check & Collaboration   80.0  (2 features)

## Missing, in build order
- [must] Extraction & Coding: Hierarchical / repeatable arm-timepoint-outcome extraction schema, no  (evidence_values is flat per (paper_id, field) without parent_form_id, repeating arms, timepoints, or ontological tag trees (oss/saas-oss-companions.md ER4, saas/distillersr, saas/eppi-reviewer, saas/laser-ai, saas/nested-knowledge))
- [must] Full-Text & PDF: Inline split-pane PDF viewer with coordinate highlight-to-tag & jump-to-passage, no  (SCR-05/SCR-07 display extracted plain page text and static highlight PNGs; lacks embedded interactive PDF viewer with coordinate click/jump (saas/covidence, saas/eppi-reviewer, saas/silvi-ai, saas/laser-ai))
- [must] Import & Deduplication: Retraction status check on imported corpus (Crossref Retraction Watch / OpenAlex), no  (claim_retractions tracks internal claims only; no automated DOI retraction screening at import/V2 (oss/paper-qa.md, saas/elicit, saas/scispace))
- [must] Extraction & Coding: AI full-text extraction proposals with verbatim quote verification & calibration telemetry, partial  (workflows/extraction/extraction.py verifies verbatim quote in chunk text (ai_* isolated); lacks multi-field cooperative extraction and per-field AI acceptance-rate telemetry (saas/covidence, saas/rayyan, saas/laser-ai, saas/elicit))
- [must] Extraction & Coding: Customizable & typed data extraction fields (text/number/url/boolean/date/select/enum), partial  (src/slr_engine/workflows/extraction/evidence.py validates text/number/url + 10-col SWT302; lacks boolean, date, select_one, select_many, and controlled vocabularies (oss/parsifal.md, saas/parsifal-web, saas/laser-ai))
- [must] Import & Deduplication: Auditable duplicate resolution with word-level diff & one-click auto-merge, partial  (dedup.py + paper_aliases + dedup_candidates preserve non-destructive audit history; lacks word-level green/orange diff UI and safe auto-merge action (saas/rayyan, saas/laser-ai, saas/nested-knowledge))
- [must] Import & Deduplication: Multi-key blocked deduplication with confidence tiers & non-duplicate guardrails, partial  (discovery.py + dedup.py match DOI/exact-title and year+first_word RapidFuzz>=94; lacks 16-rule multi-key blocking, 4-tier confidence bands, and non-contradicting volume/page guards (oss/colrev.md bib-dedupe, saas/laser-ai, saas/pico-portal))
- [must] Protocol & Governance: Structured PICO/PICOC protocol builder with IC/EC and source query mapping, partial  (src/slr_engine/workflows/protocol.py + SCR-02 support PICO/IC/EC/source_queries and SHA-256 locks; lacks Parsifal Context facet and synonym-to-query builder (saas/cadima, saas/parsifal-web, oss/parsifal.md))
- [must] Quality & Risk of Bias: Standard Risk of Bias & critical appraisal checklists (RoB 2/ROBINS-I/NOS/JBI/QUADAS-2) + stoplight, partial  (src/slr_engine/workflows/synthesis/rubric.py implements 4-item SWT302 Tin cay rubric; lacks RoB 2, ROBINS-I, NOS, JBI, MMAT, weighted cutoffs, and stoplight plots (saas/covidence, saas/rayyan, saas/eppi-reviewer, saas/silvi-ai, saas/nested-knowledge, oss/parsifal.md))
- [must] Reporting & Export: Graphical PRISMA 2020 flow diagram export (SVG / PNG / DOCX / XLSX / RIS / BibTeX), partial  (exporting.py emits prisma-flow.md and prisma.json; lacks graphical SVG/PNG PRISMA diagram, .docx/.xlsx reports, and filtered .ris/.bib export (saas/covidence, saas/rayyan, saas/cadima, saas/laser-ai, saas/nested-knowledge))
- [must] Screening & Active Learning: Active learning queue prioritization with bigrams SVM/LR & hybrid exploration, partial  (src/slr_engine/ai/active_learning.py runs unigram TfidfVectorizer + LogisticRegression(class_weight='balanced'); lacks bigrams/sublinear TF, SVM, and HybridMaxRandom exploration (oss/asreview.md, saas/covidence, saas/rayyan, saas/distillersr, saas/pico-portal))
- [must] Screening & Active Learning: Pilot-gated LLM V1/V2 criteria screening with promptless decision logic & verbatim quotes, partial  (workflows/screening/automation.py + v2.py enforce pilot gating and verbatim quote verification in ai_* tables; lacks promptless Yes/No/Unclear logic-tree generator (saas/laser-ai, saas/rayyan, saas/silvi-ai, saas/nested-knowledge, saas/elicit))
- [should] Extraction & Coding: Article-to-Study (1:N) studification (merge/split multiple papers per trial), no  (evidence_values and screening_decisions key directly on paper_id with no child study_id entity (saas/covidence, saas/cadima))
- [should] Extraction & Coding: Offline Excel (.xlsx) data extraction round-trip export & validated re-upload, no  (exporting.py outputs CSV/JSON only; lacks validated .xlsx round-trip template upload (saas/cadima))
- [should] Full-Text & PDF: Browser extension / EZProxy / LibKey institutional PDF fetch & filename auto-match, no  (documents.py handles OA URLs and single manual upload only; lacks EZProxy/browser extension, LibKey, and Author-Year-Title batch auto-match (saas/silvi-ai, saas/pico-portal, saas/laser-ai, saas/elicit))
- [should] Full-Text & PDF: PDF table/equation/figure bounding-box structure parsing & visual snipping, no  (documents.py uses PyMuPDF plain get_text() only; lacks GROBID/Docling table parsing and visual VLM equation/figure snipping (oss/colrev.md, oss/paper-qa.md, saas/laser-ai, saas/nested-knowledge, saas/elicit, saas/scispace))
- [should] Platform & Automation: Agent-native deterministic CLI (--json / REPL) & local MCP server over domain workflows, no  (Only streamlit UI (ui/app.py) and core/worker.py daemon exist; no domain CLI (--json) or local MCP tool surface (oss/colrev.md, oss/paper-qa.md, oss/saas-oss-companions.md elicit, saas/distillersr))
- [should] Protocol & Governance: Per-ISSN / per-source AI & TDM copyright usage-rights gate, no  (No ISSN or publisher AI/ML TDM policy gate in core/ or workflows/ (saas/nested-knowledge))
- [should] Screening & Active Learning: PICO / Inclusion / Exclusion keyword color highlighting in abstracts, no  (SCR-04 renders plain title and abstract text without green/red or P/I/C/O color-coded highlights (saas/covidence, saas/rayyan, saas/distillersr, saas/pico-portal, saas/nested-knowledge))
- [should] Screening & Active Learning: Rapid screening UX: keyboard hotkeys Auto-Advance & simultaneous multi-abstract Bulk View, no  (Streamlit Classic Mac SCR-04 requires button form submission without keyboard hotkeys, Auto-Advance, or multi-abstract Bulk View (saas/rayyan, saas/silvi-ai, saas/pico-portal, saas/laser-ai))
- [should] Screening & Active Learning: Statistical active learning stopping rules & WSS@95 / recall curve telemetry, no  (ai/active_learning.py and ai/evaluation/ai_evaluation.py lack NConsecutiveIrrelevant/statistical stopping criteria and WSS@95/ATD/loss metrics (oss/asreview.md, saas/eppi-reviewer, saas/pico-portal))
- [should] Search & Query: PubMed / EuropePMC / ClinicalTrials.gov / ERIC / Crossref live API connectors, no  (src/slr_engine/workflows/search/source_adapters.py supports OpenAlex and Semantic Scholar only (saas/silvi-ai, saas/nested-knowledge, saas/elicit, oss/colrev.md))
- [should] Synthesis & Meta-Analysis: Quantitative statistical meta-analysis (effect sizes I2 forest plots NMA), no  (workflows/synthesis/synthesis.py performs qualitative claim/gap/counter-evidence synthesis only; no pooling or forest plots (oss/saas-oss-companions.md ER4, saas/eppi-reviewer, saas/nested-knowledge))
- [should] AI Grounding & Evaluation: Pre-locked retrieval & AI evaluation harness (Recall@k / MRR / tiered PMID-DOI-title matching), partial  (ai/evaluation/evaluation_sets.py + retrieval_evaluation.py + ai_evaluation.py implement SHA-256 locked eval sets; EXP-07 real-corpus eval unmeasured and lacks publisher-URL DOI extraction (oss/saas-oss-companions.md elicit-eval, oss/asreview.md))
- [should] Cross-Check & Collaboration: Multi-reviewer quorum (3+ reviewers) & live workload distribution queues, partial  (workflows/review/team_import.py merges local JSON bundles with conflict arbitration; lacks 3+ reviewer majority rule and live workload sliders (saas/rayyan, saas/distillersr, saas/eppi-reviewer, saas/laser-ai))
- [should] Full-Text & PDF: Automated PDF sanity checks (empty/incomplete/title-or-author mismatch) & local OCR, partial  (documents.py detects no_text/parse_failed and supports manual_page_texts transcription; lacks title_not_in_pdf/author_not_in_pdf checks and built-in OCR (oss/colrev.md, saas/covidence))
- [should] Import & Deduplication: EndNote (.enw) / PubMed XML / NBIB / CIW / RefWorks multi-format parsers & raw paste, partial  (discovery.py handles RIS/BibTeX/CSV only; lacks EndNote/PubMed XML/CIW parsers and raw BibTeX text paste box (saas/covidence, saas/rayyan, saas/pico-portal, saas/parsifal-web))
- [should] Screening & Active Learning: Configurable multi-level / calibration / custom-label screening workflows, partial  (SCR-04/SCR-05 fix two stages (V1/V2) with INCLUDE/EXCLUDE/Unsure (+ V2 UNAVAILABLE); lacks arbitrary N levels or custom screening tags (saas/distillersr, saas/pico-portal, saas/nested-knowledge, saas/cadima))
- [should] Search & Query: Multi-platform Boolean AST parser linter & query translator (PubMed/Scopus/WoS/EBSCO/NEAR), partial  (src/slr_engine/workflows/search/boolean_ast.py parses AND/OR/NOT + translates to_s2 only; lacks field tags, NEAR/k, linter, and PubMed/WoS/Scopus translators (oss/colrev.md search-query, saas/nested-knowledge, saas/scispace))
- [should] Search & Query: Scheduled living review search updates & incremental batch protection, partial  (src/slr_engine/core/jobs.py + workflows/screening/automation.py freeze screening_inputs; lacks scheduled search alerts and screened-primary auto-lock (saas/distillersr, saas/eppi-reviewer, saas/laser-ai, saas/nested-knowledge, saas/elicit))
- [should] Snowballing & Citations: Backward & forward citation snowballing + PDF reference mining, partial  (src/slr_engine/workflows/search/snowball.py runs OpenAlex + manual backward/forward snowballing with PICO seed gating; lacks PDF reference mining (Bibliomine/GROBID) (oss/asreview.md, saas/nested-knowledge, saas/pico-portal))
- [should] Synthesis & Meta-Analysis: Per-passage RCS evidence distillation & <think>-resilient JSON repair before synthesis, partial  (ai/reranking.py scores 0-3 and passes raw passages to rag.py (EXP-06 claim_support=0.20 on qwen3.5:4b); lacks per-passage RCS distillation (oss/paper-qa.md))
- [could] Import & Deduplication: Undo / rollback imported search batch, no  (source_runs are immutable once committed in src/slr_engine/workflows/search/discovery.py; no batch rollback UI (saas/covidence))
- [could] Protocol & Governance: Modular protocol document compiler (.docx / .pdf), no  (src/slr_engine/workflows/reporting/exporting.py exports review-protocol.md and protocol.json; lacks formatted .docx/.pdf protocol export (saas/cadima, oss/parsifal.md))
- [could] Reporting & Export: Interactive extraction pivot / CrossTab explorer & RevMan export, no  (SCR-07/SCR-13 lack interactive group-by/freeze-column CrossTab pivots and RevMan 4-CSV export (saas/covidence, saas/eppi-reviewer, saas/laser-ai))
- [could] Screening & Active Learning: Reversible pre-trained RCT / study-type classifier quarantine, no  (No pre-trained domain RCT pre-filter or reversible quarantine tab (saas/covidence, saas/pico-portal))
- [could] Synthesis & Meta-Analysis: Interactive evidence synthesis visuals (Sunburst / Dendrogram / Evidence Gap Map), no  (SCR-10 displays tables and evidence graph edges; lacks interactive Evidence Gap Maps, Sunburst, or Dendrograms (saas/eppi-reviewer, saas/nested-knowledge))

## Left out on purpose (not scored)
- Cloud multi-tenant auth SSO/SAML Stripe billing & public shareable web hosting: Out of scope: slr-engine is an offline local-first single-operator Windows desktop workbench (all 12 SaaS)
- Horizontal non-SLR AI Writer / MS Word Track Changes / Slides / Paraphraser / AI Detector: Out of scope: conflicts with PRISMA SLR synthesis scope and scientific integrity (saas/scispace)

## Yours, not in the original (not scored)
- Canonical SHA-256 protocol snapshot & eval-set anti-HARKing cryptographic locks
- Human-gated AI isolation (ai_* proposal tables never auto-write official decisions/evidence/claims)
- Strict normalized/verbatim quote provenance across V1 V2 extraction & GraphRAG claim traces
- SWT302 RBL-1/RBL-2 readiness gates (P1-P5 GAP-T/M/D/C counter-evidence Tin cay rubric & team JSON)
- Local-first zero-cost offline execution (127.0.0.1 Ollama + zero-CDN Classic Mac System 7 UI)

---

## 3. Per-Competitor Parity Summary (All 12 SaaS KBs Re-Verified via `parity.py`)

Each SaaS KB maintains its own `saas/<slug>/features.csv` scoping `slr-engine` against that product's specific feature list (`parity.py --json`, `problems = 0` on all 12):

| Product (`saas/<slug>/`) | Parity Score | Counted | Must Done / Total | Missing | Skipped | Unique `slr-engine` Extras | `parity.py` Exit |
|---|---:|---:|---:|---:|---:|---:|---:|
| `cadima` | **75.0** | 14 | 7 / 10 | 6 | 3 | 1 | `0` |
| `silvi-ai` | **61.4** | 13 | 4 / 9 | 9 | 2 | 1 | `0` |
| `parsifal-web` | **60.4** | 9 | 2 / 7 | 7 | 3 | 1 | `0` |
| `rayyan` | **55.8** | 19 | 2 / 8 | 13 | 1 | 2 | `0` |
| `pico-portal` | **53.2** | 13 | 1 / 7 | 10 | 1 | 1 | `0` |
| `covidence` | **51.1** | 18 | 2 / 10 | 13 | 1 | 4 | `0` |
| `distillersr` | **48.6** | 16 | 0 / 8 | 14 | 1 | 3 | `0` |
| `eppi-reviewer` | **48.6** | 15 | 1 / 8 | 13 | 1 | 3 | `0` |
| `scispace` | **45.5** | 16 | 1 / 7 | 15 | 6 | 2 | `0` |
| `elicit` | **42.7** | 22 | 1 / 10 | 21 | 2 | 2 | `0` |
| `nested-knowledge` | **39.2** | 23 | 0 / 9 | 23 | 1 | 3 | `0` |
| `laser-ai` | **38.5** | 21 | 1 / 9 | 20 | 1 | 3 | `0` |
| **Unified Deduplicated** (`competitor_re/features.csv`) | **43.8** | **45** | **7 / 19** | **37** | **2** | **5** | **`0`** |

**Why the unified score (`43.8`) is lower than CADIMA/Silvi (`75.0`/`61.4`)**: Deduplication preserves the union of advanced capabilities from XL platforms (`Laser AI`, `Nested Knowledge`, `EPPI-Reviewer`, `DistillerSR`, `Elicit`) plus OSS specialists (`ASReview`, `CoLRev`/`search-query`/`bib-dedupe`, `PaperQA2`) while counting shared basics (`RIS import`, `V1/V2 screening`, `PRISMA counts`) only **once** instead of 12 times.

---

## 4. Deep Dive: Missing `must-have` & High-ROI `should-have` Capabilities

### 4.1 The 3 Complete `must-have` Gaps (`clone = no`)
1. **Hierarchical / Repeatable Arm-Timepoint-Outcome Extraction Schema** (`Extraction & Coding`):
   - *Gap*: `evidence_values` (`src/slr_engine/core/schema.py#L112-L117`) is keyed flatly by `(paper_id, protocol_id, field)` with no `study_id`, `arm_id`, `timepoint_id`, or repeatable child row hierarchy.
   - *Precedent*: `ER4` (`ArmTimepointLinkListController`, `OutcomeListController`), `DistillerSR` (`LevelFormSettings.parent_form_id`, `is_repeatable`), `Laser AI` (Tabs $\rightarrow$ Sections $\rightarrow$ Subsections), `Nested Knowledge` (Ontological Tag Hierarchy + MA Elements).
2. **Inline Split-Pane PDF Viewer with Coordinate Highlight-to-Tag & Jump-to-Passage** (`Full-Text & PDF`):
   - *Gap*: `SCR-05` and `SCR-07` display extracted PyMuPDF plain page text and static highlight PNGs (`ui/panels.py`), requiring reviewers to alt-tab to an external PDF reader to verify quotes or locate tables.
   - *Precedent*: `Covidence`, `Silvi AI` (`Jump to paragraph`), `Laser AI` (flashing passage anchor), `EPPI-Reviewer` (`PDFCoding`).
3. **Automated Retraction Status Check on Imported Corpus** (`Import & Deduplication`):
   - *Gap*: `claim_retractions` tracks internal claim retractions only; `discovery.py` and `documents.py` never query OpenAlex `is_retracted` or a cached Crossref Retraction Watch CSV.
   - *Precedent*: `PaperQA2` (`clients/retractions.py`), `Elicit` (`exclude_retracted` API filter), and `SciSpace`'s documented `0 / 15` retracted-study failure (`PMC13134821`).

### 4.2 High-Impact `partial` `must-have` & `no` `should-have` Gaps
- **Dedup Precision & UX (`Import & Deduplication`)**: `discovery.py` blocks only on `year + first_word` (`prefix`) + `rapidfuzz.ratio >= 92`, lacking `bib-dedupe`'s 16 multi-key blocks and non-contradicting volume/page guardrails, and `SCR-03` lacks word-level green/orange diffs and safe high-confidence auto-merge (`Laser AI` SuperDeduper, `Rayyan` Auto-Resolver).
- **Active Learning & Stopping (`Screening & Active Learning`)**: `ai/active_learning.py` uses unigram `TfidfVectorizer` + `LogisticRegression` without bigrams (`ngram_range=(1,2)`), `sublinear_tf=True`, `LinearSVC`, `HybridMaxRandom` exploration, or `ASReview` stopping/eval metrics (`WSS@95`, `ATD`, `NConsecutiveIrrelevant`).
- **Rapid Screening Ergonomics (`Screening & Active Learning`)**: `SCR-04` has zero keyboard hotkeys (`I`/`E`/`M`/`J`/`K`), zero `Auto Advance`, zero PICO/IC/EC keyword color highlights, and no multi-abstract `Bulk View` — the single highest-frequency UX complaint across `Covidence` and `Rayyan` reviews.
- **RoB Templates & Export Formats (`Quality`, `Reporting & Export`)**: `rubric.py` only enforces the 4-item SWT302 `Tin cậy` rubric (no `RoB 2`, `ROBINS-I`, `NOS`, `JBI`, `MMAT`, or stoplight summary), and `SCR-13` lacks graphical PRISMA 2020 SVG/PNG diagrams, `.docx`/`.xlsx` exports, and filtered `.ris`/`.bib` exports.
- **Agent-Native CLI & Local MCP + RCS RAG Distillation**: `slr-engine` lacks a `CLI-Anything`-compliant `--json` CLI/local MCP surface (`ColRev`, `Elicit`, `PaperQA2`), and `rag.py` passes raw chunks after `0-3` reranking (`EXP-06` `claim_support = 0.20`), where `PaperQA2`-style per-passage RCS evidence distillation + `<think>`-resilient JSON repair is directly actionable.

---

## 5. Unique `slr-engine` Differentiators (`original = no`)

1. **Canonical SHA-256 Anti-HARKing Locks**: `protocol_versions.content_hash`, `snapshots.sha256`, `ai_evaluation_sets.sha256`, and `export_runs.sha256` prevent silent mid-review resets (`Covidence` user complaint) and stochastic unpinned drift (`Elicit` `SRC-023`).
2. **Human-Gated `ai_*` Proposal Isolation**: AI writes solely to `ai_*` / `*_proposals` tables (`AGENTS.md` §4), avoiding the unreviewed auto-write audit hazards of `Nested Knowledge` (`AST Apply`, `Thresholding`) and `DistillerSR` (`DAISY` auto-submit).
3. **Verbatim Substring Provenance Across All AI Stages**: `automation.py` (V1), `v2.py` (V2), `evidence.py`/`extraction.py` (Extraction), and `rag.py`/`quality.py` (GraphRAG claims) mechanically reject ungrounded quotes — outperforming `PaperQA2` (key-only), `Rayyan` (unvalidated manual text), and `SciSpace` (`PMC13134821` fabricated stats).
4. **SWT302 RBL-1/RBL-2 Readiness Gates**: Built-in `P1`–`P5`, `GAP-T/M/D/C` foundation warnings, blind 20% V1 Cohen's $\kappa$, $\ge 20\%$ evidence cell audit, mandatory counter-evidence search, and offline JSON `team_import.py`.
5. **Local-First Zero-Cost Execution**: Loopback Ollama (`127.0.0.1:11434`, `core/endpoints.py`), SQLite `WAL` with crash-safe dead-PID worker leases (`core/worker.py`), and zero-CDN Classic Mac UI eliminate `$230–$8,340/yr` SaaS paywalls, credit burn traps (`SciSpace`, `Elicit`), and cloud PDF custody leaks.

---

## 6. Intentionally Out-of-Scope (`clone = skip`)

- **Cloud Multi-Tenant Auth, SSO/SAML, Stripe Billing & Public Web Hosting**: Intentionally excluded so `slr-engine` remains a zero-cost, offline, single-operator Windows desktop workbench with no account lockouts (`Parsifal` HTTP 500s, `EPPI-Reviewer` read-only expiry).
- **Horizontal Non-SLR Writing & Integrity Suites**: AI essay writing, MS Word Track Changes, slide/poster generation, paraphrasing, and AI-detection tools (`SciSpace`) conflict with systematic review methodology and scientific integrity.
