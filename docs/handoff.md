# Handoff (2026-12-22)

What rests beside `main`, read against `main` `cb8f048`. [AGENTS.md](../AGENTS.md) holds the rules and
[the roadmap](../.model/plan/roadmap.spec) the plan. It replaces the hand-over of 2026-12-18 on the
deleted branch `eui-handoff`.

## Work that rests

Each branch is on the remote. None has a commit after 2026-12-18.

| Branch | Tip | Holds | Next step |
|---|---|---|---|
| `eui-runhost` | `aa4ffe3` | A program run inside the page: IR, the `<Program>` tag, runtime, serve headers, design record. 16 commits | Merge `main` into it, 28 files conflict. Take the browser host of `main`, then run its browser checks |
| `eui-snapshot` | `3f1130a` | Snapshot mode: recorded answers as a declared resource, a single file with no network. 1 commit | Merge `main` into it, 15 files conflict. Its decision D171 needs a new number, `main` has another D171. Then the service check |
| `eui-sourcemap` | `f96bf71` | A source map beside each page with stable element IDs. 1 commit | Merge `main` into it, 4 files conflict. Then capture the units again |
| `feat/web-phone` | `12b099e` | A phone for one SIP call, on the 0.6.x line. 1 commit | Do not land it. A phone on the new line starts from its table of phases (`3-web/entaxis-ui-phone.spec`), its wire profile (`records/phone.md`) and the cases of its browser test. `phone.mjs` is written by hand and is replaced |

## Work saved on local branches

Three local branches of the workstation hold work of 2026-12-18 as it was, saved and not finished. None
is on the remote: nobody has scanned the files, and this repository is public. Scan one before it is
pushed. Its commit message lists the checks that have not run and what is missing.

| Branch | Commit | On | Holds |
|---|---|---|---|
| `eui-kit-u7-saved` | `aa85c1c` | `e102bbc` | A page preview, 37 files. 15 files conflict with `main` |
| `eui-snapshot-saved` | `388f023` | `eui-snapshot` | Page timings, 12 files. With its base 17 files conflict |
| `eui-sourcemap-saved` | `ed8801c` | `eui-sourcemap` | The resolver of the source map, 4 files. With its base 6 files conflict |

## In work

The units of this repository move to Spec 0.3. The change waits for a commit of Spec. It is not on the
remote.

## Remote branches

The four above and `main`. The branches that had landed or were replaced on `main`, `eui-handoff` among
them, were deleted on 2026-12-22.
