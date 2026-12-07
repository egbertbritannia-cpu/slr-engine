# Phase 13 — Deterministic Reading Coverage Report (`[VERIFIED]`)

## 1. Formal Coverage Metrics

Computed deterministically by `build_indices.py` (persisted in `READING_STATE.json` and `FILE_MANIFEST.jsonl`):

- **Total Discovered Workspace Files** (excluding `_research_intelligence/`): **`30,169` files** (`2,605,565,618` bytes / `2.43 GiB`)
- **In-Scope Research & Engineering Files**: **`196` files**
- **Excluded Files (With Explicit Documented Reasons)**: **`29,973` files** (`196 + 29,973 = 30,169`)
- **Full Reading / Deterministic Binary Inspection Coverage**: `196 / 196` = **`100.0%`**
- **Semantic Analysis Coverage**: `196 / 196` = **`100.0%`**
- **Verification Coverage**: `196 / 196` = **`100.0%`**
- **Failed / Pending In-Scope Files**: **`0`**

## 2. In-Scope Breakdown (`196` Files — All `VERIFIED`)

| Category | Files | Verification Method |
|---|---:|---|
| `product_source` (`src/slr_engine/**/*.py`, `styles.css`, `FONT-NOTICE.txt`) | 65 | 100% line-by-line read + full Python AST symbol/import extraction |
| `test_suite_and_fixtures` (`tests/**/*.py` + text fixtures) | 53 | 100% line-by-line read + AST extraction |
| `test_binary_fixture` (`source.pdf`, `ai17-workspace.zip`) | 2 | PyMuPDF page/text inspection + SQLite header/table inspection (`user_version=19`) |
| `project_documentation` (`docs/**/*.md`) | 33 | 100% line-by-line read & cross-checked against `src/` and `artifacts/` |
| `experimental_and_acceptance_artifact` (`main-merge-tests.log`, `19` JSONs/XML, `2` SQLite DBs, `3` ZIPs incl. `acceptance-scripts.zip`) | 25 | 100% JSON/log read + SQLite table/row queries + in-memory reading of all `16` scripts in `acceptance-scripts.zip` |
| `project_config_and_root` (`pyproject.toml`, `README.md`, lockfiles, `.github`, `.streamlit`, `.taste-skill`) | 8 | 100% line-by-line read |
| `release_package_artifact` (`dist/*.zip` + `*.sha256`) | 6 | Deterministic `SHA-256` & ZIP manifest verification |
| `operational_script` (`scripts/*.ps1`) | 3 | 100% line-by-line read |
| `coursework_specification` (`references/coursework/week7_full_content.md`) | 1 | All `2,480 / 2,480` lines (`200,829` bytes) read |

## 3. Explicit Exclusion Ledger (`29,973` Files)

| Excluded Category | Files | Bytes | Reason |
|---|---:|---:|---|
| `.venv` | 18,524 | 1,904,996,229 | Python `3.11.16` virtual environment + secondary worktree `.venv/worktrees/slr-test-tooling` |
| `specialists` | 8,230 | 333,771,332 | 11 cloned external third-party reference repos (surveyed at repo/README level; not part of `slr-engine`) |
| `.git` | 1,825 | 30,041,565 | Git object database and packfiles |
| `skills` | 680 | 27,638,686 | 92 external agent skill directories (inventoried; not imported by `slr_engine`) |
| `excluded:auxiliary_artifact_raw_cache` | 240 | 101,164,558 | Raw API JSON/HTML caches & secondary prototype dumps (note: `1` Playwright `trace.zip` had OS `PermissionError`, logged transparently in `FILE_MANIFEST.jsonl`) |
| `paper-qa` | 216 | 92,459,371 | Cloned external PaperQA2 reference repo |
| `__pycache__/.egg-info` | 110 | 1,518,832 | Generated Python bytecode and setuptools metadata |
| `tmp` | 87 | 67,924,027 | Ephemeral test scratch directories |
| `excluded:artifact_binary_screenshot` | 46 | 9,701,954 | PNG UI/Playwright screenshots |
| `.pytest_cache` / `.superpowers` / transient WAL-SHM / fonts / corpus PDFs / HTML duplicates | 15 | 6,668,588 | Binary fonts (`FONT-NOTICE.txt` verified), 3 OA PDFs (text audited via SQLite), 2 raw LMS HTML exports duplicated by `week7_full_content.md` |
