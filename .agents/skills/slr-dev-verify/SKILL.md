---
name: slr-dev-verify
description: >-
  Run Windows verification gates for slr-engine: isolated unit tests, core scale/recovery/compatibility suites,
  offline AI tests, Playwright E2E checks, Windows distribution packaging, and workspace harness integrity checks.
---

# SLR-Engine Verification & Packaging Runbook

Use this skill whenever verifying changes in `slr-engine` on Windows (`PowerShell 5.1`, `.venv` Python `3.11`).

## 1. Environment Setup (Always Isolate Temp & Cache)

Never write into `.pytest_cache` (locked ACLs) or `%USERPROFILE%\SLR-Engine` (real user data).

```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location) ".venv\playwright-browsers"
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$bt = Join-Path (Resolve-Path "tmp").Path ("pytest-" + [guid]::NewGuid().ToString("N"))
```

## 2. Targeted Verification Commands

- **Harness & Memory Integrity Gate** (`.agents/skills/slr-dev-verify/scripts/verify_harness.py` + `_research_intelligence/checkpoints/check_staleness.py`):
  ```powershell
  .\.venv\Scripts\python.exe .agents/skills/slr-dev-verify/scripts/verify_harness.py
  .\.venv\Scripts\python.exe _research_intelligence/checkpoints/check_staleness.py
  ```
- **Fast Unit Suite** (includes `tests/unit/core/test_harness_layout.py` & `tests/unit/ui/test_mac_distribution.py`):
  ```powershell
  .\.venv\Scripts\python.exe -m pytest tests/unit -p no:cacheprovider --basetemp $bt -v
  ```
- **Core Scale, Crash-Recovery & Schema Compatibility** (`tests/integration/core/test_scale.py`, `tests/integration/core/test_recovery.py`, `tests/integration/core/test_repository_compatibility.py`):
  ```powershell
  .\.venv\Scripts\python.exe -m pytest tests/integration/core -p no:cacheprovider --basetemp $bt -v
  ```
- **Full Offline Suite** (matches `.github/workflows/windows.yml`, excludes `@pytest.mark.live`):
  ```powershell
  .\.venv\Scripts\python.exe -m pytest -m "not live" -p no:cacheprovider --basetemp $bt -v
  ```
- **Windows Release Packaging Check** (`scripts/package.ps1`):
  Run `tests/unit/ui/test_mac_distribution.py` so temporary test ZIPs and `.sha256` files in `dist/` are cleaned up automatically.

## 3. Completion Gate

Before reporting success:
1. Confirm exact pytest pass/fail/deselected counts from the command output.
2. Confirm `git status --short` shows no stray files inside `src/`, `dist/`, or real data directories.
3. Never run `git commit` or `git push` unless explicitly instructed by the user.
