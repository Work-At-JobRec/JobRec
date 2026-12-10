# Ad-hoc Manual Test Session · Sharvari Deshpande

| Field | Value |
| --- | --- |
| Date | 2026-12-07 |
| Tester | Sharvari Deshpande |
| System under test | Hosted site https://jobrec.thecoolsite.org |
| Environment | macOS, Chrome, logged-in test account |
| Test input | John Boilermaker sample resume (PDF) |
| Approach | Exploratory testing alongside the TC-033 rerun: after the scripted steps, I reviewed the parsed profile and the recommended jobs for anything that looked wrong to a user. |

## What I tried

| # | Area | What I did | Expected | What happened | Result | Issue |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Resume upload | Uploaded the PDF from the Profile page with the Network tab open | Upload succeeds | `upload` returned 200, and the `profile` polling requests all returned 200 | PASS | Confirms #176 fix |
| 2 | Parsed profile | Compared the filled profile with the resume | Education, work experience and skills filled in | Education, Work Experience and 9 skills filled in. Projects was empty. | PASS | |
| 3 | Compatibility score vs. skill match | Compared each job's compatibility score with its "x out of y skills match" line | Score agrees with the skill count | "Backend Engineer, Developer & End-user Experience Platform" (Stripe) shows 35% with "0 out of 15 skills match" | **FAIL** | [#263](https://github.com/Work-At-JobRec/JobRec/issues/263) |
| 4 | Listing age | Checked the posting age of the top recommendations | Recent listings ranked first, very old ones pruned or ranked lower | "Backend Engineer, Core Technology" (Stripe), posted 906 days ago, is ranked #1 | **FAIL** | [#264](https://github.com/Work-At-JobRec/JobRec/issues/264) |
| 5 | Recommendation relevance | Compared the top jobs with the profile's field | Hardware/ASIC profile gets hardware-related jobs near the top | Top jobs were backend software roles with low scores (39%, 35%) | Observation | Matches the low-score known issue in the README |

## Defects found

| Issue | Title | Status |
| --- | --- | --- |
| [#263](https://github.com/Work-At-JobRec/JobRec/issues/263) | Compatibility shows 35% when 0 of 15 skills match | Open |
| [#264](https://github.com/Work-At-JobRec/JobRec/issues/264) | 906-day-old listing ranked as top recommendation | Open |

## Evidence

1. Network tab with `upload` returning 200: [evidence/tc033-rerun-1-network.png](evidence/tc033-rerun-1-network.png)
2. Parsed profile: [evidence/tc033-rerun-2-profile.png](evidence/tc033-rerun-2-profile.png)
3. Jobs page showing both defects: [evidence/tc033-rerun-3-jobs.png](evidence/tc033-rerun-3-jobs.png)

## Summary

- Areas checked: resume upload, parsed profile, compatibility scores, listing age, recommendation relevance
- Passed: 2 · Failed: 2 · Observations: 1
- Defects filed: #263, #264