# Feature Parity Assessment: EPPI-Reviewer vs `slr-engine`

Run `parity.py` against `features.csv` to compute live parity score (`Parity: X / 100`).
- **Where `slr-engine` already leads**: Zero subscription or per-review cost (`£0` vs `£10 + £35/mo`), offline local SQLite speed with zero multi-tenant IO throttling (`[doc SRC-006]`) or rate limits (`[doc SRC-004]`), 100% local Ollama LLMs, built-in `Evaluate LLM` analogue (`ai_evaluation_sets` leak-free benchmarks), cryptographic SHA-256 locks, and transparent Classic Mac linear UI (`SCR-00`..`SCR-13`).
- **Where EPPI-Reviewer leads**: Hierarchical coding trees with radio-button mutual exclusivity (`V6.18.1.0`), Work Distribution Wizard, statistical Stopping Criteria, line-by-line PDF coding, OpenAlex live coverage checks, built-in R meta-analysis, and `EPPI-Mapper` Evidence Gap Maps (`[doc SRC-003]`..`[doc SRC-005]`, `[doc SRC-011]`).
