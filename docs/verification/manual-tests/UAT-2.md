# User acceptance test report · UAT-2 proxy run

| Field | Record |
| --- | --- |
| Session date | December 5, 2026 according to observer notes. All five form submissions are timestamped December 6. |
| System | JobRec resume, profile and job recommendation workflow. Deployed revision was not recorded. |
| Evidence | Five proxy records, coded below. First names and the response sheet are in the course submission. |
| Verdict | Proxy exercise completed with findings. Formal target-user acceptance remains open. |

## Preparation

- Broader job data for participants outside software: [#195](https://github.com/Work-At-JobRec/JobRec/issues/195), fixed by [#198](https://github.com/Work-At-JobRec/JobRec/pull/198), added the Jobicy board, which lists jobs from every industry. In the 2026-11-19 validation scrape, Jobicy added 200 jobs from 105 companies, 122 of them outside software and IT (Sales 40, Marketing 14, Finance 11, Customer Support 10, HR 8).
- Listing quality checked before the sessions: the same scrape stored 2,022 listings from 6 sources with no missing required fields or duplicates, and 100 of 100 sampled links resolved and matched their listing.

The historical scrape above is background. It does not verify the availability of the individual jobs at the time of this exercise. The first round identified uncertainty about upload status. [Upload feedback](https://github.com/Work-At-JobRec/JobRec/pull/167) and [placeholder removal](https://github.com/Work-At-JobRec/JobRec/pull/165) preceded this exercise. No separate session-day entry checklist was provided.

## Participants and results

The five profiles represent job-search scenarios. Times are observer-recorded workflow times. The start and stop boundaries were not recorded. Each entry reported three priority skills captured and at least three recommendations. All five workflows were recorded as unassisted.

| Proxy | Search context | Time | Fits both criteria | Shortlisted | Decision evidence from survey |
| --- | --- | --- | --- | --- | --- |
| UAT2-01 | CS student seeking software or data internships | 1:30 | 1, 2 | 1 | Reported that AI tool experience may have been missed. Sponsorship and location mattered. |
| UAT2-02 | Medical student exploring clinical work | 1:45 | 1, 2, 3 | 1, 3 | Medical documentation supported the scribe match. Patient care was a plausible gap. |
| UAT2-03 | Business student targeting junior analyst roles | 1:29 | 1, 2 | 1, 2 | Inventory planning was a new search term. A senior role required five years. |
| UAT2-04 | Mechanical engineer seeking full-time work | 1:41 | 1 | 1, 2 | Job 2 was shortlisted despite unclear fit. A graduation cutoff ruled out job 3. |
| UAT2-05 | Data engineer exploring analyst roles | 1:50 | 1, 2, 3 | 1, 2, 3 | A new employer surfaced, while the role types were familiar. |

## Test script

1. Record normal job titles, firm constraints and three priority resume skills before viewing results.
2. Upload and submit a PDF. Compare the unedited profile with those skills.
3. Review the first three recommendations in order. Record role and employer, whether each meets constraints and work goals, and whether it belongs on the shortlist.
4. Explain one decision, identify any unexpected opportunity and check a reported skill gap against the posting.
5. Identify the most consequential problem and the first change to make.

## Success criteria evaluation

The following is a retrospective comparison with the revised survey guide. These thresholds were proposed and were not documented as approved before the session. The figures describe proxy records and do not establish live extraction accuracy or formal acceptance.

| Proposed measure | Target | Result | Assessment |
| --- | --- | --- | --- |
| Priority skills captured, as reported | ≥90% | 15/15 | Met in proxy records |
| At least one shortlisted job also marked as meeting both criteria | ≥90% | 5/5 | Met in proxy records |
| New shortlisted role or search term supported by a named resume skill in the explanation | ≥90% | 2/5 reported novelty. Neither explanation names a supporting skill. | Not met, 0/5 fully documented |

Across 15 decisions, 11 met both requirements, 3 failed a limit and 1 was unclear. Ten were shortlisted, including 9 that met both criteria. Mean workflow time was 99 seconds (1:39), with a range of 1:29–1:50. Completion without help does not establish absence of confusion. The original satisfaction, likelihood, intuitiveness and confusion measures were not collected. All recorded times were under two minutes, but comparability with the original timed task is unconfirmed.

## Findings and follow-up

| Finding | Priority | Tracking and proposed action before the demo |
| --- | --- | --- |
| Hard eligibility limits and ambiguous skill gaps | Medium, pending reproduction | [#253](https://github.com/Work-At-JobRec/JobRec/issues/253) · Check experience limits and graduation dates against live postings. Separate mandatory from preferred skills and verify contextual matches. |
| Compatibility score needs explanation | Needs a concrete example | [#197](https://github.com/Work-At-JobRec/JobRec/issues/197) · Collect a specific mismatch and compare the displayed score with the requirements. |
| Profile failed to populate during separate deployment testing | High | [#230](https://github.com/Work-At-JobRec/JobRec/issues/230) · Verify persistence after refresh on the corrected deployment. Do not count this as a proxy survey failure. |
| Job type, location and visa sponsorship limits not shown or filtered | Medium | [#258](https://github.com/Work-At-JobRec/JobRec/issues/258) · Show job type, country and sponsorship on job cards and let users filter on them. |
| Top recommendations concentrated on one employer (Stripe for 2 of 5) | Medium | [#259](https://github.com/Work-At-JobRec/JobRec/issues/259) · Limit same-company results in the top recommendations. |
| Extracted skills list too long | Low | [#260](https://github.com/Work-At-JobRec/JobRec/issues/260) · Merge near-duplicate skills on the profile. |

## Individual contribution and reflection · Luke McCartney

I revised the survey to capture normal search terms before showing recommendations. I separated eligibility from shortlisting so the team could see when a job met the stated criteria but still fell off the list. I compiled the observer times and survey decisions and used the examples to prioritize follow-up checks.

Round one focused on whether the upload succeeded and how to reach recommendations. Round two exposed a more specific question: can someone explain why a suggested job fits? The finance example surfaced a new job title, but the explanation did not identify a skill that justified it. For the next run, ask for the exact skill and posting requirement together, then confirm each with real job seekers using their own resumes.

## Individual contribution and Reflection · Sharvari Deshpande

I turned the UAT #2 survey results into tracked work the team can act on before the final demo. I grouped the 15 job decisions by why participants kept or rejected each listing, which surfaced three problems not yet tracked: firm limits like job type, location and visa sponsorship (#258), top recommendations coming from a single employer for 2 of 5 participants (#259), and an overly long extracted skills list (#260). Each issue cites the participants and survey evidence, proposes a fix, links related work (#253, #197, #170), and has an owner and a Dec 12 due date. I added all three to this report's findings table, so every UAT #2 finding now has an issue tracking it.

Round one exposed workflow problems: users could not tell whether their resume uploaded, wanted location search, and found required skills too low on a listing. In round two all five participants finished unassisted in under two minutes, and those outside computing (medicine, business, mechanical engineering) still got relevant jobs, so the workflow and broader job data held up. The new problems are about recommendation quality: jobs that fail a firm limit like experience, graduation date or visa sponsorship, skill gaps that mix required and preferred skills, and a top list dominated by one employer. Before the final demo we will work #253, #258 and #259 first, since they decide whether a recommended job is one the user can actually apply to.

## Exit status

Five target users and observer times were collected. Formal validation requires a recorded build, confirmation of entry checks, and follow-up on any reproduced defects. Keep this run separate when reporting formal outcomes.
