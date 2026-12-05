# Agent rules for CodeNav

## Who does what

- Agents build on feature branches and open draft PRs. Solomon merges. No agent merges or pushes to `main` after the initial setup commits.
- One session owns a subject. Two agents do not edit the same file.

## Checks

The full suite, once the code exists:

```bash
uv run ruff check builder && uv run mypy builder && uv run pytest builder
uv run codenav-build verify
npm --prefix web run test && npm --prefix web run build
docker-compose config
```

`codenav-build verify` and `web/` do not exist yet, so today skip those two lines. For the container check, use standalone `docker-compose`; the `docker compose` plugin fails on this Mac.

## Stack

Tool versions read from this Mac on 2026-11-22: Node v22.23.4, npm 10.9.9, uv 0.11.2, Python 3.14.10, Docker Compose 5.7.0, pre-commit 4.5.1. Library versions get pinned in `pyproject.toml`, `uv.lock`, `web/package.json` and `web/package-lock.json` when those files are created; read them from the files, not from memory. Commit both lockfiles.

## Hard rules

- No model key in the web bundle. Keys live only in a gitignored `.env` for the offline `propose` CLI. The Bitwarden item is `codenav`.
- Snapshot licenses must be on the allowlist: MIT, BSD-2-Clause, BSD-3-Clause, Apache-2.0.
- No model grades answers. Answers are line ranges checked by code.
- No live GitHub API fetches at play time. No language server or go-to-definition.
- No accounts, server or leaderboard in Version 1.
- Never commit `data/`, `.env`, or cloned repos.

## Shell notes

Use `/bin/ls`, `/usr/bin/grep`, `/bin/cp -f`, `/bin/rm -f`. Never bare `cp` or `rm`.
