Read before editing:
1. ~/dotfiles/skills/codenav/SKILL.md
2. AGENTS.md
3. CONTEXT.md

An agent that has not read all three does not edit, install, or deploy.

# CodeNav

Timed practice at finding your way around a real open-source repo you have never seen.

## Folder map

```text
builder/        Python CLI codenav-build: snapshot, verify, propose, bundle (planned)
tasks/<repo>/   one YAML file per approved task (planned)
tasks/_proposed/  model proposals waiting for review (planned)
tasks/_eval/    the 30 labeled tasks for the reviewer gate (planned)
web/            React, Vite, TypeScript app; builds to web/dist (planned)
deploy/         nginx.conf for the static container
data/           gitignored: cloned repos and built bundles
```

The build spec is `~/Projects/specs/codenav_spec_2026-11-14.md`. The procedure lives in the playbook, not here.

## Agent skills

### Issue tracker

Issues live in GitHub Issues for SolomonSmith-dev/codenav (`gh` CLI). See `docs/agents/issue-tracker.md`.

### Triage labels

Default five roles: needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: root `GLOSSARY.md` + `docs/adr/`, created lazily. See `docs/agents/domain.md`.
