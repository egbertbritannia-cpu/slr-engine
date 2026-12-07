from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / ".agents" / "skills" / "slr-dev-verify" / "scripts" / "verify_harness.py"


def _load_verifier():
    assert SCRIPT.is_file(), f"Missing harness verifier script: {SCRIPT}"
    spec = importlib.util.spec_from_file_location("verify_harness", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_workspace_skills_frontmatter_and_no_hooks():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="config")
    assert not [e for e in errors if e.startswith("skill:")], errors


def test_harness_internal_paths_resolve():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="config")
    assert not [e for e in errors if e.startswith(("agents_md:", "path:"))], errors


def test_no_orphan_gitlinks_and_clean_root():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="all")
    assert not [e for e in errors if e.startswith(("git:", "root:"))], errors


def test_research_intelligence_staleness_clean():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="all")
    assert not [e for e in errors if e.startswith("staleness:")], errors
