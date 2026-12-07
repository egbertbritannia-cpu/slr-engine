# Rules — Agents, AI Writer, Visuals & Integrity Tools (`scispace`)

### R-013: Concurrent parallel agent chats capped at 8 (`Advanced`) / 16 (`Max`)
- **Given**: A user launches multiple parallel Agent tabs (`S-005`) `[doc SRC-002]`.
- **When**: Active threads reach plan concurrency limits `[doc SRC-002]`.
- **Then**: `Advanced` caps concurrency at `8` parallel chats and `Max` caps concurrency at `16` parallel chats `[doc SRC-002]`.

### R-014: Citation-verified reports gated to `Advanced` and `Max` tiers
- **Given**: A user generates automated research reports (`S-005`) `[doc SRC-002]`.
- **When**: Enhanced citation-verification checks are requested `[doc SRC-002]`.
- **Then**: `"Citation-verified reports"` are unlocked only on `Advanced` (`$70/$90`) and `Max` (`$160/$200`) plans `[doc SRC-002]`.

### R-015: AI Writer drafts cited paragraphs and syncs MS Word Track Changes
- **Given**: A user composes manuscript sections in `S-006` `[doc SRC-006]`.
- **When**: Citations are inserted or MS Word Track Changes agent mode (`Advanced+`) runs `[doc SRC-002]` `[doc SRC-006]`.
- **Then**: AI Writer attaches repository links (`C-006`) and surfaces tracked revision suggestions directly inside Microsoft Word (`[inf] Q-005`) `[doc SRC-006]`.

### R-016: Slides, Figures & Posters gated to `Advanced`+ tiers
- **Given**: A researcher needs visual presentation artifacts (`S-008`) `[doc SRC-002]` `[doc SRC-010]`.
- **When**: Slide deck, figure, or academic poster generators are invoked `[doc SRC-002]` `[doc SRC-010]`.
- **Then**: Access requires `Advanced` (`$70/$90`) or `Max` (`$160/$200`), whereas `PDF-to-mindmap` is available on general paid plans `[doc SRC-001]` `[doc SRC-002]`.

### R-017: AI Detector, Paraphraser & Humanizer bundled on `Premium+`
- **Given**: A user submits manuscript text into `S-007` `[doc SRC-002]` `[doc SRC-007]`.
- **When**: AI detection or Humanizer rewriting runs `[doc SRC-007]`.
- **Then**: SciSpace outputs heuristic AI-likeness scores and rewritten prose (`68f6d37c...` notes detector unreliability comparable to GPTZero) `[doc SRC-007]` `[doc SRC-016]`.

### R-018: Tabular & SLR export exhibits critical structural reliability defects
- **Given**: A user completes an SLR workflow (`S-004`) or matrix extraction (`S-002`) `[doc SRC-011]`.
- **When**: Full review datasets are exported via `S-010` (`C-007`) `[doc SRC-011]`.
- **Then**: Independent evaluation (`osf.io/cyu3m_v1`) encountered critical data export failures severe enough to terminate evaluation on grounds of futility (`[inf] Q-002`) `[doc SRC-011]`.
