# Handoff (2026-12-22)

What rests beside `main` and what each remote branch is, read against `main` `1fa6836`.
[AGENTS.md](../AGENTS.md) holds the rules and
[the roadmap](../.model/plan/roadmap.spec) the plan. It replaces the hand-over of 2026-12-18 on the
branch `eui-handoff`.

## Work that rests

Each branch is on the remote. None has a commit after 2026-12-18.

| Branch | Tip | Holds | Next step |
|---|---|---|---|
| `eui-runhost` | `aa4ffe3` | A program run inside the page: IR, the `<Program>` tag, runtime, serve headers, design record. 16 commits | Merge `main` into it, 28 files conflict. Take the browser host of `main`, then run its browser checks |
| `eui-snapshot` | `3f1130a` | Snapshot mode: recorded answers as a declared resource, a single file with no network. 1 commit | Merge `main` into it, 15 files conflict. Its decision D171 needs a new number, `main` has another D171. Then the service check |
| `eui-sourcemap` | `f96bf71` | A source map beside each page with stable element IDs. 1 commit | Merge `main` into it, 3 files conflict. Then capture the units again |
| `feat/web-phone` | `12b099e` | A phone control on the 0.6.x line. 1 commit | Read it before the media work on the new line, then delete it |

## Work in no commit

It lies in the managed trees of the workstation that has these branches, and is lost with them. Commit it
before a tree is removed.

- Tree `eui-kit-u7`, on `e102bbc`, 37 files: a page preview. `kit/PagePreview.jsx`,
  `.model/preview.spec`, a fixture, a golden page and its tests. It is on no branch. Next step: move it to
  `main` in a new tree.
- Tree `eui-snapshot`, 12 files: page timings, with a fixture and tests.
- Tree `eui-sourcemap`, 4 files: the resolver in the page's runtime with its test, and the records.

## In work

The units of this repository move to Spec 0.3. The change waits for a commit of Spec. It is not on the
remote.

## Remote branches

The four above, `main` and `eui-handoff`. This file replaces `eui-handoff`, which is deleted when the move
to Spec 0.3 lands. The branches that had landed or were replaced on `main` were deleted on 2026-12-22.
