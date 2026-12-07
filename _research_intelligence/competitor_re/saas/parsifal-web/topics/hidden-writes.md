# Topic: Hidden Writes & Destructive Side Effects
Features: F-003, F-004, F-010 · Status: draft

## Summary
User bug reports document three severe unexpected writes on `parsif.al`:
1. Clicking `Suggested search string` clears/overwrites the user's saved search string (`#132`) (`[doc SRC-009]`).
2. Deleting a Quality Assessment question deletes Data Extraction records (`#133`) (`[doc SRC-009]`).
3. Concurrent/duplicate submissions create duplicate `DataExtraction` rows that corrupt `.xlsx` exports (`#162`) (`[doc SRC-009]`).

## Not tested
- Exact autosave vs form-submit behavior in Conducting tabs (`Q-002`).
