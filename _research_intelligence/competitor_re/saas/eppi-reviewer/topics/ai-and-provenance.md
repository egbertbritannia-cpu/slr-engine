# AI Architecture & Provenance: EPPI-Reviewer

1. **Multi-Generation ML + LLM Toolkit**:
   - **Priority Screening + Stopping Criteria**: Classical active-learning queue prioritization paired with formal statistical stopping thresholds (`[doc SRC-003]`).
   - **Check Screening, Classifiers & Clustering**: ML screening verification, custom review classifiers, and hierarchical text-mining auto-clustering (`[doc SRC-003]`).
   - **Automated Coding with LLMs (`V6.18.0.0` - `V6.18.1.0`)**: LLM-assisted coding across expanded frontier/open models (`GPT 5.6 terra`, `GPT 5.6 luna`, `Claude Fable 5`, `Claude Haiku 4.5`, `Llama 3.3`), paired with built-in **Evaluate LLM** accuracy benchmarking (`[doc SRC-004]`, `[doc SRC-005]`).
2. **License & Transparency Boundary**: Although `ER4` UI/business logic is public under `FSL-1.1-MIT`, EPPI-Reviewer's ML components remain closed source (`[doc SRC-008]`), and cloud LLMs require data transit outside the user's machine (hosted in EU Azure `[doc SRC-002]`), contrasting with `slr-engine`'s 100% local Ollama + `ai_*` staging + normalized substring provenance (`evidence.py`).

## Not tested
- Exact prompt engineering and confidence thresholding inside `Evaluate LLM` (`Q-004`).
