# FL-001 Search Import & Duplicate Resolution Flow

```
[S-002] GET /reviews/{id}/searches/new (presigned S3 creds)
   |--> Direct HTTP POST multipart file to AWS S3 bucket
   |--> POST /reviews/{id}/searches {s3_key, original_filename}
   v
[S-003] Async parse & duplicate similarity scoring
   |-- Free plan: Manual review -> PATCH /duplicates/{article_id}
   '-- Essential+ plan: Systematic Auto-Resolver auto-merges high-confidence pairs
```
Source: `[doc SRC-001]`, `[doc SRC-005]`.

## Step Details
1. Client requests S3 upload policy from `/searches/new` and uploads raw RIS/BibTeX/CSV directly to S3, decoupling web worker timeouts from large corpus uploads (`[doc SRC-005]`).
2. Rayyan parses records into `Article` rows and surfaces duplicate candidates (`[doc SRC-005]`).
3. Essential+ subscribers unlock Systematic Auto-Resolver; Free users resolve duplicates manually (`[doc SRC-001]`).

## Not tested
- Retry behavior on corrupted UTF-8 RIS files mid-import (`Q-002`).
