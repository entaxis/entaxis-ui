# Handoff (2026-12-22)

What rests beside `main` and what comes next, read against `6948357`, the revision that brought the
packages to Spec 0.3. [AGENTS.md](../AGENTS.md) holds the rules and
[the roadmap](../.model/plan/roadmap.spec) the plan. [old-engine.md](old-engine.md) says what the checks of
UI 0.6.x still need, [old-page-packages.md](old-page-packages.md) what replaces the old packages.

## Next on the Spec 0.3 line

- **The next pin of Spec.** One step in `writers/Cargo.toml` and its lock, `SPEC_REV` in `Taskfile.yml`,
  `writers/fixtures/todo-docker/README.md` and [spec-0.3.md](../records/spec-0.3.md). Compare `todo.spec` and
  `routes.spec` there with `examples/e2e/todo-docker` of the new revision. Read each golden that differs
  before it is accepted.
- **`reads` on the plugin of the page writer**, with the pin that knows the field: `reads: ["ui"];` in a 0.3
  manifest, `reads = ["ui"]` in a 0.1 one. In `tools/ui-build/fixtures`: `console4-03`, `site`, `todo-03`,
  `console4`, `page`, `todo`; not in `reader4`, which declares the reader only. And in the manifest that
  README.md shows. It closes `entaxis-ui-web-refuses-a-unit-with-a-function` with a new test: a page builds
  whose unit also holds a function and a record with an `Int` field, and what the page reaches and the
  writer cannot carry is refused by name.
- **The two fields that name a type** (`valueType` in `.model/ir.spec`, `answer` in `.model/http.spec`) change
  with the reader once Spec has the form (org adr-0231). Then the consoles of the installed package build,
  and `task writers:console4` and `task writers:service` compare them with their goldens. The test
  `the_active_package_keeps_every_frozen_declaration` has to allow that change by name.
- **A page of its own in Spec 0.3.** The page fixtures are in Spec 0.1 and are upgraded in each run, so none
  can use what only the 0.3 model declares. `PAGES` in `tools/ui-build/src/pages.rs` needs a kind of page whose
  units are staged without an upgrade. A change of the active kit that changes HTML gives such a page a
  golden of its own, because the tests of the writer render the frozen kit. ListItem and
  DescriptionDetails that hold elements as a Cell does are the first case.
- **Code in the text of records** (`entaxis-ui-code-in-text-of-records`). Decided: the page says at the place
  that a field is written with code marks. The writer splits it at pairs of backquotes, reads no other mark
  there, escapes the parts as any text, and refuses an odd number with the name of the record and of the
  field. It is an exception to D97, with its reason in the record. It needs a field in the run of
  `.model/ir.spec` and a form in the JSX reader.
- **A graph of dependencies in layers** (`entaxis-ui-graph-draws-state-machines-only`).
- **Values in a page** ([page-values-design.md](../records/page-values-design.md)): the owner chose A in its
  section 6 (org adr-0235). When the request of a writer carries the evaluated values, check whether
  `spec test` can hold the comparison of `task writers:values`, and delete `tools/ui-build/src/values.rs` if it
  can.

## Repairs of the kit

- A Badge with a long word is wider than a phone. `.kit-badge` in `writers/ui-web/runtime/app.css` needs
  `overflow-wrap: anywhere`. Closing test: a state of 40 letters at 257 px in `tones.spec.mjs`.
- An action that empties a list reads each row again before the list. `reloadAfter` in
  `writers/ui-web/runtime/app.js` reloads each due query on its own. A query inside another due one has to wait
  for the outer one and to be read only if it is still on the page. Closing test: such an action gives one
  read of the list and none of a row.

## Work that rests

Each branch is on the remote. None has a commit after 2026-12-18. The conflicts are counted against
`6948357` (`git merge-tree`).

| Branch | Tip | Holds | Next step |
|---|---|---|---|
| `eui-runhost` | `aa4ffe3` | A program run inside the page: IR, the `<Program>` tag, runtime, serve headers, design record. 16 commits | Merge `main` into it, 31 files conflict. Take the browser host of `main`, then run its browser checks |
| `eui-snapshot` | `3f1130a` | Snapshot mode: recorded answers as a declared resource, a single file with no network. 1 commit | Merge `main` into it, 17 files conflict. Its decision D171 needs a new number, `main` has another D171. Then the service check |
| `eui-sourcemap` | `f96bf71` | A source map beside each page with stable element IDs. 1 commit | Merge `main` into it, 4 files conflict. Then capture the units again |
| `feat/web-phone` | `12b099e` | A phone for one SIP call, on the 0.6.x line. 1 commit | Do not land it. A phone on the new line starts from its table of phases (`3-web/entaxis-ui-phone.spec`), its wire profile (`records/phone.md`) and the cases of its browser test. `phone.mjs` is written by hand and is replaced |

## Work saved on local branches

Three local branches of the workstation hold work of 2026-12-18 as it was, saved and not finished. None
is on the remote: nobody has scanned the files, and this repository is public. Scan one before it is
pushed. Its commit message lists the checks that have not run and what is missing.

| Branch | Commit | On | Holds |
|---|---|---|---|
| `eui-kit-u7-saved` | `aa85c1c` | `e102bbc` | A page preview, 37 files. 15 files conflict |
| `eui-snapshot-saved` | `388f023` | `eui-snapshot` | Page timings, 12 files. With its base 20 files conflict |
| `eui-sourcemap-saved` | `ed8801c` | `eui-sourcemap` | The resolver of the source map, 4 files. With its base 6 files conflict |

## Remote branches

The four above and `main`.
