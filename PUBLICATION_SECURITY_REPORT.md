# Publication security report

Audit date: 8 December 2026. The dashboard was inspected in a browser after 5:47 PM IST, before it was public. `terraform apply` and AWS bootstrap were not run. No AWS API call was made.

Later the same day the public app https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app was opened without a sign-in at 6:28 PM IST. Source: https://github.com/sricharanreddy5414/environment-control. That visit still showed simulated costs, placeholder account IDs, and a recovery page that does not print file contents. Publishing the app did not create AWS resources.

## Scope

The Streamlit control plane in `dashboard/app.py` and `dashboard/views.py`, the file reader it uses, and the optional Cost Explorer module that the dashboard must not call.

The eleven pages are executive overview, development, staging, production, deployment history, promotion pipeline, approval gates, OPA policy results, cost breakdown, monthly cost charts, and recovery status. The only user control is the sidebar page list. There is no text field, file upload, or query that chooses a path.

## What changed for publication

- Every page banner says **SIMULATED** and **PLACEHOLDER**, and says the app does not call AWS.
- Health, budget use, deployment rows, promotion states, and policy charts are labelled SIMULATED. Account IDs are labelled PLACEHOLDER, including `111111111111`, `222222222222`, `333333333333`, and `444444444444`.
- Cost charts title the series as SIMULATED and print a dollar amount for development, staging, and production. The monthly page also has a table with every environment on every month.
- The recovery page calls `review_documentation()`. That function reads only the ten markdown files named in `DOCUMENTATION_ALLOWLIST`. Contents are not rendered. Details are the fixed phrases `allowlisted documentation`, `missing`, `rejected`, `secret-like pattern`, or `local path`.
- `read_text()` rejects absolute paths, backslashes, `..`, symlinks, paths outside the resolved project root, and sensitive names even if a caller puts them on an allowlist: `.env*`, credentials, private-key names, `.pem`, `.key`, `.p12`, `.tfstate`, and `.tfvars` other than the three environment files the local Terraform review already names.
- The verification panel prints only a timestamp, an integer exit code, a boolean, and a fixed note. An unexpected note is replaced and is not shown.
- `dashboard/views.py` does not import boto3 or `fetch_month_to_date`. `_costs()` returns the sample snapshot and ignores `UM_COST_EXPLORER` and AWS credential variables.

`review_repository()` still checks the Terraform design for local tests. It now goes through the same confined reader. The dashboard does not call it.

## Checks and results

| Check | Result |
| --- | --- |
| `pytest` (full suite, finished just before the 5:47 PM IST server restart) | 32 passed, exit 0 |
| `pytest tests/test_dashboard.py` after the pie-label spacing change, 5:50 PM IST | 2 passed, exit 0 |
| `scripts/secret_scan.py` | `secret scan: no findings` |
| Dashboard process with `UM_COST_EXPLORER=live` and dummy AWS variables | `source` stayed `simulated`. `boto3` was not imported |
| `review_documentation()` on this checkout | 10 passed, 0 failed |
| Browser, all 11 pages, fresh load after the 5:47 PM IST restart | Pass. Banner present. No traceback, no `/home`, `/agent`, `/opt`, or `/tmp`, no access-key text, no private-key block, no Cost Explorer data banner |
| Browser, cost breakdown again after outside pie labels | Pass. Development `$0.38 SIMULATED`, Staging `$0.72 SIMULATED`, Production `$1.52 SIMULATED`, none clipped |

Quoted from that browser pass:

- Overview bars: Development `$0.38 SIMULATED`, Staging `$0.72 SIMULATED`, Production `$1.52 SIMULATED`.
- Monthly table row: `SIMULATED | 2026-07 | $1.08 | $2.01 | $4.25 | $7.34`.
- Recovery success text: `All 10 allowlisted documentation checks passed.` Drill steps: `not run`.

The security tests in `tests/test_safe_files.py` reject `../`, absolute paths, `.env`, `terraform.tfstate`, `.pem`, a symlink to a file outside the project, and a `.tfvars` file that is not one of the three known review paths. A planted access-key string in a temporary README is reported as `secret-like pattern` and is not copied into the result. A verification file with an extra field and a planted key returns only the four public fields, and the key is absent.

## Remaining risks

- The numbers are still easy to misread as a bill if the banner is ignored. The historical deployment row whose result is `succeeded` says in the note that it did not happen, and the row is labelled SIMULATED. Say that out loud in a demo.
- `src/um_platform/cost_explorer.py` can still call `GetCostAndUsage` if some other program sets `UM_COST_EXPLORER=live` and supplies `UM_CE_ACCESS_KEY_ID` and `UM_CE_SECRET_ACCESS_KEY`. The dashboard does not do that. Do not point a published process at that function.
- The three committed `terraform.tfvars` files contain placeholders, not secrets. They are readable in the Git repository and by the local Terraform review. They are not readable through the documentation allowlist.
- A public URL has no login. That is acceptable only while the page stays on this sample data. Do not later bind the process to a real AWS account.
- `design_review_passed` in the verification summary is whatever was recorded in `artifacts/last-verification.json`. It is a local file result, not a live control.

## Recommendation

The dashboard is safe to publish publicly as a simulated internship demo. It does not reveal credentials, local machine paths, or live AWS data, and the browser pass did not show a way to choose a file.

It is not a live control plane. Do not describe it as one.

## Manual actions still open

1. Publishing is your decision. This audit did not publish the app and did not accept publishing terms.
2. If you publish, do not set `UM_COST_EXPLORER`, `UM_CE_ACCESS_KEY_ID`, `UM_CE_SECRET_ACCESS_KEY`, or AWS access keys on that host.
3. Do not run `terraform apply` or bootstrap as part of publication.
4. Keep telling reviewers that every dollar, health value, and deployment row is SIMULATED and that the account IDs are PLACEHOLDER.
