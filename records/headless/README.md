# Headless records

Reviewed records of UI 0.6.x for the phase 2 headless writer ([design](../headless-writer.md) §2.3, §6.5, §7). The writer's `offer.json`, `fixtures.json` and `books.json` are compared with them as whole files (`diff -u`, §2.4).

Captured on 2026-12-17 at commit 782a579 on a clean tree with entaxis-systems 0.7.3 (commit deb06b0c, zigrealize 31137c16, catalog 52ace167). The commands below ran twice and gave byte-equal records. The records hold no timestamp, path, user or host name.

| Record | Bytes | Encoding (§2.3) |
|---|--:|---|
| [offer.json](offer.json) | 146 | E1, `to_json` |
| [fixtures.json](fixtures.json) | 4,282 | E1, `to_json` |
| [books.json](books.json) | 117,256 | E2, `query --lines` |

## Commands

Run from the root of revision `391c0d9`, whose `task releases` downloads and verifies the release. `ui`, `library` and `books` are the worlds `UI`, `LIBRARY` and `BOOKS` of its `Taskfile.yml`.

```sh
task releases
R=build/releases/entaxis-0.7.3-x86_64-unknown-linux-gnu
export ENTAXIS_RUN_HOME="$PWD/build/run"
ui() {
  "$R/bin/entaxis-systems" -w 0-spec -w studio/analysis/entaxis-ui-tools.spec -w targets/web -w 2-headless -w targets/swiftui -w fixtures/portable.spec -w fixtures/delivery.spec -w fixtures/appearance.spec -w "$R/systems/specs" --closure entaxis-ui-delivery "$@"
}
library() {
  "$R/bin/entaxis-systems" --no-stdlib -w 0-spec -w 1-kit -w examples/books/books-app.spec --closure ui-books "$@"
}
books() {
  "$R/bin/entaxis-systems" --no-stdlib -w 0-spec -w 1-kit -w 2-web -w 2-headless -w targets/web -w "$R/systems/specs/std/html.spec" -w "$R/systems/specs/pillars/information.spec" -w "$R/systems/specs/pillars/logic.spec" -w studio/analysis -w examples/books/books-app.spec -w fixtures/books-targets.spec -w ui-preview.spec --closure ui-preview "$@"
}
mkdir -p build/headless build/books records/headless
```

The example cases of the offer and the fixtures are read from the function examples, as `vectors` lists them:

```sh
ui vectors \
  --function entaxis-ui/eui_borrow \
  --function portable-fixtures/fixture_read \
  --function portable-fixtures/fixture_calls \
  --function portable-fixtures/fixture_translation \
  --function portable-fixtures/fixture_projection \
  --function portable-fixtures/fixture_reorder \
  --function portable-fixtures/fixture_keys \
  --function portable-fixtures/fixture_target \
  --function portable-fixtures/fixture_slot \
  --function portable-fixtures/fixture_recheck \
  --function portable-fixtures/fixture_rebind \
  --function portable-fixtures/fixture_bad \
  --function portable-fixtures/fixture_asset \
  --function entaxis-ui-delivery/fixture_malformed \
  --function entaxis-ui-delivery/fixture_shared \
  --function entaxis-ui-delivery/fixture_ready \
  --out build/headless/vectors.json
```

### offer.json

```sh
ui query 'input | select to_json(map(it.functions["entaxis-ui/eui_borrow"].examples,
    |e| eui_observe_offer(eui_borrow(e.args[0], e.args[1], e.args[2], e.args[3]))))' \
  --in build/headless/vectors.json --lines --exit-status > records/headless/offer.json
```

Holds `eui_observe_offer` (design §1.2) of each `eui_borrow` example, a list of maps with the eight members `role`, `name`, `action`, `argument`, `availability`, `enabled`, `status` and `revision`.

