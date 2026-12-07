# Parity Assessment — SciSpace vs `slr-engine`

Verified against `src/slr_engine/` modules (`core/`, `workflows/`, `ai/`, `ui/`) and quantified in `features.csv` via `parity.py`:

## Where `slr-engine` Trails SciSpace
- **PDF Copilot & Bounding-Box Equation/Table Snipping (`F-006`, `F-007`)**: SciSpace excels at interactive PDF reading, highlight Q&A, and visual math/table snipping (`SRC-005`, `SRC-017`); `slr-engine` (`documents.py`, `SCR-05`) extracts plain text via PyMuPDF without interactive PDF snipping `[doc SRC-005]` `[doc SRC-017]`.
- **Multi-Database Query Translation (`F-004`)**: SciSpace's SLR assistant formats queries across Google Scholar, PubMed, and arXiv (`SRC-003`); `slr-engine` (`source_adapters.py`, `boolean_ast.py`) adapts OpenAlex + Semantic Scholar natively `[doc SRC-003]`.
- **280M+ Corpus & Horizontal Writing/Visual Suite (`F-001`, `F-013`..`F-018`)**: SciSpace bundles AI Writer, MS Word Track Changes, Slides/Posters, Mindmaps, and AI Detector/Humanizer (`SRC-002`, `SRC-006`, `SRC-007`, `SRC-010`) `[doc SRC-002]`.

## Where `slr-engine` Already Exceeds SciSpace
- **SLR Data Export Integrity (`F-019`)**: Independent evaluators terminated SciSpace on grounds of futility due to critical export issues (`osf.io/cyu3m_v1`), whereas `slr-engine` produces deterministic, `SHA-256`-locked CSV/JSON/PRISMA exports (`exporting.py`, `snapshot.py`, `SCR-13`) with zero token fees `[doc SRC-011]` `[doc SRC-016]`.
- **Human-Gated Verbatim Provenance & Blind Cross-Check**: `slr-engine` enforces normalized verbatim substring verification (`evidence.py`) on non-`N/A` extractions and 20% blind Cohen's kappa (`crosscheck.py`), directly preventing the ungrounded/fabricated statistics reported by SciSpace reviewers (`68f6d37c...`) `[doc SRC-016]`.
- **Zero Credit Burn & Transparent Pricing**: `slr-engine` runs 100% locally on Ollama (`core/ollama.py`) with zero opaque credit exhaustion, zero `24h/<300-credit` refund traps, and zero silent renewal lockouts `[doc SRC-009]` `[doc SRC-016]`.
