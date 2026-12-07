# FL-001 Subscription Setup, Import & Deduplication Flow

```
[S-001] Account Manager: £10/mo user (+ £35/mo shareable review if >1 user)
   v
[S-002] Import RIS / Zotero / OpenAlex (V6.18 coverage eval) + log search
   v
[S-002] Automated Duplicate Check (or Manual Duplicates group curation)
   '-- Note: Heavy SQL IO path migrated from Azure SQL MI back to SQL VM (2024-25)
```
Source: `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`, `[doc SRC-006]`.

## Step Details
1. Single-user reviews only require the `£10/mo` user fee; adding collaborators requires upgrading each review to `£35/mo` shareable (`[doc SRC-001]`).
2. V6.18.0.0 added built-in OpenAlex coverage evaluation alongside Zotero sync and RIS import (`[doc SRC-003]`, `[doc SRC-005]`).
3. Deduplication queries touch large corpus subsets, motivating EPPI-Centre's exit from Azure SQL Managed Instance back to SQL VMs (`[doc SRC-006]`).

## Not tested
- Zotero rate-limit/API conflict recovery (`Q-002`).
