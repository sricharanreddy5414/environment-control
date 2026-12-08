# Hosting

The dashboard is a Streamlit process. It has not been deployed to a public URL. The checks below were run on this machine only.

## Why the Grok Build publish failed

Grok Build publishes this folder to Vercel. Vercel's Python runtime loads an ASGI or WSGI application. It looks for a top-level variable named `app` or `application` in `app.py`, `main.py`, `server.py`, `wsgi.py`, `asgi.py`, or the same names under `src/`, `app/`, or `api/`. `tool.vercel.entrypoint` in `pyproject.toml` must be a `module:variable` pair, such as `my_package.api:app`.

`dashboard/app.py` does not define `app`. It starts Streamlit's own server. That is why the publish stopped with `PYTHON_ENTRYPOINT_NOT_FOUND` (Vercel deployment `dpl_2JbKgm6jhFUyZw5Z886V8KkrkJ7H`).

Vercel can hold a WebSocket for an ASGI or WSGI framework such as FastAPI or Flask. That socket is pinned to one function instance and can be closed when the function duration ends. A later connection can land on a different instance. Streamlit keeps session state in one long-running process and speaks its own WebSocket at `/_stcore/stream`. A stand-in `app = FastAPI()` object would not run this dashboard. Do not add one.

## Compatible host

Use a host that runs `streamlit run dashboard/app.py` as a normal process and forwards WebSocket upgrade headers.

Streamlit Community Cloud is the match for this app: it is Streamlit's own host, it runs that command, and it serves the WebSocket. Any container host that runs the `Dockerfile` in this repository is the alternative. The image listens on `0.0.0.0` and `${PORT:-8501}`.

Do not set `UM_COST_EXPLORER`, `UM_CE_ACCESS_KEY_ID`, `UM_CE_SECRET_ACCESS_KEY`, `AWS_ACCESS_KEY_ID`, or `AWS_SECRET_ACCESS_KEY`. The pages stay on SIMULATED figures and PLACEHOLDER account IDs.

`.streamlit/config.toml` no longer pins `server.address` or `server.port`. A host that only reads that file can accept connections. Local commands still pass `--server.address 127.0.0.1 --server.port 8741`, and those flags win over the file.

## Streamlit Community Cloud

Community Cloud deploys only from GitHub. The private Origin repository is not a GitHub remote. Create the GitHub repository yourself and sign in at GitHub in the browser. Do not paste a password or token into chat, and do not put AWS keys in Streamlit secrets.

1. Open [share.streamlit.io](https://share.streamlit.io).
2. Sign in with the GitHub account that owns the published repository.
3. Choose **Create app**.
4. Choose the published `environment-control` repository. If it is not listed, the GitHub copy does not exist yet or this GitHub user cannot see it.
5. Select branch `main`.
6. Set the main file path to `dashboard/app.py`.
7. Open **Advanced settings** and select Python 3.12 if that choice is offered. Community Cloud’s default is 3.12.
8. Leave Secrets empty. Do not set `UM_COST_EXPLORER`, `AWS_ACCESS_KEY_ID`, or `AWS_SECRET_ACCESS_KEY`.
9. Deploy the application.
10. Wait until the build log finishes and the app status is running.
11. Open the public URL that Community Cloud shows. Do not guess it.
12. Verify the dashboard with the checklist in `GITHUB_PUBLICATION_REPORT.md`. The banner must say SIMULATED, and the account IDs must say PLACEHOLDER.

### If the build or the page fails

- **Missing dependencies.** `requirements.txt` at the repository root must be the file Community Cloud installs. Do not add a second package file. The pins are Streamlit 1.68.0, Plotly 7.2.0, pandas 3.1.2, boto3 1.44.20, pytest 9.2.0, and PyYAML 6.0.4. boto3 is installed and unused unless some other program sets the live flag. The dashboard does not.
- **ModuleNotFoundError.** The entrypoint must be `dashboard/app.py` from the repository root, not a copy of that file moved to the root. `dashboard/app.py` adds `src` and `dashboard` to the import path.
- **Streamlit startup errors.** Reboot the app from the Community Cloud menu after a failed start. Confirm `main` contains `dashboard/app.py` and `.streamlit/config.toml`. That config file does not pin `server.address` or `server.port`.
- **File permission errors.** Do not chmod secrets into the repo. `.streamlit/secrets.toml` is gitignored. Leave Secrets empty.
- **WebSocket issues.** The browser must be able to open `/_stcore/stream`. A page of grey placeholders with `/_stcore/health` still returning `ok` means the proxy dropped the upgrade. Community Cloud forwards it. Reboot once. Do not put nginx rules or AWS endpoints in the secrets.
- **Missing application files.** The main file path is exactly `dashboard/app.py`. Branch is `main`. If Community Cloud says the file is missing, the GitHub branch does not have that commit yet.

No public Streamlit URL has been opened from this project.

## Docker

Docker was not available in the environment that prepared this file, so the image has not been built here. On a machine with Docker:

```bash
docker build -t environment-control .
docker run --rm -p 8501:8501 -e PORT=8501 environment-control
```

Then:

```bash
curl -fsS http://127.0.0.1:8501/_stcore/health
```

A healthy process prints `ok`. Open `http://127.0.0.1:8501` and confirm the SIMULATED banner. Do not pass AWS credentials into `docker run`.

If you put nginx or another proxy in front of the container, the location that serves the app needs:

```nginx
proxy_http_version 1.1;
proxy_set_header Upgrade $http_upgrade;
proxy_set_header Connection "upgrade";
```

Without those headers the health check can still say `ok` while the browser never finishes loading the page.

## What was checked locally

On 8 December 2026 at 5:57 PM IST, a clean copy of the project was made with no virtualenv and no previous build output.

- None of Vercel's entrypoint filenames exist. `dashboard/app.py` does not assign `app` or `application`. There is no `pyproject.toml`.
- A new virtualenv installed `requirements.txt`.
- `streamlit run dashboard/app.py --server.address=0.0.0.0 --server.port=8761 --server.headless=true` was started from that copy.
- `GET /_stcore/health` returned HTTP 200, body `ok`, server `uvicorn`.
- `GET /_stcore/stream` with a WebSocket upgrade returned HTTP 101 Switching Protocols.
- The HTML shell was served. The SIMULATED pages were not clicked in a browser during this run.
- Docker is not installed here, so `docker build` was not run.
- No public URL was requested. This is not a deployment.
