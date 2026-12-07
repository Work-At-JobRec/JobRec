# Security: threat mitigations and data flow diagram

Status of the two threats from our Security Design Review (OWASP threat modelling) and the other findings from its data flow diagram. Each mitigation links to the code that implements it and the test in the [Verification Test Inventory](../docs/verification/Veritication-Test-Inventory.md) that verifies it. Last updated 2026-12-05.

## Data flow diagram

![JobRec level 1 data flow diagram](security/JobRec-DFD.png)

- [JobRec-DFD.svg](security/JobRec-DFD.svg): the diagram. [JobRec.json](security/JobRec.json) is the same model for [OWASP Threat Dragon](https://www.threatdragon.com/) (v2), including a description of every element.
- It shows the deployed architecture: React app and Flask API on one AWS Lightsail host behind nginx and uWSGI, Auth0, OpenAI, Postgres, and the scrape, skill-extraction and prune jobs that run as systemd timers. The first version showed Vercel, where we deployed before moving to AWS.
- It has five trust boundaries:
  - **TB1:** Internet to the Lightsail host.
  - **TB2:** Auth0.
  - **TB3:** OpenAI.
  - **TB4:** external job sites.
  - **TB5:** operator and scheduled jobs.

## Threat 1: OpenAI API key leak

Anyone holding our OpenAI key can act as JobRec. That includes reading every resume left in our OpenAI file store.

| Mitigation | Issue | Status | Where it lives | Verified by |
|---|---|---|---|---|
| Delete each resume from OpenAI and from the host once parsing ends, also on failure | [#115](https://github.com/Work-At-JobRec/JobRec/issues/115) | Complete, [PR #149](https://github.com/Work-At-JobRec/JobRec/pull/149) | LLM integration: `parse_resume` and `update_skill_db` in [`app/jobrec/openaiapi.py`](../app/jobrec/openaiapi.py) | TC-041 |
| No secrets in the source: remove the hardcoded Flask secret key | [#118](https://github.com/Work-At-JobRec/JobRec/issues/118) | Complete, [PR #208](https://github.com/Work-At-JobRec/JobRec/pull/208); follow-up [#224](https://github.com/Work-At-JobRec/JobRec/issues/224) | API layer: [`app/jobrec/app.py`](../app/jobrec/app.py) | TC-044 |
| Scan every push for committed secrets with Gitleaks | [#123](https://github.com/Work-At-JobRec/JobRec/issues/123) | Complete, [PR #203](https://github.com/Work-At-JobRec/JobRec/pull/203); the scan only runs since the [#223](https://github.com/Work-At-JobRec/JobRec/issues/223) fix | CI: [`.github/workflows/gitleaks.yml`](../.github/workflows/gitleaks.yml) | TC-045 |
| Keep the key out of the frontend bundle | [#122](https://github.com/Work-At-JobRec/JobRec/issues/122) | Complete, closed without a code change | Infrastructure: Vite only exposes `VITE_`-prefixed variables to the browser, and `OPENAI_API_KEY` has no prefix (see `.env.example`). In production, secrets come from AWS Secrets Manager at deploy time, and Flask runs under uWSGI, never with `debug=True`. | Code review on #122 |
| Detect API abuse; record parsing failures instead of saving empty profiles | [#124](https://github.com/Work-At-JobRec/JobRec/issues/124) | **In Progress**, owner Mizzmox | OpenAI usage and spending alerts (dashboard), and error handling in `openaiapi.py` | Pending |

## Threat 2: LLM-based denial of service

A prompt injection hidden in a scraped listing could plant a "skill" in the shared skill catalog. Every later model prompt would then carry it.

| Mitigation | Issue | Status | Where it lives | Verified by |
|---|---|---|---|---|
| Validate model-returned skill names (no links, markup, control characters, instruction-like text or sentence-length names) before they reach the catalog | [#125](https://github.com/Work-At-JobRec/JobRec/issues/125) | Complete, [PR #200](https://github.com/Work-At-JobRec/JobRec/pull/200) | LLM integration: `skill_name_problem` in [`app/jobrec/skill_detection.py`](../app/jobrec/skill_detection.py), checked in detection and again in `persist_discovered_skills` | TC-038 |
| Require approval before new skills enter the catalog | [#126](https://github.com/Work-At-JobRec/JobRec/issues/126) | **Descoped**, closed in favour of #125 | Not implemented | Not applicable |

**Impact of descoping #126:** approving each new skill would need a moderation queue and a reviewer. Without one, listings with new skills would never match anyone. Validation (#125) rejects the injection patterns instead, so a malicious skill name can't reach later prompts. A harmless but wrong skill name could still be added.

## Other findings from the data flow diagram

| Finding | Issue | Fix | Verified by |
|---|---|---|---|
| Uploads stored under the user's filename, so users overwrite each other | [#116](https://github.com/Work-At-JobRec/JobRec/issues/116) | [PR #136](https://github.com/Work-At-JobRec/JobRec/pull/136) | TC-042 |
| The upload route printed request details to the log | [#117](https://github.com/Work-At-JobRec/JobRec/issues/117) | [PR #136](https://github.com/Work-At-JobRec/JobRec/pull/136) | TC-042 |
| `/api/prune` reachable by any signed-in user | [#119](https://github.com/Work-At-JobRec/JobRec/issues/119) | [PR #196](https://github.com/Work-At-JobRec/JobRec/pull/196) removed the route; pruning runs only as the `prune-jobs` timer on the host | Not applicable (route removed) |
| Scraped and parsed links rendered as raw `href` values | [#120](https://github.com/Work-At-JobRec/JobRec/issues/120) | [PR #207](https://github.com/Work-At-JobRec/JobRec/pull/207) | TC-043 |

## Dependency vulnerabilities

See [sbom-status.md](sbom-status.md).
