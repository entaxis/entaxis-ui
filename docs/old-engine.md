# What the checks of UI 0.6.x still need

The recipes of UI 0.6.x and the workflow of its documentation are gone (records/console-design.md D204).
The last revision with them is `391c0d9`: `git show 391c0d9:Taskfile.yml`. Their rows in
[the parity ledger](../records/parity.md) stay: 309 rows, 298 of them open on 22 December 2026.

A row closes when it names a test of the new line, or by the owner's word. Compare with the reviewed
records in `records/`. Never run the old engine for it (org adr-0075).

## The new line has a counterpart: name its test in the row

| Rows | Counterpart | Missing |
|---|---|---|
| P-portable | `task model`, `task writers:test`, `task writers:lint` | P-portable-15, 20, 29, 34, 35, 37 to 43 and 48 belong to Studio. 46 and 47 test the planner of the old command and go with it |
| P-portable-10 to 14 | `graph_search_readable_278`, `333`, `348`, `428`, `496` in `writers/layout/tests/graph.rs` | Read each against its row, then close it |
| P-build-01, 03 to 05, 07 to 09 | `task writers:pages`: each page against its golden | |
| P-http-browser | `task writers:service` against real Go services, `console.spec.mjs` for refusals | Sessions, switching the user and logout: `entaxis-ui-no-session-of-an-app` |
| P-books-01 to 06 | A page of the new writer, `spec test`, `spec explore`, `spec check-model` | The Books screen is not written in Spec yet |
| P-layout-build | `task layout:cir:test` | The gallery as a page |
| P-commands, P-check-build | `spec build`, `spec test`, `spec sim`, `spec derive`, `spec explore` | Refusing to replace edited output (P-commands-08, 11 to 13) is not compared with `spec build` yet |
| P-commands-42, 44 | `commands_layouts_320`, `360`, `385` in `writers/layout/tests/fitting.rs` | The search only. The command is below |

P-portable-45, P-library-12 and P-library-15 count mutants of old models. They say that the tests of those
models are strong and nothing about the kit, so they close with the old engine.

## It belongs to entaxis-studio

P-studio, P-check-studio, P-build-02, the rows of P-portable named above, U-task-10 to 13, U-task-16, U-cli-07
and 08. The plan is `docs/ui-for-uis.md` in entaxis-studio. The sources stay here until the rows are proven
there (the owner, 2026-12-17). An installed page without a checkout (P-check-studio-01, 03) is
`spec install` and `spec-ui source`.

## It needs something new

- **The documentation site** (`website/`, `runner/`). Its pages have to be written for the new writer, with a
  workflow that builds them by `spec build --target ui-web`. The playground and the page Grid hill climb run
  a model in the page and wait for `entaxis-ui-no-page-runs-a-model`. With the old site goes the interpreter
  `website/runtime/entaxis_systems.wasm.gz`, 4,175,593 bytes. The published site stays as it is until then.
- **The edges of a layout in the browser** (P-layout-check). The old gallery painted each cell where the
  layout library had placed it, and the old check measured those edges and the paint order in Chromium at
  375 and 1280 px, light and dark. The page writer refuses an element with a layout request (D39 in
  console-design.md), so no page of the new line has such a cell and no browser test can measure one. The
  numbers of the same cases are held by `writers/layout/tests/layout_cases.rs`. The rows stay open until
  the writer places a layout request.
- **A receipt for a lost answer** (P-library-02, 20). `console.spec.mjs` loses the answer to a POST: the
  page sends it once and the next read shows the step it took. The old page kept the key of the lost request
  and asked the service for its receipt, which also says whose request was carried out. The new line has no
  such question. The state machines of the example (P-library-03, 10, 11, 13, 14) are `spec test` and
  `spec check-model` on a fixture in Spec.
- **The rest of the tutorial** (P-tutorial). The chapter card is proven in `links.spec.mjs`
  (P-tutorial-browser-04), and rows 01 to 03 check the old browser driver. The other rows compare two
  editions of the tutorial. It uses this card itself since, so there is no second edition left to compare.
- **Outputs beside the web:** headless (`2-headless/`, P-books-07 to 09, R-headless-01, designed in
  [headless-writer.md](../records/headless-writer.md)), SwiftUI (`targets/swiftui`, P-build-06) and Qt
  (`targets/linux`, P-pages). The owner decides whether and in which form they come back. Nothing of the
  three is removed before that.
- **Commands for a search and for random walks** (U-cli-11 to 13, P-books-05, P-commands-20, 41). Spec has
  neither yet: `spec-measure-optimization`, `spec-explore-random-walks-not-built`.
- **Starting a project** (P-commands-04, 05, U-cli-01, U-guide-05). `spec create` starts one and its plan has no
  page: `spec-create-plans-no-page`.

## It goes without a replacement

P-pins, U-task-01 to 05 and U-task-14 check the release of the old engine or call other recipes. The new line
pins Spec and cir by commit. P-reviewed compared new output of the old engine with records of older output;
the records stay for the rows above.

## The sources

`0-spec` to `3-web`, `targets`, `studio`, `fixtures` and `examples` are 124 tracked files, `website` and `runner`
59. The Go files hold 1,219 lines, the JavaScript outside `writers/` 15,852. A file goes when no open row names
it and its users have a way to the new line ([old-page-packages.md](old-page-packages.md)). `ui-proof.spec` lists
the removed task files and is not run any more.
