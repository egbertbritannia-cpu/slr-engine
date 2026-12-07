# FL-003: Parallel Research Agent & AI Writer Citation Loop

- **Goal**: Launch specialized agents (`Deep Research`, `Biomedical`), optionally run `8`–`16` parallel tabs (`Advanced`/`Max`), and draft cited text into AI Writer / MS Word Track Changes `[doc SRC-002]` `[doc SRC-006]` `[doc SRC-010]`.
- **Screens**: `S-001` -> `S-005` -> `S-006`
- **Steps**:
  1. User selects model tier (`Lite`, `Pro`, `Expert`, `Max Thinking`) and launches an agent from `S-005` (`R-010`, `R-011`) `[doc SRC-002]` `[doc SRC-010]`.
  2. `C-005` executes multi-step search/synthesis, burning Agent credits (`R-012`, `R-022`); multi-hour runs risk exhausting `1,200`–`3,000+` credits mid-task (`6a7b3c7a...`, `6a29c141...`) `[doc SRC-016]`.
  3. `Advanced+` users run up to `8` (`Max: 16`) parallel chats (`R-013`) and generate citation-verified reports (`R-014`) `[doc SRC-002]`.
  4. User transfers findings into `S-006` AI Writer or MS Word Track Changes (`R-015`, `[inf] Q-005`) `[doc SRC-006]`.

## Not tested
Live failure recovery when an agent window stalls after spending `3,000+` credits (`6a7b3c7a...`) was not reproduced.
