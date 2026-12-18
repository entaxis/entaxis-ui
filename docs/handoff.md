# Hand-over of the entaxis-ui session (2026-12-18)

The session that ran the move of this repository to Entaxis Spec stopped on the owner's order of 2026-12-18, relayed by entaxis-org: sessions whose work does not back another project's priority work hand off. None of this repository's open work backs it. Every sub-agent stopped at a clean point; no build job of this session is queued or running.

Read [AGENTS.md](../AGENTS.md) first. Its rules stay in force: managed worktrees, the bot, the privacy hook, every build and test through the build pool, at most 5 sub-agents, no workarounds (org adr-0010), and the owner's rule of 2026-12-18 that no Python or shell script enters any branch (shell logic in a Taskfile `cmds` block counts).

## main

`e102bbc` (e102bbc9843b8de6461a7acb03c97e86de7c5e95). Since 20b8dd0 it landed, each with a full gate on its exact commit:

- b951db0: the compact console and its seed; the application kit and document bands; MachineGraph with ui-layout built to wasm into spec-ui; the code editor; the kit gaps; model/2 runtime values; IntegerField; spec-plugin/3 at spec main d458bb2 (routes, resources, images and logos); per-row names, closed sets, decimal and duration literals; live-graph marks; the Studio approval fixes and `records/gate-runs.md`.
- b335211: a live graph in a hidden tab or Disclosure is placed once it is rendered (D167).
- e102bbc: the graph marks `maybe` and `failing` with a legend (D168); nested self-loops (D169).

## Open branches (all pushed)

