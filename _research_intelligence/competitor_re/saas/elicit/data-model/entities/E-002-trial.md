# E-002: Trial

- **Schema Name**: `Trial` `[doc SRC-003]`
- **Purpose**: Clinical trial record returned by `POST /search/trials` from ClinicalTrials.gov (`545k` trials) `[doc SRC-003]` `[doc SRC-021]`.
- **Key Fields**:
  - `nctId` (`string`), `title` (`string`), `summary` (`string | null`), `url` (`string`) `[doc SRC-003]`.
  - `overallStatus` (`string | null`), `phase` (`array`), `studyType` (`string | null`), `enrollmentCount` (`integer | null`) `[doc SRC-003]`.
  - `conditions` (`array`), `interventions` (`array`), `leadSponsor` (`string | null`), `hasResults` (`boolean | null`) `[doc SRC-003]`.
  - `startDate`, `primaryCompletionDate`, `completionDate` (`string | null`), `lastUpdatedYear` (`integer | null`) `[doc SRC-003]`.
- **Relationships**: Gathered alongside `Paper` (`E-001`) inside Systematic Review multi-tab Gather (`S-003`) `[doc SRC-006]`.
