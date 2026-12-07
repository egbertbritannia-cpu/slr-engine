# Open questions

| ID | Question | Why it matters | How to answer | Status |
|---|---|---|---|---|
| Q-001 | Does Covidence expose any native keyboard shortcuts in T&A screening without third-party Tampermonkey scripts? | Users on Reddit report writing Tampermonkey scripts for keyboard shortcuts (`B-002`). | Inspect live DOM event listeners in an authorized L1 account. | open |
| Q-002 | What exact primary key types (UUID vs auto-increment integer) and normalized JSON structures back Extraction 2 forms? | Guides relational vs JSONB schema design for `slr-engine`. | Observe network XHR payloads in an authorized L1 account. | open |
| Q-003 | What are the exact internal REST endpoints and payload shapes for `app.covidence.org`? | Needed only if replicating interactive SPA endpoints. | Record XHR calls via `api-shapes.js` in an L1 session. | open |
| Q-004 | What exact CSS color/typography tokens and WCAG contrast ratios are used in `app.covidence.org`? | Reference for UI polish (though `slr-engine` uses Classic Mac System 7 theme). | Run `tokens.js` in an L1 session. | open |
