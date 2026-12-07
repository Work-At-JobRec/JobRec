# SBOM status: vulnerabilities and follow-up actions

The follow-up to our SBOM vulnerability analysis and project reflection. Last updated 2026-12-05.

- **SBOM:** [SBOM.json](SBOM.json) (CycloneDX). The [SBOM workflow](../.github/workflows/sbom.yml) regenerates it with Syft from the production install on every push to `main`, and commits it when a component changes. `metadata.timestamp` and `metadata.component.version` show which build it came from.
- **Vulnerability report:** [vulnerability-report.txt](vulnerability-report.txt). The same workflow scans `SBOM.json` with Grype on every build. The report's header gives the Grype version, commit, time and CI run. The scan only reports and never fails the build; this page reviews its findings.

## Top 3 vulnerabilities from the analysis

| # | Advisory | Severity | Package | Status |
|---|---|---|---|---|
| 1 | [GHSA-6q48-6c7w-9gw2](https://github.com/advisories/GHSA-6q48-6c7w-9gw2) | Critical | certifi 2026.7.22 | **Resolved:** upgraded to 2026.11.20 in [PR #225](https://github.com/Work-At-JobRec/JobRec/pull/225) ([#221](https://github.com/Work-At-JobRec/JobRec/issues/221)) |
| 2 | [GHSA-6v38-4h7w-rj9h](https://github.com/advisories/GHSA-6v38-4h7w-rj9h), plus GHSA-8m4g-j4wp-wgcg and GHSA-7vr2-2fgp-9w7p | Critical, High | authlib 1.8.0 | **Resolved:** upgraded to 1.9.11 in [PR #225](https://github.com/Work-At-JobRec/JobRec/pull/225) ([#221](https://github.com/Work-At-JobRec/JobRec/issues/221)) |
| 3 | [GHSA-587h-7wmj-h5pm](https://github.com/advisories/GHSA-587h-7wmj-h5pm) | High | vite 5.4.21 | **Resolved:** upgraded to 6.4.6 in [PR #226](https://github.com/Work-At-JobRec/JobRec/pull/226) ([#222](https://github.com/Work-At-JobRec/JobRec/issues/222)) |

The same two PRs also upgraded every other package in the original 64 findings:
- pypdf 6.21.4
- joserfc 1.8.0
- esbuild 0.25.12
- source-map-js 1.3.0
- postcss-selector-parser 6.1.6
- virtualenv 21.16.0 and filelock 4.3.3, which are dev-only now

The first CI run of the new Grype step also found two High advisories that came out after our analysis, both in react-router 7.18.4:
- [GHSA-qhgm-jj2j-75wj](https://github.com/advisories/GHSA-qhgm-jj2j-75wj)
- [GHSA-2rq8-3rm6-2w8f](https://github.com/advisories/GHSA-2rq8-3rm6-2w8f)

Both are in SSR and turbo-stream code paths that JobRec's `BrowserRouter` doesn't use. #226 upgrades react-router-dom to 7.18.7 anyway, because the package ships to every user.

## Remaining High and Critical findings

**None expected after #225 and #226 merge.** Grype 0.122.0, run on the SBOMs CI generated for both PR branches (#225's Python packages plus #226's npm packages), reports **no vulnerabilities**. uWSGI 2.0.31, which the deploy adds on the server and the SBOM now includes, has no findings either. The [CI report](vulnerability-report.txt) on `main` is the authoritative list for the current build. If a new High or Critical finding appears there, it gets an issue and a row here, like react-router above.

**Outside the SBOM's scope:** the SBOM catalogues installed Python and npm packages, not native libraries bundled inside them.
- **What a binary-level scan finds:** the libpq client library inside `psycopg-binary` reports as PostgreSQL 18.4. That matches 56 High and 20 Medium PostgreSQL CVEs, fixed in 18.5/18.7, most of them in server code that libpq doesn't contain. Even the latest `psycopg-binary` (3.3.9) bundles 18.4.
- **Why the risk is low:** libpq only connects to our own database, with our own credentials. User input reaches the database as bound parameters through SQLAlchemy, never as libpq connection input.
- **Plan:** Dependabot will open the upgrade when a `psycopg-binary` release bundles libpq 18.7.

## Actions from the project reflection

| Action | Status | Evidence |
|---|---|---|
| Update all vulnerable packages to their fixed versions | **Complete** once both PRs merge | [PR #225](https://github.com/Work-At-JobRec/JobRec/pull/225) (Python), [PR #226](https://github.com/Work-At-JobRec/JobRec/pull/226) (frontend, including react-router) |
| Stop installing poetry at runtime | **Complete** | [PR #225](https://github.com/Work-At-JobRec/JobRec/pull/225). poetry and pytest moved to a dev group, and the deploy installs with `--without dev`. virtualenv, filelock, dulwich and cleo are no longer installed on the server. The service still starts through a separately installed `poetry run`, and `/api/version` still works from package metadata, so no switch to `uv-build` was needed. |
| Keep dependencies patched automatically (Dependabot) | **Complete** | [`.github/dependabot.yml`](../.github/dependabot.yml): weekly pip, npm and GitHub Actions updates |
| Re-scan on every build | **Complete** | Grype step in [`sbom.yml`](../.github/workflows/sbom.yml), which writes [vulnerability-report.txt](vulnerability-report.txt) |
| Consider a different PDF parser than pypdf | **Descoped** | We kept pypdf and upgraded it to 6.21.4, which fixes all 18 pypdf findings. Uploaded files are checked as real PDF/DOCX before parsing, parsed in a background thread, and deleted afterwards ([#115](https://github.com/Work-At-JobRec/JobRec/issues/115)). Another parser would mean rewriting and re-verifying resume parsing (TC-004 to TC-008) right before the final demo, for no known open vulnerability. Users are unaffected. |
| Check the `dotenv` license that Syft couldn't identify | **Complete** | `dotenv` 0.9.9 doesn't declare a license in its metadata, which is why the SBOM shows `UNKNOWN`, but its LICENSE file is MIT. It's a thin wrapper that installs `python-dotenv` (BSD-3-Clause in the SBOM). Neither package restricts distribution. |
| Review the LGPL-3.0 license of psycopg and psycopg-pool | **Complete** | We use both unmodified, as libraries imported at runtime, and distribute only our source code. LGPL obligations apply to distributing modified versions of the library or a binary that embeds it, so no action is needed. |
