# GitHub publication report

Recorded on 8 December 2026. No `terraform apply`, AWS bootstrap, or live Cost Explorer call was made. No public Streamlit URL was opened.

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

Not done. This clone’s `origin` remote is the workspace repository, not GitHub. No `github.com` remote exists.

GitHub’s connected account is `sricharanreddy5414`. A search for `environment-control` under that user returned no repositories. A lookup of `sri-charan-reddy-sirivella/environment-control` on GitHub returned that GitHub cannot see it: it may be missing, private, or not granted to the Cursor GitHub App. That owner name was not created from here.

## 6. Exact GitHub URL

None. No GitHub URL was verified.

The private Origin repository that does contain `4aaa9d9` is:

https://cursor.com/codebase/sri-charan-reddy-sirivella/environment-control

Fetch after the push reported `main` as `4aaa9d9c0ff70db64d336c6340de1557ce1d3cbd`. That is not a GitHub repository, and Streamlit Community Cloud cannot deploy from it.

## 7. Streamlit deployment readiness

The app is ready to deploy on Community Cloud once `main` is on GitHub. Entrypoint `dashboard/app.py`, branch `main`, Python 3.12, existing `requirements.txt`, secrets left empty. Simulated labels remain in the dashboard. No public deployment has been run.

## 8. Manual steps

Create the GitHub repository in the browser. Do not send a token or password.

1. Sign in at [github.com/new](https://github.com/new) as the account that should own the internship repository. The account Cursor can see is `sricharanreddy5414`.
2. Name the repository. If you still want `environment-control`, create it under that GitHub user. `sri-charan-reddy-sirivella/environment-control` is not a GitHub repository this connection can see.
3. Do not add a README, license, or `.gitignore` in the GitHub form. This project already has them.
4. Leave the repository without Actions secrets and without AWS keys.
5. Tell this session the GitHub URL after it exists, or grant the repository to the Cursor GitHub App at [github.com/apps/cursor/installations/new](https://github.com/apps/cursor/installations/new). A normal push can be done then. Do not force-push.

Then follow `HOSTING.md`: [share.streamlit.io](https://share.streamlit.io), the new repository, branch `main`, main file `dashboard/app.py`, Python 3.12, empty secrets.

## 9. Public dashboard checklist

Use this only after you paste the real Community Cloud URL. None of these rows have been checked on a public site.

| Check | Public result |
| --- | --- |
| App loads without a login | Not run |
| SIMULATED banner is visible | Not run |
| PLACEHOLDER account IDs are visible | Not run |
| All 11 sidebar pages load | Not run |
| Cost charts are labeled simulated | Not run |
| No Cost Explorer values are shown | Not run |
| Recovery page lists only the ten allowlisted documents and does not show file contents | Not run |
| No secret or machine path is visible | Not run |

## 10. Submission readiness

The local project, the tests, and the hosting commit are ready. Unified Mentor submission is not ready. GitHub is not published, the dashboard has no public URL, and both videos are unrecorded. Links are in `FINAL_SUBMISSION_LINKS.md`.
