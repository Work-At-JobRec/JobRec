# User acceptance test report · UAT-2 proxy run

| Field | Record |
| --- | --- |
| Session date | December 5, 2026 according to observer notes. All five form submissions are timestamped December 6. |
| System | JobRec resume, profile and job recommendation workflow. Deployed revision was not recorded. |
| Evidence | Five participants, listed below by first name. Survey questions and responses: [UAT-2 survey response sheet](https://docs.google.com/spreadsheets/d/1hfKD4E3_CwnzEzmfSk6Dx9Zs7xn11tz_2JZ-q00By7A/edit?usp=sharing) |
| Verdict | Proxy exercise completed with findings. Formal target-user acceptance remains open. |

## Preparation

- Broader job data for participants outside software: [#195](https://github.com/Work-At-JobRec/JobRec/issues/195), fixed by [#198](https://github.com/Work-At-JobRec/JobRec/pull/198), added the Jobicy board, which lists jobs from every industry. In the 2026-11-19 validation scrape, Jobicy added 200 jobs from 105 companies, 122 of them outside software and IT (Sales 40, Marketing 14, Finance 11, Customer Support 10, HR 8).
- Listing quality checked before the sessions: the same scrape stored 2,022 listings from 6 sources with no missing required fields or duplicates, and 100 of 100 sampled links resolved and matched their listing.

The historical scrape above is background. It does not verify the availability of the individual jobs at the time of this exercise. The first round identified uncertainty about upload status. [Upload feedback](https://github.com/Work-At-JobRec/JobRec/pull/167) and [placeholder removal](https://github.com/Work-At-JobRec/JobRec/pull/165) preceded this exercise. No separate session-day entry checklist was provided.

## Participants

Some participants asked us to leave out their last names, so first names are used for everyone.

| Code | Participant | Why they represent our user base |
| --- | --- | --- |
| UAT2-01 | Jing | Jing is a CS major who will graduate next year and is searching for software and data internships right now, which makes her one of JobRec's core student users. |
| UAT2-02 | Samira | Samira is a medical student who will graduate next semester and is looking for clinical jobs, so she shows whether JobRec works for students outside of tech. |
| UAT2-03 | Jack | Jack is a business major looking for internships and entry-level analyst roles, which is the early-career, non-engineering job search JobRec is meant to support. |
| UAT2-04 | Matt | Matt is a mechanical engineering student looking for full-time work after graduation, so he tests JobRec on an engineering field with its own tools and degree requirements. |
| UAT2-05 | Arjun | Arjun is a data engineering student who will graduate next semester and is looking for analyst roles, so he shows how JobRec handles a student moving into a nearby field. |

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

## Participant quotes

- **Jack (UAT2-03):** "Job 3 required at least five years of professional financial analysis experience, so it didn't work for me." He wants JobRec to "incorporate years of experience into the job requirements, so I can see entry-level positions at the top of the recommendations."
- **Jack (UAT2-03):** "I would not normally search for inventory planning positions … but my experience led to it being recommended."
- **Matt (UAT2-04):** "I hadn't really considered reliability engineering before, but it was cool that it was highly recommended."
- **Matt (UAT2-04):** "It would be nice for the skills to be split into required and preferred."
- **Jing (UAT2-01):** "I think I already have AI tools mentioned in my resume (Cursor/Claude/AI agents) but JobRec fails to parse or interpret from the context."
- **Samira (UAT2-02):** "I liked the medical scribe recommendation because I have experience in medical documentation." She also said "the compatibility score for the jobs could use some work."
- **Arjun (UAT2-05):** "I kept all the job listings because I thought they matched well with my current skills." He added, "I thought the site flowed nice."

## Findings and follow-up

| Finding | Priority | Tracking and proposed action before the demo |
| --- | --- | --- |
| Hard eligibility limits and ambiguous skill gaps | Medium, pending reproduction | [#253](https://github.com/Work-At-JobRec/JobRec/issues/253) · Check experience limits and graduation dates against live postings. Separate mandatory from preferred skills and verify contextual matches. |
| Compatibility score needs explanation | Needs a concrete example | [#197](https://github.com/Work-At-JobRec/JobRec/issues/197) · Collect a specific mismatch and compare the displayed score with the requirements. |
| Profile failed to populate during separate deployment testing | High | [#230](https://github.com/Work-At-JobRec/JobRec/issues/230) · Verify persistence after refresh on the corrected deployment. Do not count this as a proxy survey failure. |
| New-role recommendations don't name the skill behind them | High | Show which resume skill matched which posting requirement on each recommendation, so a new role like Inventory Planning Analyst comes with its reason. Rerun with at least two participants before the demo to confirm. |
| Skills described in context are missed | Medium | Improve resume parsing so tools mentioned inside bullet points (e.g., Jing's AI coding tools) are extracted as skills. |

## Individual contribution and reflection · Luke McCartney

I revised the survey to capture normal search terms before showing recommendations. I separated eligibility from shortlisting so the team could see when a job met the stated criteria but still fell off the list. I compiled the observer times and survey decisions and used the examples to prioritize follow-up checks.

Round one focused on whether the upload succeeded and how to reach recommendations. Round two exposed a more specific question: can someone explain why a suggested job fits? The finance example surfaced a new job title, but the explanation did not identify a skill that justified it. For the next run, ask for the exact skill and posting requirement together, then confirm each with real job seekers using their own resumes.

## Individual contribution and reflection · Sharvari Deshpande

I documented the UAT #2 results in this report, adding the participant table with a one-sentence justification for each participant, the link to the survey responses, and direct participant quotes so the findings are backed by evidence. I then turned the participants' feedback into three tracked GitHub issues: [#258](https://github.com/Work-At-JobRec/JobRec/issues/258) (recommendations ignore job type, location and visa sponsorship limits, from Jing's and Jack's rejected jobs), [#259](https://github.com/Work-At-JobRec/JobRec/issues/259) (top recommendations all come from one company, from Arjun's all-Stripe results) and [#260](https://github.com/Work-At-JobRec/JobRec/issues/260) (the extracted skills list should be more concise, from Jing's survey answer). This gave the team a concrete fix for each problem participants raised before the final demo. I also added the follow-up rows to the Findings table, linking each UAT finding to the action the team will take.

My addition regarding this reflection is mostly about range. Testing with students in medicine, business and mechanical engineering showed that JobRec's skill extraction works outside software (15/15 priority skills captured). The weak points were eligibility and explanation, not usability. Before the final demo, we will filter or down-rank jobs that break a user's stated limits (years of experience, degree, graduation date), split required from preferred skills, and show the matching resume skill on each recommendation.

## Exit status

Five target users and observer times were collected. Formal validation requires a recorded build, confirmation of entry checks, and follow-up on any reproduced defects. Keep this run separate when reporting formal outcomes.