Serves P-portable-21 (the `eui_borrow` example, repeated in P-portable-33, P-layout-analytic-08, P-library-07 and P-pages-04) and the line `eui_observe_offer` of design §5.5. No check called the offer observation before, so [the ledger](../parity.md) has no row of its own for it.

Review: holds what §2.3 asks for. Its eight values equal the example's declared `BorrowView`, mapped as §1.2 says. The examples hold one offer: book `b`, availability `unknown`, disabled. An enabled offer and a non-ASCII status are not held. Adding a case would change a `.spec` file, which the freeze forbids.

### fixtures.json

```sh
ui query 'input | select to_json(
    map(it.functions["portable-fixtures/fixture_read"].examples, |e| {fixture: "fixture_read", case: e.args, result: fixture_read()})
    + map(it.functions["portable-fixtures/fixture_calls"].examples, |e| {fixture: "fixture_calls", case: e.args, result: fixture_calls(e.args[0])})
    + map(it.functions["portable-fixtures/fixture_translation"].examples, |e| {fixture: "fixture_translation", case: e.args, result: fixture_translation(e.args[0])})
    + map(it.functions["portable-fixtures/fixture_projection"].examples, |e| {fixture: "fixture_projection", case: e.args, result: fixture_projection(e.args[0])})
    + map(it.functions["portable-fixtures/fixture_reorder"].examples, |e| {fixture: "fixture_reorder", case: e.args, result: fixture_reorder()})
    + map(it.functions["portable-fixtures/fixture_keys"].examples, |e| {fixture: "fixture_keys", case: e.args, result: fixture_keys()})
    + map(filter(it.functions["portable-fixtures/fixture_target"].examples, |e| e.args == ["headless/1"]), |e| {fixture: "fixture_target", case: e.args, result: fixture_target(e.args[0])})
    + map(it.functions["portable-fixtures/fixture_slot"].examples, |e| {fixture: "fixture_slot", case: e.args, result: fixture_slot(e.args[0])})
    + map(it.functions["portable-fixtures/fixture_recheck"].examples, |e| {fixture: "fixture_recheck", case: e.args, result: [fixture_recheck()[1], fixture_recheck()[3]]})
    + map(it.functions["portable-fixtures/fixture_rebind"].examples, |e| {fixture: "fixture_rebind", case: e.args, result: fixture_rebind()})
    + map(it.functions["portable-fixtures/fixture_bad"].examples, |e| {fixture: "fixture_bad", case: e.args, result: fixture_bad(e.args[0])})
    + map(it.functions["portable-fixtures/fixture_asset"].examples, |e| {fixture: "fixture_asset", case: e.args, result: fixture_asset()})
    + map(it.functions["entaxis-ui-delivery/fixture_malformed"].examples, |e| {fixture: "fixture_malformed", case: e.args, result: map([merge(fixture_card(), {href: "invalid:chapter"}), merge(fixture_card(), {content: []}), merge(fixture_card(), {name: ""})], |bad| !eui_observe_chapter(bad).available)})
    + map(filter(it.functions["entaxis-ui-delivery/fixture_shared"].examples, |e| e.args == ["headless/1"]), |e| {fixture: "fixture_shared", case: e.args, result: fixture_shared(e.args[0])})
    + map(it.functions["entaxis-ui-delivery/fixture_ready"].examples, |e| {fixture: "fixture_ready", case: e.args, result: map([eui_chapter_definition(), eui_borrow_definition()], |d| len(eui_compile(d, "headless/1").findings) == 0)}))' \
  --in build/headless/vectors.json --lines --exit-status > records/headless/fixtures.json
```

Holds `[{case, fixture, result}]` with 37 entries, one per `headless/1` example case of the rows P2 to P16 of design §5.1, in row order. `fixture` names the 0.6.x function. `case` is the example's argument list as `vectors` prints it. `result` is the value 0.7.3 returns, including finding codes (§2.5). P17 is `offer.json`. P1, P18 and P19 check the world, the boundary and the format, and return no fixture result.

