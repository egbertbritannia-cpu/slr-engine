# Rules: Extraction Hierarchy, Ask AI & Exports

### R-011 Reviewers extract exactly one `Domain` per record, with repeating `Tabs` inside `Sets`
- Given a Risk of Bias (`S-009`) or Data Extraction (`S-010`) form configured with multiple `Domains` and `Sets`
- When assessing a study
- Then the Reviewer completes one study-type `Domain` per record while repeating questions across `Tabs` (`Outcome 1`, `Outcome 2`) inside each `Set`
- Evidence: [doc SRC-010]
- Feature: F-008, F-009 · Screen: S-009, S-010

### R-012 Required (`*`) fields gate `Completed` status despite field-level green-check autosave
- Given an open RoB (`S-009`) or Data Extraction (`S-010`) form
- When entering answers
- Then each question autosaves individually (checkmark turns green), but clicking `Completed` fails with a checklist Warning dialog until all red-asterisk `Is Required` fields are filled
- Evidence: [doc SRC-010]
- Feature: F-008, F-009 · Screen: S-009, S-010

### R-013 `Ask AI` batch execution on RoB and Data Extraction requires contacting Support
- Given `Enable AI Query` toggled ON with prompts verified on questions in `S-009` or `S-010`
- When the team is ready to run LLM queries across included articles
- Then the user must email/contact Support (`Contact Us`) with their project number for the system to execute the batch
- Evidence: [doc SRC-010]
- Feature: F-010 · Screen: S-009, S-010

### R-014 Free academic access restricts `Ask AI` and support; Individual limits single-user tier to 10,000 articles
- Given a user registering with a work/school email on the Free tier or Individual plans (`S-001`, `S-002`)
- When accessing `Ask AI` or uploading >10,000 articles on Individual Free/Single
- Then Free enterprise access restricts `Ask AI` and support, while Individual Free ($0/14d) and Single User ($29/mo) cap at 10,000 articles
- Evidence: [doc SRC-002]
- Feature: F-001, F-010, F-014 · Screen: S-001, S-013

### R-015 Downloads dispatch asynchronously to registered email and `Export Dashboard` with adjudication mode filter
- Given a user requesting `Risk of Bias`, `Data Extraction`, `Citations`, or `Snowball Report` in `S-012`
- When triggering `Export`
- Then RoB/Extraction exports prompt for `All User Extractions` vs `Adjudicated Answers Only`, queuing the file to both email and `Export Dashboard`
- Evidence: [doc SRC-011]
- Feature: F-012 · Screen: S-012
