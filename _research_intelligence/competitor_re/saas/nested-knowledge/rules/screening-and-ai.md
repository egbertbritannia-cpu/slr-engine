# Rules: Screening, AI Screeners & Adjudication

### R-007 Switching screening mode back from Dual discards un-adjudicated decisions
- Given a Nest configured in `Dual` or `Dual Two-Pass` screening mode
- When an admin switches the setting back to `Standard` or `Two-Pass` screening
- Then only finalized adjudicated decisions are preserved; all records lacking an adjudicated Include/Exclude decision revert to `Unscreened` and individual screener decisions are lost
- Evidence: [doc SRC-007]
- Feature: F-006 · Screen: S-014

### R-008 Dual screening hides peer full-text upload status by default to prevent bias
- Given a Nest in `Dual` screening mode (`S-008`)
- When Reviewer 1 has uploaded a full-text PDF for a record
- Then Reviewer 2 sees a `Show Anyways` toggle instead of the upload status/PDF by default so awareness of peer effort does not bias screening decisions
- Evidence: [doc SRC-007]
- Feature: F-006 · Screen: S-008

### R-009 RoboPICO highlighting persists off globally per user until re-enabled (except Search Exploration)
- Given `RoboPICO` (GPL RobotReviewer NER fork) is enabled by default in `S-008`
- When a reviewer toggles `RoboPICO` off during screening
- Then it remains off across the screening queue and `Study Inspector` until toggled back on, whereas `Search Exploration` always invokes RoboPICO on `Refresh Exploration`
- Evidence: [doc SRC-011]
- Feature: F-007 · Screen: S-008

### R-010 Robot Screener requires >=50 adjudicated decisions (>=10 inclusions) before filling Dual 2nd seat
- Given a Nest in `Dual` screening mode (`S-008`)
- When fewer than `50` records have been adjudicated OR fewer than `10` records have been advanced/included
- Then `Robot Screener` cannot be switched on; once thresholds are met, it trains per-nest on metadata, age, page count, n-grams, OpenAI `ada-002` embeddings, and Scite citations to replace one human reviewer on abstracts only
- Evidence: [doc SRC-001], [doc SRC-002], [doc SRC-007], [doc SRC-011]
- Feature: F-008 · Screen: S-008

### R-011 Smart Screener caps generation at 5,000 abstracts / 1,000 full texts and supports Thresholding
- Given configured Criteria-Based Screening questions in `S-007`
- When running `Smart Screener`
- Then generation is capped at `5,000` abstracts or `1,000` full texts per run (with `Annotations Required` on by default), and in Single mode users can bulk-apply decisions via `Thresholding` (`>= N` Yes answers) with live preview
- Evidence: [doc SRC-003]
- Feature: F-009 · Screen: S-007

### R-012 Smart Screener in Dual mode requires ALL criteria answered Yes to advance/include
- Given `Smart Screener` replaces the second reviewer in `Dual` mode (`S-008`)
- When `Smart Screener` evaluates a record
- Then it advances (abstract) or includes (full text) *only* if every configured criterion is answered `Yes`, after which records with one human decision enter human Admin `Adjudicate Screening`
- Evidence: [doc SRC-003]
- Feature: F-009 · Screen: S-008

### R-013 Dual Adjudication requires Admin role and supports `Any`/`Exact`/`Shared` Auto-Adjudicate
- Given records have received two independent screening calls in `S-008`
- When an Administrator opens `Adjudicate Screening` and runs `Auto-adjudicate`
- Then unanimous Includes/Excludes resolve automatically per selected rule (`Any` exclusion reason, `Exact` same reason, or `Shared` parent exclusion reason), while disagreements require manual Admin adjudication
- Evidence: [doc SRC-007]
- Feature: F-010 · Screen: S-008

### R-014 Live Cohen's kappa calculates pairwise inter-rater reliability across passes
- Given Dual Screening has recorded decisions from multiple reviewers
- When a user opens `Activity -> Screening Agreement` (`S-004`)
- Then live Cohen's $\kappa$ is displayed for selectable reviewer pairs and separated by Abstract vs Full-Text pass in `Dual Two-Pass` mode
- Evidence: [doc SRC-014]
- Feature: F-010 · Screen: S-004
