# OSS Competitor Clone Manifest & Reconciliation (`M1`)

- **Date Verified**: `2026-12-06`
- **Destination Root**: `d:\project\slr-engine\_external_harnesses\competitors\` (gitignored via `_external_harnesses/` in `.gitignore` and `.ignore`)
- **Clone Protocol**: Every repository was verified with `git ls-remote <url> HEAD` first and shallow-cloned via `git -c http.sslBackend=openssl clone --depth 1 --config core.hooksPath=NUL <url> "<dest>"`.
- **Execution Safety**: Zero `install.sh`, `install.ps1`, `setup.py`, `pip install`, `npm install`, `re_index.py clone`, or git hooks were executed. Zero repositories were placed at `d:\project\slr-engine\` root, and zero `git add` / `gitlink` (`160000`) entries exist.

---

## 1. Cloned Repositories (`13 / 13` Reachable)

| Folder (`_external_harnesses/competitors/...`) | Remote URL | `git rev-parse HEAD` | Shallow | `core.hooksPath` | License | Primary Stack / File Footprint |
|---|---|---|---|---|---|---|
| `asreview` | `https://github.com/asreview/asreview.git` | `79d568212b2b0a78f9fd7be3c5117dfb890489f9` | `true` | `NUL` | `Apache-2.0` | Python (`122` `.py`), React/JS (`154` `.js`, `5` `.html`) |
| `asreview-makita` | `https://github.com/asreview/asreview-makita.git` | `272efe11b59d397aadaaf004315755ce550149cd` | `true` | `NUL` | `MIT` | Python (`40` `.py`, `1` `.html`) |
| `asreview-datatools` | `https://github.com/asreview/asreview-datatools.git` | `32c5e3b5e65042716bd70bad17f0ff4da84f908b` | `true` | `NUL` | `MIT` | Python (`16` `.py`) |
| `asreview-insights` | `https://github.com/asreview/asreview-insights.git` | `c48b781c9f640fa6e730632ac0bdf06e133c98cb` | `true` | `NUL` | `Apache-2.0` | Python (`13` `.py`) |
| `colrev` | `https://github.com/CoLRev-Environment/colrev.git` | `ad740524bef4c3a777ebef91d50d93bd5125edb3` | `true` | `NUL` | `MIT` | Python (`477` `.py`, `4` `.js`, `1` `.html`) |
| `search-query` | `https://github.com/CoLRev-Environment/search-query.git` | `045e2136576ae8553b752d5925761387b077f715` | `true` | `NUL` | `MIT` | Python (`92` `.py`, `3` `.js`) |
| `bib-dedupe` | `https://github.com/CoLRev-Environment/bib-dedupe.git` | `3036ab9e10c163e15539b78bfc286fb0f4d474d5` | `true` | `NUL` | `MIT` | Python (`37` `.py`) |
| `paper-qa` | `https://github.com/future-house/paper-qa.git` | `c692d0dfeac4a0296599f7fe21a253a58b7ac12a` | `true` | `NUL` | `Apache-2.0` | Python (`59` `.py`, `1` `.html`) |
| `parsifal` | `https://github.com/vitorfs/parsifal.git` | `9015a42a48d160f8eb911d3c95288bbefac327f9` | `true` | `NUL` | `MIT` | Python/Django (`241` `.py`, `29` `.js`, `83` `.html`) |
| `eppi-reviewer-er4` | `https://github.com/EPPI-Centre/ER4.git` | `35b7c1e9dfef683a91c53fd516548b41242e5c7c` | `true` | `NUL` | **`FSL-1.1-MIT`** | C#/.NET (`770` `.cs`), SQL (`464` `.sql`), Angular (`174` `.ts`, `1,597` `.js`, `125` `.html`) |
| `rayyan-python-sdk` | `https://github.com/rayyansys/rayyan-python-sdk.git` | `dbae70bba6c2df3f030c05bcb6a4c1bda37b77d2` | `true` | `NUL` | `MIT` | Python (`34` `.py`) |
| `elicit-api-examples` | `https://github.com/elicit/api-examples.git` | `89e24c1b28510079aad24fcd73f8052858cc7257` | `true` | `NUL` | `MIT` | Python (`7` `.py`), JS/TS (`7` `.js`) |
| `elicit-paper-search-eval` | `https://github.com/elicit/elicit-paper-search-eval.git` | `010b6abc530d9e37d9e1fc3bd115f841395dc494` | `true` | `NUL` | `MIT` | Python (`8` `.py`) |

