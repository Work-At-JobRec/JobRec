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
- virtualenv and filelock, which are dev-only now

A local Grype scan of a merge of both PRs found none of those packages.

## Remaining High and Critical findings

A Grype re-scan of the production install, on a local merge of #225 and #226, finds no vulnerable Python or npm library packages. The High and Critical findings left come from native code bundled inside packages:

| Finding | Where it comes from | Exploitable in JobRec? | Plan |
|---|---|---|---|
| PostgreSQL 18.4: 56 High and 20 Medium CVEs, fixed in 18.5/18.7 | The libpq client library bundled in `psycopg-binary` (3.3.6; the latest, 3.3.9, still bundles 18.4). Grype matches the binary to every PostgreSQL CVE, and most of them are in the database server, which this library doesn't contain. | **Low risk.** libpq connects only to our own database, with our own credentials. User input never reaches libpq as a connection string or protocol message, because SQLAlchemy passes it as bound parameters. | Upgrade `psycopg-binary` as soon as a release bundles libpq 18.7. Dependabot opens that PR. If none ships before the final release, install `psycopg[c]` on the host, built against the OS-patched libpq from `dnf`. |
| pip / setuptools in the virtualenv (pip 24.0, setuptools 65.5.0 locally) | Installer tools that `venv` seeds into the environment. JobRec never imports them at runtime. | **No.** They only run when a team member or the deploy installs packages from our own lock file. | Re-check this row against the CI report, which lists the CI environment's versions. If they appear there, upgrade pip and setuptools in the deploy's install step. |

The CI report ([vulnerability-report.txt](vulnerability-report.txt)) is the authoritative list for the current build. This table is updated when a new High or Critical finding appears there.

## Actions from the project reflection

| Action | Status | Evidence |
|---|---|---|
| Update all vulnerable packages to their fixed versions | **Complete** | [PR #225](https://github.com/Work-At-JobRec/JobRec/pull/225) (Python), [PR #226](https://github.com/Work-At-JobRec/JobRec/pull/226) (frontend) |
| Stop installing poetry at runtime | **Complete** | [PR #225](https://github.com/Work-At-JobRec/JobRec/pull/225). poetry and pytest moved to a dev group, and the deploy installs with `--without dev`. virtualenv, filelock, dulwich and cleo are no longer installed on the server. The service still starts through a separately installed `poetry run`, and `/api/version` still works from package metadata, so no switch to `uv-build` was needed. |
| Keep dependencies patched automatically (Dependabot) | **Complete** | [`.github/dependabot.yml`](../.github/dependabot.yml): weekly pip, npm and GitHub Actions updates |
| Re-scan on every build | **Complete** | Grype step in [`sbom.yml`](../.github/workflows/sbom.yml), which writes [vulnerability-report.txt](vulnerability-report.txt) |
| Consider a different PDF parser than pypdf | **Descoped** | We kept pypdf and upgraded it to 6.21.4, which fixes all 18 pypdf findings. Uploaded files are checked as real PDF/DOCX before parsing, parsed in a background thread, and deleted afterwards ([#115](https://github.com/Work-At-JobRec/JobRec/issues/115)). Another parser would mean rewriting and re-verifying resume parsing (TC-004 to TC-008) right before the final demo, for no known open vulnerability. Users are unaffected. |
| Check the `dotenv` license that Syft couldn't identify | **Complete** | `dotenv` 0.9.9 doesn't declare a license in its metadata, which is why the SBOM shows `UNKNOWN`, but its LICENSE file is MIT. It's a thin wrapper that installs `python-dotenv` (BSD-3-Clause in the SBOM). Neither package restricts distribution. |
| Review the LGPL-3.0 license of psycopg and psycopg-pool | **Complete** | We use both unmodified, as libraries imported at runtime, and distribute only our source code. LGPL obligations apply to distributing modified versions of the library or a binary that embeds it, so no action is needed. |