| fixture | cases | headless rows only |
|---|--:|---|
| `fixture_read`, `fixture_reorder`, `fixture_keys`, `fixture_rebind`, `fixture_asset` | 1 each | |
| `fixture_calls`, `fixture_translation` | 2 each | |
| `fixture_projection`, `fixture_slot` | 3 each | |
| `fixture_bad` | 17 | |
| `fixture_target`, `fixture_shared` | 1 each | the case `headless/1` |
| `fixture_recheck` | 1 | rows 2 (mutated digest) and 4 (empty text key) |
| `fixture_malformed` | 1 | the conjunct `!eui_observe_chapter(bad).available` for each malformed view |
| `fixture_ready` | 1 | the two `headless/1` compile conjuncts: ChapterLink, BorrowControl |

Serves P-portable-23 (the `portable-fixtures` examples except `fixture_markup`, which is web output), P-portable-19 (the `headless/1` rows of `fixture_malformed`, `fixture_shared` and `fixture_ready`) and P-build-03 (the `headless/1` rows of `fixture_ready`).

Review: holds what §2.3 and §2.5 ask for. Every whole-function result equals the example's declared value. The three partial results equal the matching parts of their declared values. They use the fixture's own expressions over existing functions, since a function returning only the `headless/1` rows would be a new declaration. `fixture_translation` pins the E1 escaping that §2.3 left open: `to_json` of 0.7.3 writes non-ASCII as raw UTF-8 (the Arabic words, the em dash) and the newline as `\n`. §5.1 counts 19 negative definitions for P12. The examples hold 17, as P-portable-23 counts.

### books.json

```sh
library check-model ui-books/Library --no-reduce --graph build/books/graph.json
library derive-suite ui-books/Library --depth 12 --out build/books/derived.yaml
books query 'package ui-book-checks | select first(map([screen_playback(books_screen(), inputs.graph)],
    |m| {observed: headless_screen(m), first: m.first, paths: headless_paths(m),
      keyboard: keyboard_paths(m, headless_paths(m)), steps: books_visits(m),
      playback_plan: playback_plan(m, inputs.suite), walk_plan: walk_plan(m, 104729, 16, 12)}))' \
  --in graph=build/books/graph.json --in suite=build/books/derived.yaml --lines --exit-status > records/headless/books.json
```

The first two commands are those of `task books`. They write the inputs where the `BOOKS` world's `ui-preview` reads them, so the world loads whole.

Holds the members §2.3 names, in this order: `observed`, `first`, `paths`, `keyboard`, `steps`, `playback_plan` over the derived suite, and `walk_plan` with seed 104729, 16 walks and depth 12.

Serves P-books-07 (the plan `books_review` writes), P-books-08 (the plan the browser replays), P-books-09 (the values of `same-outcomes`, `keyboard` and `exploration`), U-guide-02 and U-guide-03. It reads the outputs of P-books-03 and P-books-04.

Review: holds what §2.3 asks for.

- `observed`, `first`, `paths`, `keyboard` and `steps` equal the members of `books_review` that `task books` writes to `coverage.json`.
- The values match `ui-screen/Screen`. It has 20 components, 20 states, 88 paths and 72 keyboard paths. Every visit is accepted except the second, with the expected north and south values. The `playback_plan` trace indices equal the keyboard indices. Its refusals are `cancel/closed`, `choose/closed`, `edit/busy` and `save/closed`. `walk_plan` holds 16 walks of 12 steps.
- Not held: the 14 witnesses themselves, which are in `derived.yaml`. Also not held: the bound, prefix and seed properties of `exploration` and the negative cases of `reject-incomplete`. These are properties of functions, not plan values, and stay on 0.6.x (§6.7 A).
- `graph.json` records the time it was written (`written`) and differs between runs. `books.json` does not read that field.
- Books stays blocked for the writer (§3.3). The record is the reference for when spec exports the graph, the witnesses and `uniform`.
