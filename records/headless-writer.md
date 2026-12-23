# Headless writer

Replaced on 2026-12-23 by decision of the organization: no program is written for the headless output. The resolver in Entaxis Spec gives what it observes ([A screen in a terminal](terminal-design.md), §1). What follows is the record of the earlier design; its §1 still says what 0.6.x produces, and the rows of the [parity ledger](parity.md) are proven against that.

Design of phase 2 of [the move to Entaxis Spec](migration.md#move-to-entaxis-spec): "A headless writer whose observations on the existing fixtures equal the reviewed records of `task reviewed`." The owner's rule of 2026-12-17: no feature of 0.6.x may be lost. Org decision adr-0017 of 2026-12-17 keeps layout in Entaxis Spec (§4). No writer code exists.

Line numbers refer to this repository at d10ca9f and to the spec repository at main 1a9594c (`docs/plugins.md` §6, `docs/contracts.md` §1, `docs/manifest.md`, `docs/queries.md`, `docs/design.md` §1–3, `crates/protocol/schemas/`). Phase 1 has not started: this tree has no `.model/` and no project manifest `.spec`. Phase 2 needs the phase 1 IR.

## 1. What the 0.6.x headless target produces

Three packages under `2-headless/`, in the layer `headless`, which may use `portable` only (`ui-proof.spec:28`), and the `headless/1` profile of the engine.

### 1.1 Chapter observation (C01)

`ChapterObservation` (`2-headless/entaxis-ui-headless.spec:6-13`), made by `eui_observe_chapter` (`:16-25`) from a `ChapterView` that `eui_chapter` projects (`0-spec/entaxis-ui.spec:165-183`).

| Field | Type | Produced at |
|---|---|---|
| `instance` | `List<String>` | `:18`, from `["chapters", key, link id]` (`entaxis-ui.spec:175`) |
| `role` | `String` | `:19`, from `lower(kind)`, `"link"` (`entaxis-ui.spec:176`) |
| `name` | `String` | `:20`, the label binding `c.title` (`entaxis-ui.spec:172,177`) |
| `content` | `List<String>` | `:21`, the texts of the Column's children in order (`entaxis-ui.spec:178,186-188`) |
| `destination` | `UiRoute {route, id}` | `:22`, `{route: "chapter", id: key}` (`entaxis-ui.spec:179`) |
| `available` | `Bool` | `:23`, `ChapterView.available` and `eui_valid_chapter` (`entaxis-ui.spec:151-161,173`) |

`ChapterView.href` is dropped: the semantic route is not a URL (`fixtures/portable.spec:71`). Input: `fixture_card()` (`portable.spec:6-16`).

Held by `records/chapter/observation.json`: written by `task render` (`Taskfile.yml:234`, `to_json(fixture_read())`), diffed by `task reviewed` (`Taskfile.yml:259-261`). Also held by its digest in the manifest assets (`fixtures/delivery.spec:98`) and origins (`:119`), the example `fixture_read` (`portable.spec:76-91`), `fixture_malformed` (`delivery.spec:27-43`, `available` false for three malformed views) and `fixture_shared` (`delivery.spec:155-181`, agreement with the engine).

### 1.2 Offer observation

`eui_observe_offer` (`entaxis-ui-headless.spec:28-39`) maps a `BorrowView` (`entaxis-ui.spec:58-66`, made by `eui_borrow` at `:191-209`) to `Map<String, String>`: `role` `"button"` (`:30`), `name` from the label (`:31`), `action` (`:32`), `argument` from the book (`:33`), `availability` (`:34`), `enabled` as text (`:35`), `status` from the message (`:36`), `revision` as text (`:37`).

Held by nothing. No task, record or example calls it. The manifest lists `action` among the observations of `headless/1` (`records/chapter/manifest.json`, `profiles[1]`).

### 1.3 Profile `headless/1` and projection

| Output | Fields | Produced at | Held by |
|---|---|---|---|
| Profile | `target`, `kinds` (Column, Link, Text, Row, Stack, Slot, Choose, Repeat, Button, Image, Scroll, Heading, Group, Run), `actions` (borrow, refresh), `observations` (name, content, route, action, layout-request) | `eui_profile`, `0-spec/entaxis-ui-engine.spec:43-78` | `manifest.json` `profiles[1]` (`delivery.spec:81-84`, `Taskfile.yml:229`) |
| Program | `definition`, `profile`, `digest`, `findings` | `eui_compile` `:337-349`, struct `:35-40`; `eui_check` `:285-306`, `eui_contract` `:247-281` | examples, §5.1 |
| Definition digest | `sha256:` and the hex digest of the canonical definition | `eui_digest` `:309-334` | `manifest.json` `definitions` (`delivery.spec:77-80`); `records/library.json` `definition` (`Taskfile.yml:265-268`) |
| Update | `tree {epoch, revision, focus, nodes}`, `findings` | `eui_project`, `0-spec/entaxis-ui-engine/projection.spec:266-301`; `eui_commit_tree` `:304-344`; structs `:50-61` | examples, §5.1 |
| Instance | `id`, `path` (JSON list of typed segments), `ancestors`, `generation`, `kind`, `role`, `order`, `text`, `name`, `argument`, `destination`, `action`, `enabled`, `layout` (the request, copied at `:222`), `draft` | `eui_resolve` `:184-224`, struct `:31-47`; keys `eui_key` `:76-85` | examples, §5.1 |
| Finding | `code`, `severity`, `phase`, `component`, `path`, `target`, `observed`, `correction`, `span?` | struct `entaxis-ui-engine.spec:14-24`; codes `:81-103` | examples, §5.1 |

The chapter has two routes in 0.6.x: the typed adapter `eui_chapter` and the general engine. `fixture_shared` requires both to agree on role, name, enabled, argument, destination and texts. No reviewed record holds a projection. The examples of `portable-fixtures` and `entaxis-ui-delivery` hold them, run by `task portable` (`Taskfile.yml:96`).

### 1.4 Screen walk (Books)

`2-headless/entaxis-ui-screen-headless.spec`, over a `Playback {code, screen, first, frames}` (`0-spec/entaxis-ui-compose/playback.spec:5-24`).

| Function | Output | Lines |
|---|---|---|
| `headless_visits` | `Visit {accepted, state, values}` per gesture. A missing transition keeps the state. | `25-44`, struct `12-16` |
| `headless_screen` | per site `{path, control, definition, values, actions}`, values and actions per frame | `47-65` |
| `headless_paths` | a shortest prefix to each state, then each enabled move there | `69-107` |
| `keyboard_move`, `keyboard_possible` | reselecting the current option has no native event | `110-122`, examples `124-136` |
| `keyboard_paths` | `KeyboardPath {index, events [{id, value}]}` | `139-155`, struct `19-22` |
| `keyboard_walks` | walks drawn with `uniform(seed, i * depth + j)`, seed at least 0, count 1–16, depth 1–12 | `159-188` |
| `control_positions` | key to `{at, kind}` | `191-194` |
| `walk_plan` | `{seed, depth, paths, keyboard, trace}` | `197-211` |
| `refusal_witnesses` | sorted `do/reason` of refused last steps | `214-222` |
| `replay_witnesses` | Core's witnesses replay with the same acceptance | `226-244` |
| `playback_plan` | `{first, observed, paths, keyboard, trace {index, state, controls}, refused}` | `248-275` |

Held by `task books`: `build/books/coverage.json` is `books_review` (`fixtures/books-targets.spec:177-195`), whose members `observed`, `first`, `paths`, `keyboard` and `steps` come from this package, `steps` through `books_visits` (`:29-45`) (`Taskfile.yml:131`). The browser replays it (`runner/review.mjs:1021-1110`, `Taskfile.yml:132`). `ui-screen/Screen` asserts it (`ui-screen.spec:100-228`, `Taskfile.yml:133`). `playback_plan` and `walk_plan` also feed Studio's planner (`runner/plan.mjs:230-241`). No reviewed record exists. `coverage.json` is regenerated on each run and the expected values are in `ui-screen.spec`.

### 1.5 Page check

`2-headless/entaxis-ui-page-check.spec` takes `PageEdition {schema, layouts, pages}` (`:19-23`) from the tutorial's `pages.json` and `ObservedPage {width, path, nodes}` with `ObservedItem {id, kind, role, layout, href, x, y, width, height}` (`:27-44`) from the Qt reader. `exposed_children` (`:53-63`), `expected_nodes` (`:66-77`, example `:79-103`), `same_page` (`:106-122`) and `verified_pages` (`:125-138`, example `:140-142`) answer a Boolean. Held by `task pages:check` (`Pages.yml:60-62,68-69`), part of `check:studio`, not of the four tasks of §5.

## 2. The writer contract

### 2.1 Declaration and run

The writer is a `Plugin` instance of `std::plugin` in the project manifest `.spec`: name `headless`, `contributes = [Writer]`, `program` the path of the built program relative to the manifest or a command on `PATH`, no required options (`docs/plugins.md:208-247`). `spec build --target headless` runs it for each `Build` of that manifest (`:329-334`). A build of writers alone checks the unit and runs the writer, with no lowering or linking (`:335-337`). Files go to `<out>/headless/`, made anew. An error diagnostic fails the writer with `plugin-error` and nothing of it is written (`:338-341`), as 0.6.x checks the model before writing any artifact (`delivery.spec:183-194`, `Taskfile.yml:227`).

`spec build` activates the phase `build` only. Instances inside `test { }` are not in the model (`docs/plugins.md:165-171`). Fixture instances therefore stay outside blocks or in a profile block. Proposal: profile `fixtures`, activated with `--profile fixtures`, so no fixture reaches an application's model.

### 2.2 Request

`WriterRequest` (`docs/plugins.md:267-268`, `writer-request.schema.json`):

| Part | Read | Use |
|---|---|---|
| `protocol`, `contribution` | yes | Refuse any other value (`Request::from_json`). |
| `plugin`, `options` | yes | No option is required. An unknown option is refused (`invalid`). |
| `model.types` | yes | Find the IR types by qualified name. A missing type or field is refused (IR version guard). |
| `model.instances` | yes | The IR: module, components, nodes, profile, fixture snapshots and sequences (§3). |
| `model.spans` | yes | Spans of diagnostics (`instance:<n>`, `instance:<n>/value:<f>`). |
| `model.obligations` | yes | Proposal: refuse when an IR type the writer reads has an open obligation. |
| `model.phases`, `model.profiles` | yes | Fixture output requires the profile `fixtures`. |
| `digest` | yes | Recompute with `spec_model`'s `Model::digest` and refuse a mismatch, the analog of the mutated program in `fixture_recheck` (`portable.spec:298`). |
| `model.sources`, `settings`, `traits`, `impls`, `schemas` | no | |

Values have seven kinds. A `Map` is a list of `[key, value]` lists and a `Decimal` a member named by its numeral (`docs/contracts.md:46-70`). No compared file contains sources, spans, the digest, timestamps or machine paths.

### 2.3 Answer

| File under `<out>/headless/` | Content | Encoding | Compared with |
|---|---|---|---|
| `chapter/observation.json` | §1.1 for the fixture chapter | E1 | `records/chapter/observation.json`, whole file |
| `chapter/chapter.json` | the ChapterLink definition read from the model, in the 0.6.x `UiDefinition` shape | E1 | `records/chapter/chapter.json`, whole file |
| `chapter/headless.json` | `{profile, definitions, assets, origin}`: profile `headless/1`, digests of ChapterLink and BorrowControl, digests of `observation.json` and `chapter.json`, the origin of `observation.json` | E2 | the same members of `records/chapter/manifest.json` |
| `offer.json` | §1.2 for each offer of the `eui_borrow` examples | E1 | new record (§6.5) |
| `fixtures.json` | `[{fixture, case, result}]` for the `headless/1` rows of §5.1 | E1 | new record (§6.5) |
| `books.json` | `observed`, `first`, `paths`, `keyboard`, `steps`, `playback_plan`, `walk_plan` with seed 104729, 16 walks, depth 12 | E2 | new record (§6.5), blocked (§3.3) |
| `coverage.json` | each IR declaration read: mapped, or refused with its class (§2.5) | E1 | not compared |

- **E1** is `to_json`: keys in ascending order, no whitespace, one final newline. The record digests equal the manifest assets (`observation.json` 0305c29e…, `chapter.json` e6fd2521…).
- **E2** is a value printed by `entaxis-systems query --lines`: keys in the order of the literal that built the value, no whitespace, one final newline. `manifest.json` follows the literal at `delivery.spec:109-133`, not the struct at `:14-24`.
- The records hold only ASCII, so they do not pin the escaping of other characters. Before code, fix it against entaxis-systems 0.7.3 on the Arabic text of `fixture_translation` (`portable.spec:51-69`).
- A definition digest is `sha256` over E1 of the definition with nodes sorted by `id` and `children []`, `layout {}`, `role` = `lower(kind)` and `decorative false` filled in (`entaxis-ui-engine.spec:309-334`).

### 2.4 Comparison

- Whole files: `diff -u <record> <out>/headless/<file>`, as `task reviewed` diffs `build/first` (`Taskfile.yml:259-261`).
- Manifest members: extract them from the record with `entaxis-systems query` as `read_record` does (`Taskfile.yml:262-264`), in E2, and `cmp`.
- Determinism: two builds into separate directories, then `diff -r`, as `task build` does (`Taskfile.yml:249-252`).
- The 0.6.x render keeps writing `build/first`. Both lines are held to the same record until the cut-over.

### 2.5 Refusal

`WriterAnswer` holds `protocol`, `files` and `diagnostics` only, and its schema allows no other property (`docs/plugins.md:269`, `writer-answer.schema.json`). `Coverage`, `Location` and `Provenance` belong to `ReaderAnswer` (`docs/plugins.md:272-281,301-315`). A writer cannot answer coverage in spec-plugin/1. Until §6.4 is decided:

- A refusal is an error diagnostic: code `ui-<class>`, message `<UI code>: <reason>`, span from `model.spans` of the refused instance. spec fails the build and writes nothing. 0.6.x fails closed the same way (`entaxis-ui.md` §9: an unsupported feature cannot disappear silently).
- An out-of-scope declaration is a note. It appears in `coverage.json`.
- On success `coverage.json` uses the fields of `CoverageEntry`: `source` as `{file, start, end}` from the span, `status`, `class`, `reason`.

| Class | When | 0.6.x code |
|---|---|---|
| `unsupported` | a kind outside the `headless/1` kinds, an action outside borrow and refresh, a writing mode other than horizontal, a profile other than `headless/1` | UI401 (`entaxis-ui-engine.spec:249-250`), UI301 (`:272-276`) |
| `invalid` | IR that breaks a rule spec 0.1 cannot state (§3.2): duplicate or unresolved ID, cycle, unreachable node, property at the wrong kind, bad slot, missing name, binding that is no field path, Repeat without key | UI001–UI005, UI012, UI201, UI202 (`:158-281`) |
| `inexpressible` | an observation needs a value the model cannot hold: computed page frames (§4), the Books state graph (§3.3) | none |
| `out-of-scope` | a UI declaration with no headless meaning: theme, tokens | none, 0.6.x ignores them |

Projection outcomes are observations, not refusals. A fixture that expects a finding (UI202 unmapped route, UI012 duplicate key, UI004 missing field, UI501 stale snapshot) writes the codes into `fixtures.json`, as the examples return them. A malformed chapter gives `available: false` (`delivery.spec:27-43`). A unit with one invalid definition (`fixture_bad`, `portable.spec:333-419`) refuses the whole build, so each negative case needs a unit of its own (§6.8).

## 3. IR the writer needs from phase 1

Names from `entaxis-ui.md` §5, fields as 0.6.x encodes them. Status: **ok** spec 0.1 holds it; **union** needs a sum of record types, refused as `unsupported-union` (`docs/contracts.md:108`); **quant** needs the quantifiers, projections or index of `docs/queries.md` §3 (designed, not built, `queries.md:3`); **none** spec has no design for it.

### 3.1 Types and fields

| IR type | Fields the writer reads | 0.6.x | Status |
|---|---|---|---|
| Module | `schema` (`entaxis:ui/1`), components, registered routes (a Link takes only `chapter`, `entaxis-ui-engine.spec:270-271`), profile | `UiDefinition.schema` (`entaxis-ui.spec:27`), `eui_profile` | ok |
| Component | `symbol`, root, ordered node table, parameters (binding scopes `c`, `book`, `offer`, `messages`), slots header, body, actions | `UiDefinition` (`entaxis-ui.spec:26-31`) | ok, lists of references |
| Body | one of Element, Call, TextRuns, Choose, Repeat, SlotRef | `UiNode.kind` (`entaxis-ui.spec:8`) | union; one Node type with a `kind` closed set and optional fields, as `UiNode` does, avoids it |
| Element | node ID, kind, label, text, route, argument, decorative, role, layout request `Map<Text, Text>` (§4), ordered children | `UiNode` (`entaxis-ui.spec:6-23`) | ok |
| EventBinding | action, argument binding, enabled binding | `UiNode.action`, `argument`, `enabled` | ok |
| Call | call site, component, argument aliases, slots | `eui_call` (`0-spec/entaxis-ui-engine/composition.spec:19-63`), IDs `site.local` | ok |
| TextRuns | literal run (CR LF normalized), binding run, message: phrases `{literal}` or `{name, kind text or integer}`, words, counts | Run nodes; `UiPhrase`, `eui_message` (`composition.spec:4-14,66-96`) | union |
| Choose | flag name, then, optional else | `Choose` `test`, one or two children | ok |
| Repeat | collection name, key field, body | `Repeat` `source`, `key`, one child; typed keys `s:` and `i:` (`projection.spec:76-85`) | ok |
| SlotRef | slot name, children | `Slot` under `Group` | ok |
| Binding | field path, dependencies | `eui_field` (`entaxis-ui-engine.spec:121-126`), `eui_dependencies` (`:129-142`) | path syntax: none (no pattern built-in) |
| Profile | `target`, `kinds`, `actions`, `observations` | `UiProfile` (`entaxis-ui-engine.spec:27-32`) | ok |
| Snapshot | `revision`, `text`, `flags`, collections of rows `{text, numbers, flags}`, `routes`, `assets`, `fallback` | `UiSnapshot`, `UiRow` (`projection.spec:4-19`) | ok, a Map of Lists of references |
| Sequence (fixture) | ordered snapshots and the view edits (focus, draft) between them | `fixture_reorder` (`portable.spec:185-215`), `fixture_rebind` (`:309-326`) | ok as data |
| Chapter (fixture) | collection name `chapters`, id, number, title, lead, minutes, href | `eui_chapter`, `fixture_card` | ok; `chapters` comes from the model, never from the writer |
| Offer (fixture) | book, availability, message, revision | `eui_borrow` | ok |
| Screen, Playback (Books) | sites `{key, parent, path, control, definition, intent, display}`, tree, frames `{values, moves {id, value, to}}`, first, witnesses | `compose/screen.spec:24-44`, `playback.spec:5-24` | `json` fields: none; graph: none (§3.3) |
| Page types | `PageNode`, `PageVariant`, `PageLayout`, `PageEdition` | `0-spec/entaxis-ui/page.spec:5-38`, `page-check.spec:19-23` | recursive tree ok; frames: §4 |

### 3.2 Rules spec 0.1 cannot state

From `eui_check` (`entaxis-ui-engine.spec:158-306`) and `eui_valid_chapter` (`entaxis-ui.spec:151-161`):

- unique node IDs, each reference resolved once, every property allowed at its kind, one slot name per parent, Choose with one or two branches, Repeat with a key, the chapter's roles and IDs in order, every run at most 16,384 characters: quant;
- a reachable root, no cycle, no control inside a control: none, since `eui_below` iterates 32 levels (`:145-155`) and `docs/queries.md` designs no closure;
- a binding is a field path of at most 128 characters, an href matches `^[a-zA-Z0-9_-]+[.]html$`: none.

Until these are `require` clauses the writer checks them and refuses with class `invalid`. Every 0.6.x target already checks its input at its boundary (`entaxis-ui.spec:149-150`).

### 3.3 Books inputs

Books needs `ui-books/Library` as a spec type with a machine, the reachable state graph (`check-model --graph`, `Taskfile.yml:127`), the derived witnesses with refusals (`derive-suite --depth 12`, `:128`), the seeded exploration (`explore --random 16 --depth 12`, `:129`), the page tree that `jsx_project` builds (`examples/books/books-app.spec:32`, the phase 4 reader) and `uniform(seed, n)` of entaxis-systems 0.7.3 reproduced exactly for `keyboard_walks` (`screen-headless.spec:181`). spec at 1a9594c simulates scenarios but exports no state graph, derives no witnesses and explores nothing. Books is blocked in phase 2 (§6.7).

## 4. Layout

Org decision adr-0040 of 2026-12-17 (replacing adr-0017): layout (`entaxis-ui-layout`, `entaxis-ui-placement`, `entaxis-ui-fitting`, `entaxis-ui-graph`) is the Rust library `ui-layout` in writers/layout, read into cir/1 and called from spec units as built-ins. The headless writer reads layout results that those built-ins compute and computes none itself.

### 4.1 What 0.6.x headless takes from layout

- **Requests, copied.** A node's `layout` map passes unchanged to `UiInstance.layout` (`projection.spec:222`). `headless/1` observes it as `layout-request` (`entaxis-ui-engine.spec:64`) and accepts any request (`eui_target_layout`, `:236-245`). It neither validates nor resolves tokens; placement does (`eui_known_style`, `eui_units`, `0-spec/entaxis-ui-placement.spec:37-84`). The chapter's `body` request `{width: fill, gap: space.sm, padding: space.lg}` (`entaxis-ui.spec:86`) appears in `chapter.json`.
- **Page frames.** `same_page` selects per named layout and viewport width the first variant whose `max` is 0 or at least the width (`page_frame`, `page.spec:53-55`). `exposed_children` withholds children whose track is -1, repeats the tracks by position modulo their count and hides a region whose tracks are `[-1]` (`page-check.spec:53-63`).
- **No geometry.** `headless/1` has no geometry observation (`entaxis-ui.md` §9: layout "Requests only", geometry evidence "Unavailable"; the manifest's `headless/1` observations lack `geometry`). The checks `width > 0` and `height > 0` (`page-check.spec:119-120`) read the Qt reader's widgets. Placement consumes headless projections (`placement_list_case`, `fixtures/layout/entaxis-placement-cases.spec:55-87`), not the reverse. Fitting and graph results feed web pages only.

### 4.2 Results the writer reads from the model

| Result | Used by | In spec 0.1 |
|---|---|---|
| L1. The layout request of each element, `Map<Text, Text>` | `UiInstance.layout`, `chapter.json`, observation `layout-request` | yes, an authored value |
| L2. The selected page variant (`max`, `tracks`, `gap`, `limit`, `inset`, `leading`) per named layout and viewport width | `same_page` (`page-check.spec:106-110`) | no, needs §4.3 rows 1, 4 and 8 |
| L3. The exposed children per region and width | `exposed_children`, `expected_nodes` (`page-check.spec:53-77`) | no, needs rows 1, 7 and 8 |

The writer reads no placement frame, finding or selected variant (`Frame`, `Finding`, `Choice`; `0-spec/entaxis-ui-layout.spec:21-90`). Phase 2 has L1. The writer may not compute L2 and L3, so the page check stays on 0.6.x (`task pages:check`) until spec computes them. The chapter, the offer, the engine fixtures and Books need no layout result.

### 4.3 Spec features layout needs before it can move

The built-ins of spec 1a9594c are `length`, `count`, `empty`, `nonempty`, `unique`, `trim`, `first`, `contains`, `under`, `within`, `append`, `put`, `remove`, `split`, `startsWith`, `endsWith`, `present` and `absent`; the arithmetic operators are `add`, `sub` and `mul` (`docs/contracts.md:248-280,52`). Numbers are `Natural` and a nonnegative `Decimal` of 10^-9 steps (`:63-67`). The language has no general loop (`docs/design.md:61`).

| # | Feature | Used by | At 1a9594c | Fixture that tests it |
|---|---|---|---|---|
| 1 | Signed numbers | withheld track -1 (`page.spec:25-31`); refused negative gap and padding (`entaxis-ui-layout/placement.spec:43-46`); unknown-token sentinel -1 (`entaxis-ui-placement.spec:38`); signed room (`entaxis-ui-graph.spec:284,292-296`) | none | `eui_layout_codes` case `{gap: -1}` gives UI100 (`entaxis-layout-cases.spec:240`); `expected_nodes` example with tracks `[-1, 0]` (`page-check.spec:79-103`); GraphSearch scenarios `resize`, `unsupported` (`entaxis-ui-graph.spec:319,414`) |
| 2 | Division and fractions | Fill shares (`entaxis-ui-layout/allocation.spec:67`); centering and space-between (`:75,82`); snapping (`entaxis-ui-layout/placement.spec:223-226`) | no division operator | L01 edges 473.3333333333 and 493.3333333333 (`eui_weighted`, `entaxis-layout-cases.spec:20-54`); `eui_sizes` fraction 0.25 (`:183-222`); `layout_single_offset("center")` is 90 (`entaxis-layout-edges.spec:42-55`) |
| 3 | `min`, `max`, `round`, `ceil`, `floor`, `sqrt`, `abs` | `eui_clamp` (`allocation.spec:30-33`); `eui_snap` (`entaxis-ui-layout/placement.spec:218-228`); `graph_limits` (`entaxis-ui-graph.spec:88-123`); measured height (`entaxis-ui-layout/placement.spec:87`); fitting (`entaxis-ui-fitting.spec:54,59`) | none | `layout_edges_at_scale(321.25, 2)` (`entaxis-layout-edges.spec:6-19`); `eui_sizes` case `wrap` (`entaxis-layout-cases.spec:203-213`); GraphSearch scenarios `geometry`, `measured-labels` (`entaxis-ui-graph.spec:352,391`) |
| 4 | Quantifiers `all`, `some` | variant validity (`entaxis-ui-layout.spec:95`); child validity (`entaxis-ui-layout/placement.spec:29`); unresolved axes (`allocation.spec:114`); `valid_layout` (`page.spec:58-71`); known styles (`entaxis-ui-placement.spec:79-80`) | designed, not built (`docs/queries.md` §3) | the UI100 cases of `eui_layout_codes` (`entaxis-layout-cases.spec:230-262`); `valid_layout` examples (`page.spec:74-95`); `eui_variant` examples (`entaxis-ui-layout.spec:104-143`) |
| 5 | Projection of item fields and map index `m[k]` | `pluck` (`entaxis-ui-layout.spec:94`); offers by ancestor (`:161`); tokens (`entaxis-ui-placement.spec:38`); measurements by path (`:90`) | designed, not built (`docs/queries.md` §3) | `layout_repeated_caps` (`entaxis-layout-edges.spec:22-39`); `placement_chapter_case` (`entaxis-placement-cases.spec:23-52`); `placement_bad_case` without tokens gives UI100 (`:96-114`) |
| 6 | `map`, `filter`, `sum` producing lists | reservations and Fill children (`allocation.spec:134-138`); frames (`entaxis-ui-layout/placement.spec:141-183`); missing measurements (`entaxis-ui-placement.spec:160`) | none; filters are an open question (`docs/queries.md` §6, item 6) | `eui_sizes` (`entaxis-layout-cases.spec:183-222`); `placement_list_case` (`entaxis-placement-cases.spec:84-87`); `placement_bad_case` UI105 four times |
| 7 | Bounded iteration with an accumulator | edge prefix sums (`allocation.spec:87`); Fill rounds that freeze capped children (`:139-143`); cross-axis maximum (`:168,174`); the climb (`entaxis-ui-fitting.spec:113`); tree levels (`page.spec:97-106`, `page-check.spec:66-77`) | excluded (`docs/design.md:61`) | `layout_repeated_caps` 100, 82 and 40 (`entaxis-layout-edges.spec:35-39`); L02 capped allocation; Fit scenario `climb` (`entaxis-ui-fitting.spec:169`); `expected_nodes` example |
| 8 | First match in source order, list index, modulo | `eui_variant` (`entaxis-ui-layout.spec:92-102`); `page_frame` (`page.spec:54`); `eui_choose_layout` (`entaxis-ui-placement.spec:104-114`); `tracks[mod(i, len(tracks))]` (`page-check.spec:59`) | `first(l)` takes no predicate; no list index, no modulo | `placement_chapter_case` at 479, 480 and 481 (`entaxis-placement-cases.spec:48-52`); `eui_variant` examples; `expected_nodes` example |
| 9 | Records built in expressions | every layout result (`Frame`, `Finding`, `Result`, `Choice`; `entaxis-ui-layout.spec:21-90`) | a `record` only inside a `put` into a collection (`docs/queries.md` §3.3) | `eui_layout_evidence`, including the UI101 path of L04 (`entaxis-layout-cases.spec:161-175`) |
| 10 | Numbers parsed from text, text patterns | `eui_units` (`entaxis-ui-placement.spec:37-53`); layout names (`page.spec:60`) | none | `placement_list_case` with `{gap: "10"}` and `{width: "20"}` (`entaxis-placement-cases.spec:62-66`); `valid_layout` examples; `placement_bad_case` `unknown_scale` gives UI401 |
| 11 | Ordering by a key | `eui_fit_winner` (`entaxis-ui-fitting.spec:97-100`) | none | Fit scenarios `trial`, `tutorial`, `wider` (`entaxis-ui-fitting.spec:163-196`) |
| 12 | Parameter search with an objective; model checking of a small system | GraphSearch `objective readable`, `property safe`, `explore` (`entaxis-ui-graph.spec:427-445`); Fit `objective compact` (`entaxis-ui-fitting.spec:215`) | none; spec simulates scenarios only | `optimize entaxis-ui-graph/GraphSearch readable` at widths 278, 333, 348, 428 and 496 with 348 candidates and a feasible best (`Taskfile.yml:89-92`); `check-model entaxis-ui-graph/GraphSearch` (`:88`); Fit through `task commands` (`ui-results.spec:39-41`) |

The layout fixtures run in `task layout:check` (`Layout.yml:17`), the graph in `task portable` (`Taskfile.yml:86-92`), `valid_layout` in `task portable` (`:96`) and the page check in `task pages:check` (`Pages.yml:68-72`). These gaps go to the owner. Per AGENTS.md they are not forwarded to Core without the owner.

## 5. Parity list

Every headless check of the 0.6.x gate. Status: **phase 2** the writer reproduces it; **blocked** with the reason; **other** belongs to another target or to Studio.

### 5.1 `task portable`

| ID | Check | Where | Status |
|---|---|---|---|
| P1 | world check including the headless types | `{{.UI}} check`, `Taskfile.yml:94` | phase 2, as `spec check` of the IR and fixture units |
| P2 | `fixture_read`, C01 | `portable.spec:72-91` | phase 2, `chapter/observation.json` |
| P3 | `fixture_calls("second")`, `fixture_calls("first")` (UI002) | `portable.spec:19-49` | phase 2 |
| P4 | `fixture_translation` (integer, text gives UI004) | `portable.spec:51-69` | phase 2, message runs |
| P5 | `fixture_projection` C03: `{}` and `//elsewhere` give UI202, `state.html` resolves | `portable.spec:118-145` | phase 2 |
| P6 | `fixture_reorder` C04, C05: focus, draft, generation, UI012, fallback, `eui_accepts` | `portable.spec:148-220` | phase 2, sequence fixture |
| P7 | `fixture_keys`: `s:1`, `i:1`, `s:a/b`, ambiguous empty | `portable.spec:223-237` | phase 2 |
| P8 | `fixture_target("headless/1")` gives no finding (T01) | `portable.spec:240-250` | phase 2; the other rows: other |
| P9 | `fixture_slot`: runs in caller order, UI001 twice, UI001 | `portable.spec:253-283` | phase 2 |
| P10 | `fixture_recheck`: mutated digest UI401, empty text key UI004 | `portable.spec:286-306` | phase 2 (rows 2 and 4); rows 1 and 3: other |
| P11 | `fixture_rebind`: a changed argument drops the draft and the old generation | `portable.spec:309-330` | phase 2 |
| P12 | `fixture_bad`: 17 negative definitions for `headless/1` (examples of `fixture_bad`, parity P-portable-23) | `portable.spec:333-419` | phase 2, one unit per case (§6.8) |
| P13 | `fixture_asset`: empty asset key gives UI202 | `portable.spec:422-439` | phase 2 |
| P14 | `fixture_malformed`, headless row | `delivery.spec:27-43` | phase 2; web and Swift rows: other |
| P15 | `fixture_shared("headless/1")` | `delivery.spec:155-181` | phase 2 |
| P16 | `fixture_ready`, `headless/1` rows | `delivery.spec:184-198` | phase 2; `eui_inspect` count: other |
| P17 | `eui_borrow` examples, the input of §1.2 | `entaxis-ui.spec:211` | phase 2, `offer.json` |
| P18 | `ui-proof/Boundary`: the headless layer uses portable only | `Taskfile.yml:97`, `ui-proof.spec:28,325` | phase 2, the writer depends on spec-model, spec-protocol and its IR crate only |
| P19 | `fmt --check 2-headless` | `Taskfile.yml:116` | phase 2, as the formatter of the writer's language |

P2–P17 run in `{{.UI}} test --full` (`Taskfile.yml:96`).

### 5.2 `task build`

| ID | Check | Where | Status |
|---|---|---|---|
| B1 | no `headless/1` finding before any artifact | `Taskfile.yml:227` | phase 2, spec writes nothing on error |
| B2 | `observation.json` and `chapter.json` | `Taskfile.yml:232,234` | phase 2 |
| B3 | manifest: profile `headless/1`, both definition digests, the digests and origin of `observation.json` and `chapter.json` | `Taskfile.yml:229`, `delivery.spec:75-135` | phase 2, `chapter/headless.json` |
| B4 | the manifest's asset digests match the files | `Taskfile.yml:237-240` | phase 2 |
| B5 | two builds, byte-equal | `Taskfile.yml:249-252` | phase 2 |

### 5.3 `task reviewed`

| ID | Check | Where | Status |
|---|---|---|---|
| R1 | diff of `observation.json` | `Taskfile.yml:259-261` | phase 2 |
| R2 | diff of `chapter.json` | same | phase 2 |
| R3 | diff of `manifest.json` | same | phase 2 for the members of B3; the rest: other |
| R4 | BorrowControl digest equals `records/library.json` `definition` | `Taskfile.yml:265-268` | phase 2 |
| R5 | diff of `source-map.json` | same | other: spans point into `0-spec/entaxis-ui.spec` (`eui_inspect`, `studio/analysis/entaxis-ui-tools.spec:219-222`) and cannot equal a spec model's spans (§6.9) |

The library site, the tutorial matrix and `layout.jsonl` are web evidence: other.

### 5.4 `task books`

| ID | Check | Where | Status |
|---|---|---|---|
| K1 | `coverage.json`: `observed`, `first`, `paths`, `keyboard`, `steps` | `Taskfile.yml:131`, `books-targets.spec:177-195` | blocked (§3.3) |
| K2 | the browser replays K1 at 320, 375, 768 and 1280 | `Taskfile.yml:132` | blocked; replays the writer's plan once K1 exists |
| K3 | `same-outcomes`: 20 components, 20 states, 88 transitions, visits accepted except the second, north and south values | `ui-screen.spec:100-140` | blocked |
| K4 | `keyboard`: 72 keyboard paths, 16 DOM-only, all states reached, `playback_plan` trace equals the keyboard indices | `ui-screen.spec:154-163` | blocked |
| K5 | `exploration`: 14 witnesses, refusals `cancel/closed`, `choose/closed`, `edit/busy`, `save/closed`, `replay_witnesses`, 16 walks of 12 accepted steps, prefix and seed properties, bounds 17, 13 and -1 | `ui-screen.spec:165-197` | blocked |
| K6 | `reject-incomplete`: `replay_witnesses` false for three suites | `ui-screen.spec:214-216` | blocked |

`browser-evidence` (`ui-screen.spec:142-152`) compares the browser with the frames; `component-search` (`:199-206`) is Studio: other.

### 5.5 Outside the four tasks

| Check | Where | Status |
|---|---|---|
| page check examples and `verified_pages` on the book and probe samples | `Pages.yml:60-62,68-72` | blocked: L2 and L3 (§4.2) and the Qt observation as an input outside the request |
| `playback_plan`, `walk_plan` for Studio's planner | `runner/plan.mjs:230-241`, `task studio` | blocked with Books |
| `author_chapter_parity`, `author_chapter_changed` with `headless/1` | `fixtures/author-chapter.spec:43-90` | phase 4, JSX reader |
| `eui_observe_offer` | §1.2 | phase 2, needs a record (§6.5) |

## 6. Decisions needed before code

### 6.1 Language and location

| Option | For | Against |
|---|---|---|
| A. Rust, a Cargo workspace `writers/` in this repository: a crate that reads the IR from `spec_model::Model`, shared by the later writers, and one program `spec-ui` that serves each plugin by name, as the example in `docs/plugins.md:238-244`. spec-model and spec-protocol as git dependencies pinned to a spec commit, with `Cargo.lock` tracked. | typed request, answer and `Model::digest`; the route the spec documents (`docs/plugins.md:322-325`) | a Rust toolchain in this repository; the spec repository is private (`publish = false`), so the workflow needs read access; new files need owners (§6.6) |
| B. Go in this repository, types from the committed JSON Schemas | existing toolchain | `ui-proof/Boundary` caps Go at 6 files and 35,032 bytes, all lower-is-better (`ui-proof.spec:231-266`); hand-kept types drift from spec-protocol |
| C. Another repository | none here | `docs/plugins.md` §6.6 and the inventory have entaxis-ui ship its writers; the comparison would span two repositories |

Recommendation: A.

### 6.2 Build through `slot`

| Option | Notes |
|---|---|
| A. A Taskfile task `writers`: `cargo build --locked --release --manifest-path writers/Cargo.toml --target-dir build/writers`, a dependency of the comparison task. On this workstation it runs inside the existing `slot --here --timeout 30m task check:build` job; a narrow run is `slot --here --timeout 30m task writers`. | one job per tree; output in `build/` |
| B. `slot --here --timeout 30m cargo build …` as its own job before the gate | two jobs per tree |
| C. A prebuilt program from a release | no release exists; the gate would not test the commit's own writer |

The spec repository has no release workflow at 1a9594c. The gate needs `spec` built from a pinned commit in the same task, pinned like `RELEASE_TAG` (`Taskfile.yml:11-12`), or a spec release. Whether the cargo shim inside a `slot --here` job takes a second queue entry is not verified; check `slot status` on the first build. Recommendation: A, with `spec` built from a pinned commit.

### 6.3 Comparison in the gate

| Option | Notes |
|---|---|
| A. A task `headless` in its own include file, as `Layout.yml` and `Pages.yml`, inside `check:build`: build the writer and `spec`, run `spec build --target headless --profile fixtures` twice, `diff -r` both outputs. `task reviewed` adds the diffs of §2.4. | Rollback: remove the task from `check:build` and the diffs from `reviewed`; the 0.6.x render is unchanged. |
| B. All of it in `reviewed` | `reviewed` runs last in `check:studio`, so a writer failure surfaces late |
| C. A spec Check plugin compares | a check receives the model only (`docs/plugins.md:270-271`), no files or records |

Recommendation: A.

### 6.4 Refusal channel

`WriterAnswer` has no coverage (§2.5). Options: error diagnostics with the class in the code plus `coverage.json` (recommended now); or ask for `coverage` in `WriterAnswer`, a protocol change, since its schema admits no other property. The second is a gap for the owner, not forwarded.

### 6.5 Missing records

The offer observation, the `headless/1` fixture results and the Books plan have no reviewed record. Options: capture each once with entaxis-systems 0.7.3 on a clean commit into `records/headless/` and review it (recommended); or keep 0.6.x as the oracle through its examples and `ui-screen`, with no byte record.

### 6.6 Owners of new files

`ui-proof/Boundary` requires one owner per tracked file, counts every tracked `.spec` file against 135 and reports a `.spec` file outside a package as unplaced (`ui-proof.spec:112-119,204-207,253,271`). `writers/**`, the manifest `.spec`, `.model/**` and the fixture units need owners. Options: extend an existing file set, a change to an existing declaration; or add a file set, a new declaration that the freeze's list (package, part, system, function, query, scenario) does not name. Phase 1 meets this first.

### 6.7 Books

Options: keep Books on 0.6.x through phase 2 until spec exports a state graph, derives witnesses, explores, and the page tree exists as IR (recommended); or give the writer the 0.6.x `graph.json`, `derived.yaml` and `walks.json` through an option path, an input outside the request that leaves the comparison dependent on 0.6.x. Either way the walks need `uniform` of entaxis-systems 0.7.3, read from the pinned release before code.

### 6.8 Negative fixtures

Options: one unit per `fixture_bad` case with its expected diagnostic code (recommended); or keep them on 0.6.x until the IR rules exist as `require` clauses.

### 6.9 Source map

`source-map.json` stays with 0.6.x and Studio (phase 6). Confirm that phase 2 excludes it.

## 7. Decisions taken

Taken by this repository's session on 2026-12-17, except 6.1. The access to the spec repository is with the owner, together with remotes for the spec, cir and host repositories; vendoring the spec crates is ruled out as a workaround.

- **6.1 Language and location:** A, by org decision `adr-0015`. A Rust Cargo workspace `writers/` in this repository, one shared crate over `spec_model::Model`, one program `spec-ui` that serves each writer by name, spec-model and spec-protocol pinned to a spec commit, `Cargo.lock` tracked.

- **6.2 Build:** A. A `writers` task inside the existing `check:build` job, with `spec` built from a pinned commit in the same task. It waits on 6.1 and on the spec repository being reachable from the gate.
- **6.3 Comparison:** A. A `headless` task in its own include file inside `check:build`; `task reviewed` adds the diffs of §2.4.
- **6.4 Refusals:** the writer refuses with error diagnostics whose code names the class. It writes no `coverage.json`: a side file outside `WriterAnswer` is a workaround (org decision `adr-0010`). `coverage` in `WriterAnswer` goes to the spec session as a protocol request.
- **6.5 Records:** A. Capture the offer observation, the `headless/1` fixture results and the Books plan once with entaxis-systems 0.7.3 on a clean commit into `records/headless/`, and review them.
- **6.6 Owners:** a file set for the new line's files is boundary data, not growth of the old format. Phase 1 adds `file-set spec_model` for `.model/**` and keeps those files out of the `.spec` count.
- **6.7 Books:** A. Books stays on 0.6.x through phase 2. State graph, derived witnesses, exploration and `uniform` of 0.7.3 go to the spec session with the layout requests of §4.3.
- **6.8 Negative fixtures:** A. One unit per `fixture_bad` case with its expected diagnostic code.
- **6.9 Source map:** confirmed. `source-map.json` stays with 0.6.x and Studio until phase 6.
