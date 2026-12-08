# GitHub publication report

Recorded on 8 December 2026. No `terraform apply`, AWS bootstrap, or live Cost Explorer call was made.

Publication, verified the same day:

- GitHub: https://github.com/sricharanreddy5414/environment-control
- Dashboard: https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app

The public dashboard was opened without a sign-in at 6:28 PM IST. Costs, health, and deployment history there are simulated. AWS infrastructure has not been deployed. The videos and the Unified Mentor portal submission remain pending.

## 1. Repository audit

| Item | Result |
| --- | --- |
| Branch | `main` |
| Workspace status before this report | Clean, then this report was added |
| Commit `4aaa9d9` | Present. Full hash `4aaa9d9c0ff70db64d336c6340de1557ce1d3cbd`. Message: Document a Streamlit host instead of a Vercel entrypoint. |
| Commit `f5f22a1` | Parent history. Still present. |
| Entrypoint | `dashboard/app.py`. It does not define an ASGI or WSGI `app`. |
| `requirements.txt` | Streamlit 1.68.0, Plotly 7.2.0, pandas 3.1.2, boto3 1.44.20, pytest 9.2.0, PyYAML 6.0.4 |
| Dockerfile and `HOSTING.md` | Present on `4aaa9d9` |
| `.streamlit/config.toml` | Headless, usage stats off, theme kept. `server.address` and `server.port` are not pinned. |

Tracked paths do not include `.venv/`, `.terraform/`, `*.tfstate`, `*.tfplan`, `.env`, `*.pem`, or a credentials file. `.gitignore` excludes those, plus `*.tfstate.*`, `*.tfstate.backup`, `.aws/`, `credentials`, `secrets.toml`, and `.streamlit/secrets.toml`.

The three environment tfvars files are tracked on purpose. They contain placeholder account IDs `222222222222`, `333333333333`, and `444444444444`, `name_suffix = "example"`, `github_org = "REPLACE_GITHUB_ORG"`, and `platform-alerts@example.com`. They do not contain access keys, private keys, or passwords. They were not removed, because the Terraform tests read them.

## 2. Security checks

`scripts/secret_scan.py` printed `secret scan: no findings`.

`scripts/review_workflows.py` printed `workflow review: approval model holds`.

The dashboard source does not call Cost Explorer. Do not put AWS credentials in Streamlit secrets.

## 3. Test results

Started 6:00 PM IST and finished 6:01 PM IST on 8 December 2026 (12:30 UTC).

| Command | Result |
| --- | --- |
| `terraform fmt -check -recursive terraform` | Exit 0 |
| `make validate` | Exit 0. Twelve roots valid |
| `make test-terraform` | Exit 0. 29 passed, 0 failed |
| `opa test policies` | `PASS: 19/19` |
| `.venv/bin/pytest -q` | 32 passed |
| `scripts/secret_scan.py` | No findings |
| `scripts/review_workflows.py` | Approval model holds |

Local Streamlit, this machine only:

- 5:57 PM IST, clean copy: `GET /_stcore/health` returned HTTP 200 `ok`. `GET /_stcore/stream` returned HTTP 101.
- 6:03 PM IST, the already running server on port 8741: health HTTP 200 `ok`, WebSocket upgrade HTTP 101.

Pytest’s dashboard test opens every sidebar page in Streamlit’s test runner. That is not a public browser session. The recovery page’s file review is the documentation allowlist. Those tests passed inside the 32.

## 4. Commit verification

`4aaa9d9c0ff70db64d336c6340de1557ce1d3cbd` is the hosting commit. Its parent on the Origin `environment-control` repository was `db418efcd58115aabc3c626c0dffdd436e28d6b1`, so the update was a fast-forward. Nothing was reset or force-pushed.

## 5. GitHub push status

Done. The empty public repository `sricharanreddy5414/environment-control` received `main` as a new branch. `git ls-remote` and the GitHub commit API both report `e76206a7eb0b82163b571f98d46783ddda24b825`. `4aaa9d9c0ff70db64d336c6340de1557ce1d3cbd` is an ancestor of that commit. `dashboard/app.py` and `HOSTING.md` are on `main`. Nothing was force-pushed, and no AWS or Terraform apply was run.

## 6. Exact GitHub URL

https://github.com/sricharanreddy5414/environment-control

Commit page: https://github.com/sricharanreddy5414/environment-control/commit/e76206a7eb0b82163b571f98d46783ddda24b825

Entrypoint: https://github.com/sricharanreddy5414/environment-control/blob/main/dashboard/app.py

The private Origin repository also contains this history:

https://cursor.com/codebase/sri-charan-reddy-sirivella/environment-control

## 7. Streamlit deployment

https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app

Checked on 8 December 2026 at 6:28 PM IST. An anonymous request receives Streamlit’s session redirect and then the app. A browser session with no sign-in opened the same URL and rendered every sidebar page. Secrets were left empty. No AWS credentials are configured, and the pages say the app does not call AWS.

## 8. What was checked on the public app

1. Executive overview shows the simulated banner, placeholder account IDs `111111111111`, `222222222222`, `333333333333`, and `444444444444`, and the chart title “SIMULATED month-to-date spend by environment (USD)”.
2. Development, Staging, and Production each show a placeholder account ID and the designed state key.
3. Deployment history, Promotion pipeline, Approval gates, and OPA policy results render with simulated labels and no traceback.
4. Cost breakdown and Monthly cost charts use simulated chart titles. The visible amounts are $0.38, $0.72, and $1.52.
5. Recovery status says file contents are not shown and that all 10 allowlisted documentation checks passed. The three recovery-drill steps say “not run”.
6. No access key, private key, or machine path was visible.

At a 1280-pixel-wide window, a few metric cards clip their labels, including “SIMULATED December m…”. The dollar amount under that card remains visible.

## 9. Public dashboard checklist

Checked on https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app on 8 December 2026 at 6:28 PM IST, without signing in.

| Check | Public result |
| --- | --- |
| App loads without a login | Passed |
| SIMULATED banner is visible | Passed on all 11 pages |
| PLACEHOLDER account IDs are visible | Passed on Executive overview and the three environment pages |
| All 11 sidebar pages load | Passed |
| Cost charts are labeled simulated | Passed |
| No Cost Explorer values are shown | Passed. Amounts are the sample model: $0.38, $0.72, $1.52 |
| Recovery page lists only the ten allowlisted documents and does not show file contents | Passed. “All 10 allowlisted documentation checks passed.” |
| No secret or machine path is visible | Passed |

## 10. Submission readiness

GitHub and the public dashboard are published. Unified Mentor submission still needs the project explanation video and the internship experience video. Links are in `FINAL_SUBMISSION_LINKS.md`.
