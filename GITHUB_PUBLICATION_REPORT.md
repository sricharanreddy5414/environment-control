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

Done. The empty public repository `sricharanreddy5414/environment-control` received `main` as a new branch. `git ls-remote` and the GitHub commit API both report `e76206a7eb0b82163b571f98d46783ddda24b825`. `4aaa9d9c0ff70db64d336c6340de1557ce1d3cbd` is an ancestor of that commit. `dashboard/app.py` and `HOSTING.md` are on `main`. Nothing was force-pushed, and no AWS or Terraform apply was run.

## 6. Exact GitHub URL

https://github.com/sricharanreddy5414/environment-control

Commit page: https://github.com/sricharanreddy5414/environment-control/commit/e76206a7eb0b82163b571f98d46783ddda24b825

Entrypoint: https://github.com/sricharanreddy5414/environment-control/blob/main/dashboard/app.py

The private Origin repository also contains this history:

https://cursor.com/codebase/sri-charan-reddy-sirivella/environment-control

## 7. Streamlit deployment readiness

GitHub is ready for Community Cloud. The earlier form errors, “This branch does not exist” and “This file does not exist,” matched the empty repository before this push. Reload the deploy page. Use branch `main`, main file `dashboard/app.py`, Python 3.12, the existing `requirements.txt`, and empty secrets. Simulated labels remain in the dashboard. No public deployment has been run, so there is still no live Streamlit URL.

## 8. Manual steps

1. Reload [share.streamlit.io/deploy](https://share.streamlit.io/deploy).
2. Keep repository `sricharanreddy5414/environment-control`, branch `main`, and main file path `dashboard/app.py`.
3. Leave secrets empty. Do not add AWS keys.
4. Deploy. Open the URL only after Streamlit says the app is running.
5. Confirm the simulated banner, placeholder account IDs, and all 11 pages. The recovery page should list the ten allowlisted documents and should not show file contents.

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

GitHub `main` is published at `e76206a7eb0b82163b571f98d46783ddda24b825`. Unified Mentor submission is not complete: Community Cloud has not produced a public dashboard URL, and both videos are unrecorded. Links are in `FINAL_SUBMISSION_LINKS.md`.
