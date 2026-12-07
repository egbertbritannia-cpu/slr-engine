# Rules — Screening & Full-Text Acquisition (`elicit`)

### R-007: Setup context propagates into AI screening and column suggestions
- **Given**: A researcher enters a 2–3 sentence research question and PICO/study-design Additional Context on Setup (`S-002`) `[doc SRC-004]`.
- **When**: Elicit initializes Abstract Screening (`S-004`) and Extraction (`S-006`) `[doc SRC-004]`.
- **Then**: Elicit auto-suggests screening criteria and extraction columns conditioned on that Setup context, updating suggestions if Setup changes `[doc SRC-004]`.

### R-008: Stage-isolated criteria between Abstract and Full-Text Screening
- **Given**: Abstract Screening completes on candidate records `[doc SRC-005]`.
- **When**: The researcher activates optional Full-Text Screening (`S-005`) `[doc SRC-005]`.
- **Then**: The researcher defines either refined or completely independent eligibility criteria applied solely against full-text papers `[doc SRC-005]`.

### R-009: Abstract screening serves as AI-first triage with human audit
- **Given**: A Systematic Review executes `executionStage: screening_abstract` `[doc SRC-003]` `[doc SRC-004]`.
- **When**: All candidate abstracts are scored against every criterion `[doc SRC-004]`.
- **Then**: Elicit outputs per-criterion pass/fail reasoning and an overall verdict for human inspection (`S-004`), though empirical replications note a false-positive skew and only ~33%–39% end-to-end sensitivity if upstream search misses papers `[doc SRC-028]` `[doc SRC-030]` `[inf] Q-002`.

### R-010: Single-criterion failure triggers full-text exclusion with verbatim quote
- **Given**: A paper reaches `"Evaluate full-text screening"` with $N$ eligibility criteria `[doc SRC-005]`.
- **When**: The paper fails *any one* criterion against its full PDF text `[doc SRC-005]`.
- **Then**: Elicit excludes the paper and binds the exact supporting verbatim quote from the full text to the exclusion decision `[doc SRC-005]`.

### R-011: Browser Extension institutional PDF fetch keeps credentials local
- **Given**: A Pro+ researcher enables the Elicit Chrome/Edge Extension (`S-013`) with active university logins or an EZProxy URL `[doc SRC-024]`.
- **When**: Full-Text Screening or Extraction encounters paywalled papers lacking open-access PDFs `[doc SRC-024]`.
- **Then**: The extension fetches accessible PDFs directly inside the user's browser session and uploads PDF bytes to Elicit without ever transmitting institutional usernames/passwords or cookies (`+30pp` average yield) `[doc SRC-024]`.

### R-012: Enterprise-only dual independent human screening
- **Given**: A team needs blinded dual-reviewer screening workflows `[doc SRC-002]`.
- **When**: The workspace is on Basic, Plus, Pro, or Scale `[doc SRC-002]`.
- **Then**: Dual review is unavailable; independent dual screening is unlocked exclusively on custom Enterprise plans `[doc SRC-002]` `[inf] Q-006`.
