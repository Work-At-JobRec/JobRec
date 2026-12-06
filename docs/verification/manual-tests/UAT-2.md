# User Acceptance Test Report: UAT #2

| Field | Value |
| --- | --- |
| Validation goal | Job seekers can sign in, build a profile from a resume, and find relevant jobs in their own field |
| Date run | [FILL: YYYY-MM-DD] |
| System under test | Hosted deployment at https://jobrec.thecoolsite.org (`main` at [FILL: commit]) |
| Observers | [FILL: team members who ran the sessions] |
| Survey | [FILL: link to survey questions / responses] |
| Verdict | [FILL: PASS / PASS with findings / FAIL] |

## Preparation

- Broader job data for participants outside software: [#195](https://github.com/Work-At-JobRec/JobRec/issues/195), fixed by [#198](https://github.com/Work-At-JobRec/JobRec/pull/198), added the Jobicy board, which lists jobs from every industry. In the 2026-11-19 validation scrape, Jobicy added 200 jobs from 105 companies, 122 of them outside software and IT (Sales 40, Marketing 14, Finance 11, Customer Support 10, HR 8).
- Listing quality checked before the sessions: the same scrape stored 2,022 listings from 6 sources with no missing required fields or duplicates, and 100 of 100 sampled links resolved and matched their listing.
- [FILL: any other preparation, e.g. test accounts, resumes]

## Participants

| ID | Participant | Why they represent our users |
| --- | --- | --- |
| UAT2-01 | [FILL] | [FILL: one sentence] |
| UAT2-02 | [FILL] | [FILL] |
| UAT2-03 | [FILL] | [FILL] |
| UAT2-04 | [FILL] | [FILL] |
| UAT2-05 | [FILL] | [FILL] |

## Test script

Each participant worked through these tasks without help. Observers recorded the time, any help needed, and comments.

1. [FILL: confirm the tasks used] Sign in, or create an account.
2. Upload a resume from the Profile page and submit it for parsing.
3. Review and edit the parsed skills.
4. Open the Jobs page and find a job that fits their field.
5. Open a listing, review the skill match, and bookmark it or follow the apply link.
6. Fill out the survey.

## Results

| ID | Time | Help needed? | Observer notes | Quote |
| --- | --- | --- | --- | --- |
| UAT2-01 | [FILL] | [FILL] | [FILL] | [FILL] |
| UAT2-02 | [FILL] | [FILL] | [FILL] | [FILL] |
| UAT2-03 | [FILL] | [FILL] | [FILL] | [FILL] |
| UAT2-04 | [FILL] | [FILL] | [FILL] | [FILL] |
| UAT2-05 | [FILL] | [FILL] | [FILL] | [FILL] |

Summary: [FILL: overall outcome and survey highlights]

## Findings and follow-up

| Finding | Severity | Issue | Plan before the final demo |
| --- | --- | --- | --- |
| [FILL] | [FILL] | [FILL: #] | [FILL] |

## Comparison with UAT #1 (2026-10-30)

- In UAT #1, participants were confused about whether their resume had uploaded, wanted to search by location, and found required skills placed too low on a listing.
- [FILL: what changed in UAT #2]