### URL Verification & SaaS OSS Check Notes
1. **`paper-qa` Org Slug**: `https://github.com/FutureHouse/paper-qa.git` returned `exit=128 (Repository not found)` under `git ls-remote`; `https://github.com/future-house/paper-qa.git` (lowercase hyphenated org, matching existing `_external_harnesses/paper-qa`) succeeded with `exit=0`.
2. **Other Listed Cloud SaaS Products**: Public search confirmed **Covidence**, **DistillerSR**, **CADIMA**, **Silvi AI**, **PICO Portal**, **Laser AI**, **Nested Knowledge**, and **SciSpace** are closed-source commercial/institutional platforms with no official public core application source repository on GitHub (Covidence's GitHub org hosts auxiliary utilities/forks only, not the core Rails/web application). Accordingly, those 8 SaaS products are covered exclusively via L4 observe-only documentation/review reverse engineering in `saas/`.

---

## 2. Clean-Room License Firewall Notice

- **`EPPI-Centre/ER4` (`eppi-reviewer-er4`) is licensed under `FSL-1.1-MIT`** (Functional Source License, Version 1.1, MIT Future License — source-available with a non-competing commercial restriction until conversion to MIT two years after release).
- **Mandatory Firewall Rule**: Inspection of `eppi-reviewer-er4` is strictly read-only for competitive architectural analysis (`oss/saas-oss-companions.md`). **Zero** verbatim C#, TypeScript, SQL DDL, stored procedures, schema fragments, or prompt text from `EPPI-Centre/ER4` may be copied into `slr-engine`, `UPGRADE_BLUEPRINT.md`, or any deliverable. All design recommendations derived from observing `ER4` or any proprietary SaaS MUST be independent clean-room specifications expressed in `slr-engine`'s own Python/SQLite vocabulary.
- Note that `vitorfs/parsifal` is licensed under `MIT` (not GPL), and `asreview`/`colrev`/`paper-qa`/`rayyan-python-sdk`/`elicit-*` are `MIT` or `Apache-2.0`; nonetheless, clean-room discipline applies uniformly across all teardowns and blueprint items.

---

## 3. Existing `_external_harnesses/paper-qa` Reconciliation

| Check | `_external_harnesses/paper-qa` (Pre-existing) | `_external_harnesses/competitors/paper-qa` (Fresh Clone) |
|---|---|---|
| Remote `origin` | `https://github.com/future-house/paper-qa` | `https://github.com/future-house/paper-qa.git` |
| `git rev-parse HEAD` | `c692d0dfeac4a0296599f7fe21a253a58b7ac12a` | `c692d0dfeac4a0296599f7fe21a253a58b7ac12a` |
| `git config --get core.hooksPath` | `NUL` (configured read-only in M1) | `NUL` |
| `git status --short` | `""` (clean working tree) | `""` (clean working tree) |
| File Tree Diff | `[]` missing vs clone | `[]` extra vs existing |

**Conclusion**: Pre-existing `_external_harnesses/paper-qa` (referenced by `_external_harnesses/README.md` and `EXP-07`) is already at upstream `HEAD` (`c692d0dfeac4a0296599f7fe21a253a58b7ac12a`) with zero file divergence and was preserved untouched in place.

---

## 4. `awesome-reverse-engineered` (`re_index.py`) Lookup Summary

Executed `.\.venv\Scripts\python.exe D:\reseach\specialists\harnesses\awesome-reverse-engineered\mcp\re_index.py` (strictly `categories`, `search`, and `info` — never `clone`):

- **`categories`**: Indexed ecosystem spans `15+` top-level reverse-engineering categories (`AI Tools & LLM Clients (749)`, `File Formats (444)`, `Unofficial Web/App API Clients (984)`, `Desktop Software Reimplementations (237)`, `RE Tooling (1170)`, etc.).
- **Domain Searches (`pdf`, `zotero`, `ocr`, `research`, `document`, `bibtex`, `citation`, `arxiv`, `pubmed`, `rag`)**:
  - `bibtex`, `citation`, `arxiv`, `pubmed`, `rag`: `No matches` (confirming `awesome-reverse-engineered` has **zero** SLR platform reverse-engineering entries — reinforcing the novelty of this `competitor_re/` knowledge base).
  - Relevant adjacent entries surfaced:
    - `michaelmior/zotero-remarkable` (`★193`, PHP, `Unofficial Web/App API Clients › Productivity`) — syncs Zotero collections to reMarkable via unofficial cloud API (`ZOTERO_USER`, `ZOTERO_API_KEY`, `ZOTERO_COLLECTION`, WebDAV).
    - `bropines/chrome-lens-py` (`★91`, Python, MIT, `pushed 2026-12-04`) & `dimdenGD/chrome-lens-ocr` (`★347`, JS) — OCR & word-coordinate extraction via Chromium Lens Protobuf endpoint.
    - `teng-lin/notebooklm-py` (`★20,495`, Python, MIT, `pushed 2026-12-04`) — unofficial Python API/CLI over NotebookLM internal RPC protocol.
    - `zhaohongxuan/obsidian-weread-plugin` (`★2,336`, JS, MIT) & `hadynz/obsidian-kindle-plugin` (`★1,304`, TS, MIT) — local Markdown/note sync from external reading highlights.
    - `decalage2/oletools` (`★3,462`, Python) — Office document binary analysis.
