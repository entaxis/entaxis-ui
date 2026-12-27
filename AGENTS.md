# Entaxis UI

Read `../org/docs/rules/agent-rules.md` before you work: org's rules book (`org/.model/rules.spec`)
binds every session and sub-agent (`adr-0206`). A brief to a sub-agent starts with
`../org/docs/rules/wave-brief.md`. This file is an orientation map only.

Portable JSX and behavior, Kit, renderers, Web framework and Studio (`entaxis/entaxis-ui`, public).

## Layout

| Path | What |
|---|---|
| `0-spec/`, `1-kit/`, `2-web/`, `3-web/`, `studio/` | Numbered UI layers and Studio (`.spec` sources; `ui-proof.spec` checks boundaries) |
| `writers/` | `spec-ui` writer (`ui-web`, `ui-reader`, `ui-model`, `layout`, `run-host`) |
| `.model/plan/roadmap.spec` | Open work and ownership |
| `records/` | Migration inventory (`migration.md`), parity ledger (`parity.md`), review (`review.md`), `spec-0.3.md` |
| `entaxis-ui.md`, `docs/old-engine.md` | Product design and parity proofs |

## Commands

Run builds and tests through `slot --timeout 30m` on a build node (never `slot --local`):

- `slot --timeout 30m task check` — full gate (`SPEC_REV` in `Taskfile.yml`, `CIR_REV` in `Layout.yml`).
- `slot --root "$FORMATS_SOURCE" task files` — check tracked file rules before push.
- `slot task writers` — build pinned `spec-ui` writer (`spec-ui --version --json`).