| Branch | Tip | Holds | Missing |
|---|---|---|---|
| eui-batch-i | e6a1acd | D170: a Disclosure is `available` without a note, used by the console; e6a1acd lets `check:studio` run 45 minutes until the Studio waits land | Gate on e6a1acd: check:build and check:studio passed (Studio review 1,111 s); check:cir and the build-node checks were stopped by the hand-over. Rerun those two, then land. |
| eui-batch-i-studio-pin | fb472e7 | The commit entaxis-studio's systems-N preview pins (D170 before its rebase) | Keep until studio pins main. |
| eui-studio-waits | b24d94d | No fixed per-action clock in the Studio checks: interaction tests, replays, review, website review and campaign; one bound per job; records | One `check:studio` on b24d94d (its website and interact steps passed before the stop). Then set AGENTS.md back to `--timeout 30m` for check:studio and add the no-script rule there. |
| eui-runhost | aa4ffe3 | A program run in the page on entaxis-host-web 0313f7f: IR, the `<Program>` tag, RunStatus, RunLog, ActionButton, writer ui-web/10 with the `serving` option, runtime, serve.mjs isolation headers, the Rust tool `writers/run-host-tool` in place of the removed build script, `records/run-host-design.md` | B2 (interpreted form) waits for cir's host pin and cir's echo fixture (cir branch cir-runweb-stack); B5 (console against an in-page todo service) waits for spec's service main (SPEC-1, after the systems-N switch) and records in the page host (HOST-4). The workstation has wasm-bindgen 0.2.129 and the pinned crates need 0.2.130; the build of the host files runs on the build node. Gate. |
| eui-snapshot | 3f1130a | U8 snapshot mode (D171): recorded answers as a declared resource (`recorded-answers/1`, `writers/ui-web/runtime/recorded.schema.json`), no network, a single file that opens from file:// | `writers:service` (the real `spec build` of `writers/fixtures/snapshot/build.spec`) and Boundary. U12 page timings (D172) is written but uncommitted in the tree: `.model/http.spec`, `writers/ui-web/src/compile.rs`, `writers/ui-web/runtime/app.js`, `strings.test.mjs`, `tests/browser/server.mjs`, and new `writers/fixtures/jsx/timings/`, `writers/ui-reader/tests/timings.rs`, `writers/ui-web/runtime/timings.test.mjs`, `writers/ui-web/tests/browser/timings.spec.mjs`, `writers/ui-web/tests/timings.rs`. To do: the timings entry in `with_of` of `writers/ui-reader/tests/common/mod.rs`, capture `writers/fixtures/timings/Timings.spec`, bless `timings-page`, D172 and its ir-mapping row, all checks. |
| eui-sourcemap | f96bf71 | U6: `<stem>.sourcemap.json` beside every page (`ui-web/sourcemap/1`), stable element ids that survive unrelated edits, components and uses, the action inventory | Uncommitted in the tree: `records/console-design.md` (D180-D185, gaps S-17 and S-18), `records/parity.md` (13 rows re-phased by org's Q9 A: six to phase 3, seven to phase 5), `writers/ui-web/runtime/app.js` (`sourceOf`, `idMatches`, `lineColumn`), `writers/ui-web/runtime/sourcemap.test.mjs`. To do: read.json capture for console and kit, re-bless single-file, node tests, clippy, fmt, browser, service, spec check, Boundary. S-17 (no reader provenance in a writer request) and S-18 (absolute paths of installed packages) go to entaxis-spec through entaxis-org. |
| eui-spec03-main | 8d85de6 | The spec 0.3 / model/2 line on main b951db0, pinned to spec w16-sysn d3624f3d: the console on spec-service/4, the reader over /4, writers:console4; all checks passed; 83 obligations (main 78) | Stays a branch until spec's systems-N line reaches spec main; then rebase onto main and gate. |
| eui-gate-record, eui-batch-b to eui-batch-h, eui-compact, eui-editor, eui-graph, eui-kit-gaps, eui-followups2, eui-plugin3, eui-studio-pin, eui-spec03 | | Landed on main or superseded | Delete when no repository pins them. |

## Open trees (worktree CLI, repository entaxis-ui)

- eui-batch-i, eui-studio-waits, eui-runhost, eui-spec03-main, eui-spec03: clean.
- eui-snapshot: U12 uncommitted (above).
- eui-sourcemap: records and runtime resolver uncommitted (above).
- eui-kit-u7: U7 PagePreview, uncommitted on e102bbc. Modified: `.model/ir.spec`, `records/console-design.md`, `records/ir-mapping.md`, `writers/fixtures/jsx/refusals/expected.tsv`, `writers/fixtures/kit/README.md`, `writers/jsx-syntax/src/{lib,slice}.rs`, `writers/jsx-syntax/tests/parse.rs`, `writers/ui-reader/src/{lib,resolve}.rs`, `writers/ui-reader/tests/common/mod.rs`, `writers/ui-web/runtime/{app.css,app.js,strings.test.mjs}`, `writers/ui-web/src/{compile,html,messages,page}.rs`, `writers/ui-web/tests/browser/server.mjs`, `writers/ui-web/tests/marks.rs`, goldens `brand-console/app.css`, `console-kinds/app.css`, `marks-page/app.css`, `single-file/figures.html`. New: `.model/preview.spec`, `kit/PagePreview.jsx`, `writers/fixtures/jsx/preview/`, `writers/fixtures/kit/PagePreview.spec`, `writers/fixtures/preview/`, `writers/ui-reader/tests/preview.rs`, `writers/ui-web/runtime/preview.test.mjs`, `writers/ui-web/tests/browser/preview.spec.mjs`, `writers/ui-web/tests/golden/preview-page/`, `writers/ui-web/tests/preview.rs`. Measured keys: the page `$` gets width, height, overflow, scroll; each element with an id also reach, footprint, visible. Chromium ignores an iframe's `color-scheme`, so a System-mode page honours `data-ui-scheme` on its root (D191). To do: rerun the preview input test and the no-page-words check, run the preview browser test, clippy and fmt (`slice.rs` imports were edited by hand), capture the units with `spec read`, kit README counts, D190 and D191, writers:browser, writers:service, Boundary.
- eui-kit-fixes: clean at e6a1acd; nothing edited. Design for the three defects studio found, ready to build:
  1. `.ui-panel` (`writers/ui-web/runtime/app.css` line 917) needs `min-inline-size: 0`; check `.Column`, `.Row` and `.kit-panel` for the same cause. A DataTable in SegmentedTabs widens the page to 446 px at 257, 320 and 390 px.
  2. A token `size-target` (Spacing, 44 units) in both modes of `.model/theme.spec`, and a `@media (pointer: coarse)` block giving buttons, tab labels, Disclosure summaries and inputs that minimum width and height. SubmitButton is 33 px high and tab labels and summaries 29 px under a coarse pointer today.
  3. `language : Text = "en"` on `ui::Page`, a writer rule refusing a tag that is not BCP 47 by name, `<html lang>` written by `index_html` in `writers/ui-web/src/page.rs`; set it in `console/page.spec` and every fixture page. Gap for entaxis-org: the catalog's `contracts::document` Document has no language field.
- eui-demo-run: clean at b951db0; builds the demo below.
- eui-handoff: this file.
- Spec trees of this session (repository spec): eui-spec-main3 holds the d458bb2 CLI the writers' checks use; eui-spec03-d362 the d3624f3d CLI of the spec 0.3 line; the others are older pins and can go.

## Services kept running

- The todo console demo on port 7430, built from main b951db0, seeded (milk and bread Open, eggs Done, carolNotes Absent): two transient user units, `entaxis-ui-demo-todo-web` (serve.mjs on 7430, `/api` to 7431) and `entaxis-ui-demo-todo-service` (the Go service on 7431). Stop with `systemctl --user stop entaxis-ui-demo-todo-web entaxis-ui-demo-todo-service`. Rebuild with `task demo:todo:build` in a tree at main.

## Binaries

This session installed nothing under the user's bin directory. It built spec CLIs inside spec worktrees (above) and `build/spec-cli` inside trees through `task spec-cli`. The installed `cir` and `cir-read-rust` belong to the cir session (cir main ebbcd8fd at the stop); `task layout:wasm` uses them unpinned, so graph.wasm can change with a cir install.

## Orders and gaps waited on

- No scripts (owner, 2026-12-18; org accepted the plan): new-line Taskfile tasks move their logic into a Rust tool crate in `writers/`, one command per task, first spec-cli's revision check, writers:* and layout:wasm (with a pin and check of cir's revision); 0.6.x-only tasks keep their commands until they retire with the old engine. 47 of 56 tasks hold shell logic today.
- The old engine (`entaxis-systems`) is to be replaced entirely by the Rust stack. Only the 0.6.x line uses it. First to move: `layout:analytic`'s 71 scenarios. 50 have cir tests in `writers/layout/tests`; 3 web-target and 18 old UI-model cases need counterparts (ui-web tests, spec check rules, writer refusals), mapped case by case in `records/parity.md`.
- entaxis-studio's plan for the "UI for UIs" (`docs/ui-for-uis.md` in entaxis-studio, decided by org): asks U1-U14 to this repository. Started: U6, U7, U8, U12 (branches above). Queued in this order: the three kit defects, a list index in JSX expressions (`span.lines[0]`, out of range is absent), U10 (form example), U1 observer and U2 driver as spec-plugin Observer programs, U11 ThemeSearch, U3 verify, U4 layout rules as ui-layout functions, U5 spacing values as a spec unit (Q11 A), U9 JSX literal edits, U13 `dev --ui` starting entaxis-studio, U14 ledger citations.
- Gaps open with other sessions: spec's secret type (spec B14; one more writer refusal when it exists); SPEC-1 and HOST-4 for the in-page service; cir's echo fixture and host pin; S-17 and S-18 from the source map.
- spec main a2de68f0 (after the stop) holds the ProgramOf and frontEndOf design (docs of the run-host's SPEC-2 and SPEC-3) and changes spec-model/1's simulator: moved trace lines carry `node` (`type:T/transition:<i>`), `spec sim --step` returns `{outcome, state, enabled, line}`, and `--step --initial` now returns `{state, enabled}` (breaking). spec-model/2 gets the same with w16-sysn. The recorded simulator answers in `writers/fixtures/plugin4/sim-v2-*.json` come from spec-model/2; recapture them when eui-spec03-main moves to a pin with this change.
- The theme and console work: the owner's look (tokens only, dark default, a brand overlay) is on main; the next console change is to show `unknown` commands as a neutral note on the /4 line (done on eui-spec03-main).

## Next three steps

1. Land eui-batch-i: rerun `check:cir` and the build-node checks on e6a1acd, then fast-forward main and tell entaxis-spec-plugins (studio pins it).
2. Stack eui-studio-waits (with AGENTS.md back to 30 minutes and the no-script rule), eui-runhost, eui-snapshot, eui-sourcemap and the finished kit work on main, and gate the stack once on its tip.
3. Build the three kit defects from the design above, then the JSX list index, and send studio each commit.
