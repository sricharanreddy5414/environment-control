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

This needs a GitHub repository you administer. The Origin repository is not a GitHub remote, so Community Cloud cannot see it until you push a copy there. Do that only if you approve it.

1. Push the `main` branch to a GitHub repository you control.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with that GitHub user.
3. Choose **Create app**, then **Yup, I have an app**.
4. Set the repository, branch `main`, and main file path `dashboard/app.py`.
5. Open **Advanced settings**. Choose Python 3.12. Leave Secrets empty.
6. Deploy. Wait until the app shows the SIMULATED banner. Click one other sidebar page and confirm it renders.
7. If the page stays on placeholders, reboot the app from the Cloud menu. A proxy in front of Streamlit must forward `Upgrade` and `Connection` on `/_stcore/stream`. Community Cloud does that itself.

The public URL is not live until those steps succeed. This repository has not been through them.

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
