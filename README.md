# CodeNav

Timed, scored practice at finding your way around a real open-source codebase you have never seen. Read a prompt such as "find where HTTP requests are dispatched", click the line, get a score and a replay of your path.

Version 1 uses pinned snapshots of Flask, httpx and FastAPI. There are no accounts. Your attempts stay in your own browser.

Status: early build. The Snapshot builder works. The web app is not written yet.

## Install

Needs Docker with standalone `docker-compose`, uv, and Node 22.

```bash
git clone https://github.com/SolomonSmith-dev/codenav.git
cd codenav
mkdir -p data
```

## Seed

Build a snapshot of `flask` or `httpx` into `data/bundles/<repo>/`. Give the full 40 character commit sha:

```bash
uv run codenav-build snapshot --repo flask --sha <sha>
```

A snapshot keeps the repo's text files. The build fails if the license is not MIT, BSD-2-Clause, BSD-3-Clause or Apache-2.0, or if the result is over 3,000 files or 15 MB.

## Run locally

```bash
npm --prefix web run build
docker-compose up
```

Then open http://localhost:8080.

## License

MIT. Each snapshot keeps its own upstream license inside its bundle.
