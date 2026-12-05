# CodeNav context

Facts that go stale. When one changes, replace its sentence in the same edit.

- Status: repo created 2026-11-22. `codenav-build snapshot` and CI exist; there is no verifier, task or web app yet. Next build step is the rest of phase 1 of the spec (verifier and 15 hand-written tasks).
- Stack: Python builder run with uv and Typer; React, Vite, TypeScript web app with Monaco; IndexedDB for attempts; nginx container for local serving.
- Data folder: `~/Projects/codenav/data/` (gitignored). `data/repos/` holds clones, `data/bundles/<repo>/` holds built bundles. Both rebuild from `codenav-build snapshot`.
- Hosts: this Mac first via `docker-compose up` on http://localhost:8080. Later Cloudflare Pages at `codenav.solomonsmith.dev`; the Debian Mini over Tailscale is the fallback host.
- Remote: https://github.com/SolomonSmith-dev/codenav (public, MIT).
- Secrets: Bitwarden item `codenav`.
- Interview note: `/Users/solomonsmith/Vaults/SecondBrain/00-AI-Memory/codenav_interview_2026-11-22.md`
- Architecture note: `/Users/solomonsmith/Vaults/SecondBrain/00-AI-Memory/codenav_architecture_2026-11-22.md`
- Build spec: `/Users/solomonsmith/Projects/specs/codenav_spec_2026-11-14.md`
