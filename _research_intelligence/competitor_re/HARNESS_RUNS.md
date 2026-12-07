# Local Reverse-Engineering & Verification Harness Runs

All local read-only harnesses under `D:\reseach\specialists\harnesses\` were executed directly on `d:\project\slr-engine` using the repository virtual environment (`.\.venv\Scripts\python.exe`) or `node` (never executing `re_index.py clone`, `install.sh`, or `install.ps1`).

---

## 1. `awesome-reverse-engineered/mcp/re_index.py` (`categories`, `search`, `info`)

- **Executed**: `2026-12-07T03:47:23Z`
- **Restriction Honored**: Restricted strictly to `categories`, `search`, and `info` (never `re_index.py clone`).

| Command | Exit Code | Key Output Summary |
|---|---:|---|
| `.\.venv\Scripts\python.exe "D:\reseach\specialists\harnesses\awesome-reverse-engineered\mcp\re_index.py" categories` | `0` | `15+` top-level categories (`AI Tools & LLM Clients (749)`, `File Formats (444)`, `Desktop Software Reimplementations (237)`, `Unofficial Web/App API Clients (984)`, `RE Tooling (1170)`, `Game Decompilations & Reimplementations (6049)`, etc.). |
| `... re_index.py search zotero` | `0` | Top match: `michaelmior/zotero-remarkable` (`★193`, PHP, `Unofficial Web/App API Clients › Productivity`). |
| `... re_index.py search literature review` | `0` | Partial matches only (zero dedicated SLR platforms in `awesome-reverse-engineered/data/entries.json`, confirming novelty of `_research_intelligence/competitor_re/`). |
| `... re_index.py search pdf ocr` | `0` | Partial matches (`12` results, incl. `dimdenGD/chrome-lens-ocr` `★347`, `bropines/chrome-lens-py` `★91`, `HIllya51/LunaTranslator` `★14,454`, `teticio/pdf2remarkable` `★59`). |
| `... re_index.py info michaelmior/zotero-remarkable --lines 25` | `0` | Retrieved README excerpt showing `ZOTERO_USER`, `ZOTERO_API_KEY`, `ZOTERO_COLLECTION`, `WEBDAV_URL`, `REMARKABLE_TOKEN` env configuration. |

---

## 2. `replica-skill/replica-entrepreneur/reviews.py` (All 12 SaaS `reviews.csv`)

- **Executed**: `2026-12-07T03:47:27Z`
- **Command Template**:
  ```powershell
  .\.venv\Scripts\python.exe "D:\reseach\specialists\harnesses\replica-skill\replica-entrepreneur\reviews.py" "<kb>\reviews.csv" --themes "d:\project\slr-engine\_research_intelligence\competitor_re\slr_themes.json" --today 2026-12-06 --json
  ```

| SaaS KB (`saas/<slug>/`) | Exit Code | CSV Rows | Kept | Sources | Rated | Matched Themes | Request Quotes | Unthemed Neg | Dropped / Dupes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `covidence` | `0` | 109 | 109 | 2 | 0 | 22 | 24 | 0 | 0 / 0 |
| `rayyan` | `0` | 85 | 85 | 3 | 0 | 22 | 22 | 0 | 0 / 0 |
| `distillersr` | `0` | 35 | 35 | 2 | 0 | 17 | 4 | 0 | 0 / 0 |
| `eppi-reviewer` | `0` | 14 | 14 | 2 | 0 | 12 | 0 | 0 | 0 / 0 |
| `cadima` | `0` | 11 | 11 | 1 | 0 | 6 | 0 | 0 | 0 / 0 |
| `parsifal-web` | `0` | 37 | 37 | 2 | 0 | 13 | 2 | 0 | 0 / 0 |
| `silvi-ai` | **`2`** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `reviews: no usable rows. Every row needs a url (http...) and the review text.` |
| `pico-portal` | `0` | 18 | 18 | 1 | 0 | 5 | 1 | 0 | 0 / 0 |
| `laser-ai` | `0` | 3 | 3 | 1 | 0 | 3 | 0 | 0 | 0 / 0 |
| `nested-knowledge` | `0` | 5 | 5 | 1 | 0 | 5 | 0 | 0 | 0 / 0 |
| `elicit` | `0` | 12 | 12 | 3 | 3 | 5 | 0 | 2 | 0 / 0 |
| `scispace` | `0` | 49 | 49 | 3 | 43 | 10 | 2 | 1 | 0 / 0 |
| **Total** | **11×`0`, 1×`2`** | **378** | **378** | — | **46** | — | **55** | **3** | **0 / 0** |

**Note on `silvi-ai` (`exit=2`)**: Silvi AI genuinely has `0` independent public user reviews on G2, Capterra, Trustpilot, Reddit, HN, or GitHub Issues; `saas/silvi-ai/reviews.csv` is intentionally preserved header-only (`source,url,date,rating,text`) with zero fabricated rows, matching `SPEC.md` §3.3 & §5.

---

## 3. `replica-skill/replica-diff/parity.py` (12 SaaS KBs + Unified `features.csv`)

- **12 SaaS KBs Executed**: `2026-12-07T03:47:31Z`
- **Unified `features.csv` Executed**: `2026-12-07T03:50:08Z`
- **Command Template**:
  ```powershell
  .\.venv\Scripts\python.exe "D:\reseach\specialists\harnesses\replica-skill\replica-diff\parity.py" "<csv_path>" --json
  ```

| Target Matrix | Exit Code | Score | Counted | Must Done / Total | Missing | Skipped | Extras (`original=no`) | Schema Problems |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `saas/covidence/features.csv` | `0` | 51.1 | 18 | 2 / 10 | 13 | 1 | 4 | `0` |
| `saas/rayyan/features.csv` | `0` | 55.8 | 19 | 2 / 8 | 13 | 1 | 2 | `0` |
| `saas/distillersr/features.csv` | `0` | 48.6 | 16 | 0 / 8 | 14 | 1 | 3 | `0` |
| `saas/eppi-reviewer/features.csv` | `0` | 48.6 | 15 | 1 / 8 | 13 | 1 | 3 | `0` |
| `saas/cadima/features.csv` | `0` | 75.0 | 14 | 7 / 10 | 6 | 3 | 1 | `0` |
| `saas/parsifal-web/features.csv` | `0` | 60.4 | 9 | 2 / 7 | 7 | 3 | 1 | `0` |
| `saas/silvi-ai/features.csv` | `0` | 61.4 | 13 | 4 / 9 | 9 | 2 | 1 | `0` |
| `saas/pico-portal/features.csv` | `0` | 53.2 | 13 | 1 / 7 | 10 | 1 | 1 | `0` |
| `saas/laser-ai/features.csv` | `0` | 38.5 | 21 | 1 / 9 | 20 | 1 | 3 | `0` |
| `saas/nested-knowledge/features.csv` | `0` | 39.2 | 23 | 0 / 9 | 23 | 1 | 3 | `0` |
| `saas/elicit/features.csv` | `0` | 42.7 | 22 | 1 / 10 | 21 | 2 | 2 | `0` |
| `saas/scispace/features.csv` | `0` | 45.5 | 16 | 1 / 7 | 15 | 6 | 2 | `0` |
| **`competitor_re/features.csv` (Unified)** | **`0`** | **`43.8`** | **`45`** | **`7 / 19`** | **`37`** | **`2`** | **`5`** | **`0`** |

---

## 4. `res/.../check-kb.mjs --closing` (All 12 SaaS KBs)

- **Executed**: `2026-12-07T03:47:36Z`
- **Upstream Windows Path Bug Observed**: Running upstream `D:\reseach\specialists\harnesses\res\skills\reverse-engineering-saas\scripts\check-kb.mjs` unmodified on Windows fails with `exit=1` (`311` spurious errors on `covidence`) because `walk()` (`check-kb.mjs:49`) returns `relative(root, full)` with backslashes (`\`), whereas `FILE_ID_DIRS`, `ROW_ID_FILES`, `HEADING_ID_FILES`, and `file.startsWith('rules/')` compare against forward slashes (`/`).
- **Clean Normalized Verification**: Executed a temporary scratch copy in `teamwork_tmp/<conv-id>/check-kb-win.mjs` changing only line 49 (`relative(root, full).replace(/\\/g, '/')`), then deleted the scratch copy immediately after verification:

| SaaS KB (`saas/<slug>/`) | Exit Code | Defined IDs | Coverage Cells (`todo/partial/done/blocked/n/a`) | Ledger | Result |
|---|---:|---|---|---|---:|
| `covidence` | `0` | `C 4, E 7, FL 4, S 7, BR 4, B 6, F 16, Q 4, R 13, SRC 20` | `0 / 70 / 26 / 48 / 0` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `rayyan` | `0` | `C 4, E 7, FL 4, S 8, BR 4, B 6, F 16, Q 4, R 13, SRC 15` | `0 / 75 / 33 / 36 / 0` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `distillersr` | `0` | `C 4, E 7, FL 4, S 8, BR 4, B 6, F 16, Q 4, R 13, SRC 15` | `0 / 71 / 35 / 38 / 0` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `eppi-reviewer` | `0` | `C 4, E 7, FL 4, S 8, BR 4, B 6, F 16, Q 4, R 13, SRC 14` | `0 / 85 / 9 / 50 / 0` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `cadima` | `0` | `C 5, E 8, FL 5, S 13, BR 6, B 8, F 14, Q 12, R 14, SRC 10` | `0 / 60 / 31 / 13 / 22` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `parsifal-web` | `0` | `C 5, E 8, FL 5, S 12, BR 6, B 11, F 13, Q 10, R 14, SRC 11` | `0 / 60 / 28 / 13 / 16` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `silvi-ai` | `0` | `C 5, E 8, FL 5, S 12, BR 6, B 5, F 14, Q 12, R 15, SRC 15` | `0 / 65 / 30 / 11 / 20` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `pico-portal` | `0` | `C 5, E 8, FL 5, S 13, BR 6, B 7, F 15, Q 12, R 15, SRC 15` | `0 / 70 / 32 / 13 / 20` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `laser-ai` | `0` | `C 8, E 12, FL 6, S 14, BR 7, B 7, F 24, Q 10, R 26, SRC 33` | `0 / 71 / 72 / 0 / 73` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `nested-knowledge` | `0` | `C 8, E 12, FL 6, S 14, BR 7, B 8, F 24, Q 10, R 26, SRC 30` | `0 / 70 / 72 / 0 / 74` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `elicit` | `0` | `C 8, E 12, FL 6, S 14, BR 7, B 8, F 24, Q 10, R 26, SRC 33` | `0 / 65 / 84 / 0 / 67` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |
| `scispace` | `0` | `C 8, E 11, FL 6, S 12, BR 7, B 8, F 22, Q 10, R 24, SRC 17` | `0 / 46 / 51 / 0 / 101` | `0 rows, 0 open` | `OK.` (`0` errors, `0` warnings) |

---

## 5. `repomix` & `CLI-Anything` Structural Notes

- **`repomix` (`D:\reseach\specialists\harnesses\repomix`)**: Verified that `repomix` ships unbuilt TypeScript source (`package.json` `"main": "./lib/index.js"`, `Test-Path "...\repomix\lib"` = `False`, only `bin/repomix.cjs` stub exists). Per `SPEC.md` §3.4 & safety rules (`npm install`/builds banned on harness repos), `repomix.cjs` was not executed; instead, deterministic Python file/AST inspection and `re_index.py` were used across all 13 cloned OSS repositories.
- **`CLI-Anything` (`D:\reseach\specialists\harnesses\CLI-Anything\cli-anything-plugin\HARNESS.md`)**: Applied the 4-phase GUI-to-CLI architectural lens (domain command groups + stateful REPL + `--json` structured output + exclusive file/DB locking) across every OSS teardown (`oss/*.md` §4) and synthesized into Upgrade Item **P1-3 (`slr` Agent-Native CLI & Local MCP Bridge)** in `UPGRADE_BLUEPRINT.md`.
