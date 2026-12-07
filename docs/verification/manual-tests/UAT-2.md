# User Acceptance Test Report: UAT #2

| Field | Value |
| --- | --- |
| Validation goal | Job seekers can upload their own resume, review job recommendations, and find skill gaps with little or no help, and are satisfied with the results (Validation plan, UAT #2) |
| Date run | 2026-12-05 (sessions); survey responses recorded 2026-12-06 |
| System under test | Hosted deployment at https://jobrec.thecoolsite.org (deployed revision not recorded) |
| Observers | Not recorded in the session notes |
| Survey | [UAT #2 survey responses](https://docs.google.com/spreadsheets/d/1hfKD4E3_CwnzEzmfSk6Dx9Zs7xn11tz_2JZ-q00By7A/edit?usp=sharing) |
| Verdict | **Incomplete.** The time and no-assistance targets were met. The survey did not ask the plan's acceptance questions, and the jobs 3 of 5 participants reviewed could not be traced to JobRec's listings, so the satisfaction criteria are not evaluated. Follow-up: [#253](https://github.com/Work-At-JobRec/JobRec/issues/253) |

## Preparation

- Broader job data for participants outside software: [#195](https://github.com/Work-At-JobRec/JobRec/issues/195), fixed by [#198](https://github.com/Work-At-JobRec/JobRec/pull/198), added the Jobicy board, which lists jobs from every industry. In the 2026-11-19 validation scrape, Jobicy added 200 jobs from 105 companies, 122 of them outside software and IT (Sales 40, Marketing 14, Finance 11, Customer Support 10, HR 8).
- Listing quality checked before the sessions: the same scrape stored 2,022 listings from 6 sources with no missing required fields or duplicates, and 100 of 100 sampled links resolved and matched their listing.
- Participants used their own resumes, as the validation plan requires for UAT #2 (UAT #1 used one shared sample resume).

## Participants

Last names are omitted at some participants' request.

| ID | Participant | Why they represent our users |
| --- | --- | --- |
| UAT2-01 | Jing | CS major looking for a job after graduating next year |
| UAT2-02 | Samira | Medical student looking for a job after graduating next semester |
| UAT2-03 | Jack | Business major looking for internships or entry-level roles |
| UAT2-04 | Matt | Mechanical engineering student looking for full-time roles after graduating |
| UAT2-05 | Arjun | Data engineering student looking for full-time data analyst roles after graduating next semester |

## Test script

1. Upload their own resume and check whether JobRec captured the three skills that matter most to them.
2. Open the recommendations and check three jobs, in order.
3. For each job, decide whether it meets their firm requirements and matches the work they want, and whether they would shortlist it.
4. Check one skill JobRec marked as missing against the posting.
5. Fill out the survey.

## Results

| ID | Time | Help needed? | Skills captured (of 3) | Jobs checked | Met requirements / shortlisted (of 3) | Traceable to JobRec listings? |
| --- | --- | --- | --- | --- | --- | --- |
| UAT2-01 | 1:30 | No | 3 | 3 Stripe roles (data analyst intern, two backend engineer) | 2 / 1 | Yes (Stripe is a JobRec source) |
| UAT2-02 | 1:45 | No | 3 | ScribeAmerica, Indiana University, IU Health Arnett Hospital | 3 / 2 | No |
| UAT2-03 | 1:29 | No | 3 | Meridian Retail Group, Northfield Distribution, Summit Financial Partners | 2 / 2 | No |
| UAT2-04 | 1:41 | No | 3 | FreeForm, Formlabs, Mach Industries | 1 (1 unclear) / 2 | No |
| UAT2-05 | 1:50 | No | 3 | 3 Stripe roles (data analyst, data analyst intern, data scientist) | 3 / 3 | Yes |

**Traceability check.** Production scrapes six sources: Stripe, Figma, Cloudflare and Palantir job boards, NVIDIA's Workday site, and Jobicy, which lists remote jobs only (`app/jobrec/job_sources.json`). The employers named by UAT2-02, -03 and -04 are not among them, and their roles are mostly on-site, so their recommendation answers are not counted below until #253 confirms what those participants were shown.

Quotes from the traceable sessions:
- UAT2-05: "I kept all the job listings because I thought they matched well with my current skills."
- UAT2-01, on a skill marked missing: JobRec listed AI-assisted development as missing although the resume mentions Cursor, Claude and AI agents.

## Success criteria (Validation plan, UAT #2)

| Criterion | Target | Result | Met? |
| --- | --- | --- | --- |
| Workflow completion time | Under 2 minutes | 5 of 5 under 2 minutes; mean 1:39, slowest 1:50 | Yes |
| Not confused during the process | At least 80% | Question not asked. Related evidence: 5 of 5 completed without help | Not measured |
| Recommendations make sense | At least 80% | Question not asked. Traceable sessions: UAT2-01 2 of 3 jobs met their requirements, UAT2-05 3 of 3 | Not measured |
| Interface feels intuitive | At least 80% | Question not asked. UAT2-01 asked for "more intuitive user experience for frontend"; UAT2-05 said the site "flowed nice" | Not measured |
| Navigation, recommendation and likelihood-of-use ratings | Mean at least 3.5/5 each | Rating questions not asked | Not measured |
| SUS score (NF-07) | At least 80 | SUS statements not included | Not measured |

Skill extraction, which is not a plan criterion: all 5 participants said JobRec captured all three of their most important skills.

## Findings and follow-up

| Finding | Source | Severity | Issue |
| --- | --- | --- | --- |
| The survey did not include the plan's acceptance questions or the SUS statements, so most criteria could not be evaluated | Survey review | High (blocks the validation result) | [#253](https://github.com/Work-At-JobRec/JobRec/issues/253) |
| Jobs reviewed by UAT2-02, -03 and -04 are not from JobRec's sources | Traceability check | High (results can't be attributed to JobRec) | [#253](https://github.com/Work-At-JobRec/JobRec/issues/253) |
| A skill on the resume (AI-assisted development tools) was shown as missing | UAT2-01 | Medium | [#253](https://github.com/Work-At-JobRec/JobRec/issues/253) |
| Hard limits (years of experience, graduation date) aren't distinguished from preferences; request to split required and preferred skills | UAT2-03, UAT2-04 (unverified) | Medium | [#253](https://github.com/Work-At-JobRec/JobRec/issues/253) |
| Compatibility scores need work | UAT2-02 (unverified) | Low | [#197](https://github.com/Work-At-JobRec/JobRec/issues/197) |

## Comparison with UAT #1 (2026-10-30)

- **Time:** in UAT #1, 2 of 5 participants finished under 2 minutes (1:30 to 2:30). In UAT #2, all 5 did.
- **Assistance:** in UAT #1, 2 participants were unsure whether their resume had uploaded. In UAT #2, nobody needed help, which is consistent with the upload feedback added in [#166](https://github.com/Work-At-JobRec/JobRec/issues/166).
- **Kind of feedback:** UAT #1 feedback was about the interface (upload state, location search, where skills appear). UAT #2 feedback was about recommendation quality: seniority limits, required versus preferred skills, and a skill marked missing that the resume covers.
- **Method:** UAT #1 used the plan's survey and a shared sample resume. UAT #2 used participants' own resumes but a different survey, so the two rounds' satisfaction results can't be compared.

## Before the final presentation (2026-12-11)

Due Tuesday, 2026-12-08.

- Rerun the sessions with the plan's survey questions and the SUS statements, recording the deployed revision and each recommended job's link, so every answer can be traced to a stored listing.
- Reproduce the reported recommendation issues against current listings and file confirmed defects ([#253](https://github.com/Work-At-JobRec/JobRec/issues/253)).
- Update this report with the rerun results and the success-criteria verdict.
