# spec 0.3 and spec-model/2: what entaxis-ui reads of spec

## The packages in Spec 0.3, 22 December 2026

The active declarations are `spec 0.3`: the package `ui` in [.model](../.model/), the kit and
the console package `ui::console` in [console](../console/). The JSX reader writes `spec 0.3`
over the draft `spec-plugin/4` and `spec 0.1` over the published versions. The writer takes a
`spec 0.3` unit over both.

### How the move is proved

The files in Spec 0.3 are the source. The Spec 0.1 declarations they come from are frozen beside the
fixtures (adr-0194) and do not follow a change of the active ones:

| Frozen in Spec 0.1 | Active in Spec 0.3 |
|---|---|
| `writers/fixtures/model-01` | `.model` |
| `writers/fixtures/console-01` | `console/console.spec`, `console/page.spec` |
| `writers/fixtures/kit`, read from `writers/fixtures/jsx/kit` | `writers/fixtures/kit-03`, read from `kit` |
| `writers/fixtures/console`, read from `writers/fixtures/jsx/console` | `writers/fixtures/console-03`, read from `console/screens` |

The move itself was proved once, at revision `6948357` with Spec `81573681`, by `task writers:pages`
within `task check`: each unit that `spec upgrade` wrote for these four directories was the active file
byte for byte, manifests aside. `spec upgrade` compares the models as the crate map of Spec says
(`docs/systems-n-crates.md` §3.4): the embedded 0.1 model equals the 0.3 model, and the 0.3 model
projected equals the 0.1 model. That comparison left the task afterwards, so an active file may say
what Spec 0.1 cannot. The test `the_active_package_keeps_every_frozen_declaration` stays: the
active model may gain a declaration and may not lose or change one.

`task writers:pages SPEC=<path>` upgrades each fixture page, builds it on the active files over
protocol 3 and over the draft 4, and holds it to the page that the tests of the writer render from
the frozen model. The two service consoles are built the same way from the active files, as sources
of the project. The active kit and console are what the reader writes from their JSX over the draft
4, byte for byte. `UI_READER_BLESS=1` with the test
`the_console_package_holds_the_units_of_its_components` writes them again after a change of the JSX.

A page on the routes of a service and the unit of that service are one unit (Spec `docs/routes.md` §2,
a client build), so they are upgraded in one step. Two upgrades would number its declarations twice.
In Spec 0.1 an `Api` serves every type of its unit, records included. In Spec 0.3 it serves systems
alone, so the page is upgraded as the client of its service: `spec upgrade --build` takes the served
types from the build in `routesOf`, and the records of `ui` are none of them. The service of the
machine page is a file of its own, `writers/fixtures/jsx/machine/service.spec`, because the build of
the service takes it alone. The route table is upgraded as a project of its own, and the build of the
page stands in a file beside it: a manifest is read alone, so its `routesOf` can name no build of
another file.

An upgrade writes each `#[seq(n)]` as the place of the declaration in the whole unit it proves.
A package upgraded together with other declarations can hold other numbers than the same package
upgraded alone. The checker counts the places of each package on its own, so both read the same.

### What a consumer changes

- All files of a unit have one version, so a Spec 0.1 unit cannot use a Spec 0.3 package. A
  consumer moves its manifest and its sources in the same step as its dependency.
- `spec upgrade --project` needs the whole unit in 0.1. It refuses an instance that leaves out a
  field without a default (`missing-field`). `HttpUse.fields` has the empty list as its default since
  D198, so a transport on an older `ui` writes `fields = []` or takes this revision first.
- Declare each `ui::Page` in the files of the project. A unit is judged by what its own
  declarations reach (org adr-0099), and nothing reaches a page of an installed package that no
  declaration names. Without one the writer stops with `ui-web-invalid: the model holds no ui::Page`.

### Open: a component of an installed package

A Spec 0.3 project cannot yet build the service console from the installed package
`entaxis-ui-console`. A component names the type of a parameter as text (`valueType` in
`.model/ir.spec`, `answer` in `.model/http.spec`). Text reaches nothing, so the model the writer gets
lacks `ui::Service`, `ui::ServiceType` and every other type that only a component names, and it stops
at `console_n6_repeat` with `ui-web-invalid: … of no record type the model declares`. The same holds
for each component of an installed package with a record type in its parameters, and for a component of
the project that names a type of `ui` when `ui` is installed. Spec has no form for a field that
names a declaration. The owner decides that form (org gap `spec-field-cannot-name-a-type`).

Two types need no such form, because the writer names them itself: `ui::Loaded`, the scope of a Query, and
`ui::Point`, the points that `KpiLine` takes. The writer has their fields (`OWN` in
`writers/ui-web/src/model.rs`) and refuses a unit whose type of that name has others. `task writers:pages`
builds the page `past` once more on the installed package and compares it and its style sheet with their
goldens.

The same rule holds for an instance that no declaration of the project leads to. A lookup by a name or by a
type finds it in this repository and not over the installed package. `Theme.other` therefore names the
theme of the other mode ([D223](console-design.md)).

An argument of form `Instances` lists the records of a type. It is refused by name when one of them is a record of an
installed package, because others can be missing ([D224](console-design.md)). When the project leads to no record of the
package at all, the list holds only the records of the project, and nothing says that the package has others.

A document names nothing of `ui`. Once the documents of the catalog are in Spec 0.3, the writer refuses such a project on
the installed package with a text that says the IR is missing (`lower` in `writers/ui-web/src/lowering.rs`). The text has
to name this cause then.

Until then `task writers:console4` and `task writers:service` hold that refusal by its text: both
consoles and the three todo profiles of a Spec 0.3 project have to stop with it. A console that
builds turns both tasks red, and so does another refusal. The gap is closed when the five builds
equal their goldens (`todo-docker-v2`, `console-kinds-v2`, `todo-docker`) with the installed package.
Before that both tasks build the consoles of a Spec 0.1 project with the frozen package, and
`writers:service` builds the fixture pages and the consoles from the active files and runs the
browser tests.

The two tasks build the Go service of the todo project in Spec 0.3 too. The browser tests use the
service of the Spec 0.1 project, whose console is the one that builds.

### What stays in Spec 0.1

- Documents: `contracts::document` of the catalog is 0.1, so a document that uses the published
  catalog keeps the package `entaxis-ui` of revision `391c0d9`, the last one with the IR in Spec 0.1.
- The fixture `records`: its derived fields have no 0.3 form in the pinned Spec.
- The roadmap `.model/plan`, a project of its own that no page reads.
- The frozen declarations above, which nothing but the tests reads.

### The draft 4 carries what protocol 3 does

Since Spec `6df4da86` a request of the draft holds the resources and the route table, and an answer
binary files (Spec `docs/plugins.md` §6.7). `task writers:pages` builds every page of the fixtures over
both protocols and compares all files of the two builds, the pictures, the fonts and the wasm of
`livegraph` among them. It builds the two service consoles on their default routes and on the routes
of the profile `moved`, where the page calls the moved paths alone. A console differs between the two
protocols by the service protocol of its model: that of `spec-model/2` speaks `spec-service/4`.

The request of the draft also holds the values Spec evaluated for the systems of the unit
([D214](console-design.md)).

Since Spec `74d1c57e` a duration and a time of `spec-model/2` may lie below 0. The runtime shows them with the texts of
the trace, `-2.5s` and `-16000ms`. A page that shows such a value of the unit when it is built refuses it by its name, as
before: `spec-model/1` has none.

## Integration on 21 December 2026

The [writers](../writers/Cargo.toml) pinned Spec `c8f30e4f` on that day. The plugin
accepts the published writer request and the draft `spec-plugin/4`. Reader
requests keep their existing version. Model 2 values use Spec's canonical
byte text. The UI rejects supplied secret contents and masks secret markers
in a trace. A marker cannot be replayed as a credential.

`task writers:service` builds the compiler of that pin, or takes the one that
`SPEC=<path>` names (since [D199](console-design.md)).
The [build commands](../tools/ui-build/src/main.rs) check its commit and
clean status before building the two service versions. They exercise the
generated services with Chromium and compare the console pages with their
reviewed output. The live graph page uses the built layout module.

`task writers` embeds the UI source revision in the release writer.
`spec-ui --version --json` reports its package version, commit and dirty
state. A build without source metadata reports an unknown commit. This
lets Studio reject a stale binary even in a clean checkout.

The shared console retains stored-record arguments, query inputs, availability
without a note, and the empty-state case for a system with operations.
[D174 to D176](console-design.md) cover small screens, page language and the
optional transition identifier. The sections below record earlier work at
the revisions they name.

## Original inventory

Inventory for the move to entaxis:systems/2 (systems/N) and its spec profile `spec 0.3`. Every
item below reads or writes spec today, at the pin d0572a4 (spec main). This branch pins
`w16-sysn` bec9bb4, which holds the writers of `spec-plugin/4` (cbbfe66), the fixes of
`spec-service/4` (09fe8e8), B6's numbers and spec main 67f83c4 (§ Pinned branch build).
§ Status at a578054 lists what this branch codes on the deliveries and what still waits;
§ Delivery d at cbbfe66 the writer over `/4`; § spec-service/4 at 09fe8e8 the commands that
can move; § `embed` and the checks at bec9bb4 what embeds now; § On main b951db0 how the
branch was brought onto entaxis-ui main and what changed on the way; § The pin at d3624f3d
the move to w16-sysn d3624f3d. Each item says:

- **(a)** what changes with `spec-model/2` and with `spec 0.3`;
- **(b)** what is missing on spec's branches, with the reference: a gap;
- **(c)** what the branches do not say.

## Sources

| Cited as | Source |
|---|---|
| `def §x` | spec `w14-systems-n` 4c59249 `docs/systems-n.md` |
| `map §x` | spec `w14-systems-n` 4c59249 `docs/systems-n-crates.md` (gaps `G<n>`, slices `A<n>`, `B<n>`) |
| `profile §x` | spec `w14-systems-n` 4c59249 `docs/profile-spec.md` |
| `contracts v2` | spec `w14-model-embed` 3d87b31 `docs/contracts.md` § `spec-model/2`, § Embed and project |
| `grammar` | spec `w14-syntax-n` 9e35c79 `docs/grammar.md` § systems/N |
| `contracts` | spec `w16-embed` 6c0b98a `docs/contracts.md` (§1 `spec-model/2`: Values, Canonical text, Lifecycles; §4 the trace on `spec-model/2`) |
| `schemas/4` | spec `w16-embed` 6c0b98a `crates/protocol/schemas/4/` (`spec_protocol::v4::schemas`) |
| `sim-v2` | `spec sim --v2`: spec `w16-sim-v2` bd22aa9, then 52835e2 merged into `w16-embed` 6c0b98a |
| `build §x` | spec `w16-sysn` a578054 `docs/build.md` (§5.1 `spec-service/4`, §4.9 the lowering; first written on `w16-lower-v2` d233857); `build 09fe8e8 :<line>` the same file at 09fe8e8 |
| `plugins §x` | spec `w16-writers4` cbbfe66 `docs/plugins.md` (§6.7 the draft `spec-plugin/4`, **Writers (built)**) |

What the branches held when this inventory was written: `spec_model::v2` (types, JSON, canonical
text, digest, `embed` from `spec-model/1` and `project` back) on `w14-model-embed`; the
systems/N lexer, parser, formatter, highlighter and the language-line dispatch on
`w14-syntax-n`. There `spec check` refuses a `spec 0.3` or `systems 2` file with
`unsupported-construct` at its first item (`crates/check/src/unit.rs`, `systems_file`).

At `w16-plugin-4` 2346679 the branch also holds `schemas/4` and `spec_protocol::v4` (the draft
`spec-plugin/4`), `spec model --v2` and `--lifecycle`, and `v2::lifecycles`. `w16-embed` 6c0b98a
merges `w16-plugin-4` and `w16-sim-v2` and adds `Type.compat`: a served `spec 0.1` record embeds
as a struct that keeps its `collection`. With it `embed` covers every unit set of ours, the
console with a service included (§ `embed` over entaxis-ui's units). Its `schemas/4` adds
`sim-initial`, `sim-error`, the lifecycle's `inferred` (G11), and `Compat`, `Emit` and `Explore`
in the model. `spec build` still refuses a plugin that
declares protocol 4, a draft it speaks to no plugin before publication (`crates/build/src/plugin.rs`,
docs/plugins.md §6.7). Nothing produces `spec-model/2` from `spec 0.3` source yet, and no branch
has `spec upgrade`.

## Deliveries, in org's order

| Id | Delivery | Slice | Status (2026-12-18) |
|---|---|---|---|
| a | `spec-model/2` JSON Schema, `schemas/4`, protocol `spec-plugin/4` | A4 | delivered: `w16-plugin-4` 1eb126a, regenerated at 2346679 (a duration as its seconds, G9; a system's `type_params`, G7). 10 schemas. Still a draft |
| a′ | `spec model --v2` and `--lifecycle` of a 0.1 unit | A4 | delivered at 2346679. Every unit set of ours embeds since `w16-embed` 6c0b98a, the console with a service as one model included (§ `embed`) |
| b | `spec model` of a `spec 0.3` file as `spec-model/2` | B2 | not yet; the checker branch `w16-check-n` |
| c | `spec sim` on `spec-model/2` | A5 | `w16-sim-v2` 52835e2 (G2 `on_refuse`), merged into `w16-embed` 6c0b98a: `--v2`, `--v2 --step`, `--initial`, `--scenario`. `console-kinds` simulates there (decimals, durations). Not on spec main |
| d | writer and reader requests carrying `spec-model/2` | A4 + B2 | writers delivered at `w16-writers4` cbbfe66: `spec build --target <writer>` calls a writer of `protocol = 4` over `spec-plugin/4`, the model in `spec-model/2` (a 0.1 unit embedded, its spans under the node ids of `spec-model/2`), and holds its coverage to those spans. ui-web speaks it (§ Delivery d at cbbfe66). Checks and readers of `/4` are not built (plugins §6.7) |
| e | `spec upgrade` 0.1 to 0.3 | B11 | not yet: no branch has it (§ `spec upgrade`) |
| — | the Go service on `spec-model/2` | A6 | built on `w16-sysn` a578054: `spec build --v2 --model <model.json> --target go --entry service` writes `spec-service/4` (build §4.9, §5.1). `task writers:service` runs the console against it. At 09fe8e8 its `commands` list what can move (§ spec-service/4 at 09fe8e8) |

## Org's answers to this inventory (2026-12-18)

1. **Numbering.** The model/2 protocol is `spec-plugin/4`, with `schemas/4`. `spec-plugin/3`
   is a smaller revision (binary files, resources, routes). The crate map's `/3` is stale, and
   spec corrects it.
2. **Transition list, decided: spec computes it.** `spec model --lifecycle <unit>` prints
   `{"systems": [{"system", "field", "states", "initial", "transitions": [{"from", "to",
   "operation", "outcome"}]}]}`. The document stands outside the model and its digest, with the
   schema `schemas/4/lifecycle.schema.json`. A4 builds it for embedded 0.1 models, B2 for
   `systems 2` files. The console's states and transitions and the state graph read it, and
   nothing is rebuilt from `Require` or `Outcome`. The machine view (items 6, 7) is planned on
   it.
3. **Trace.** `schemas/4/sim-step.schema.json` and `schemas/4/trace-line.schema.json` come with
   A4, before A5's code. Spec settles G20 there and says which side changes.
4. **Records that hold instances** (`Page.entry : Component`). Spec extends `embed` within A4,
   so `spec model --v2` gives real `spec-model/2` data of these units before B4.
5. **IR records stay named instances** wherever `spec 0.3` keeps instances (agreed).
6. **Slice order after the checker:** B10 and B3 (then B4) first, B9 and B7 next.
7. **`spec-service/4`** (entaxis-spec through org, after this repository's review; build §5.1 at
   d233857):
   - `list` and `show` carry `commands` and `queries` per instance, each `{name}` or `{name,
     unknown: true}`, by the operation's requires at the instance's state.
   - Idempotency: `/4` ignores `Idempotency-Key`, as the Go service does today (e2e.md §4,
     adr-0022). Keyed answers and `key-expired` are the runner's only.
   - A let that a run error stops gives `null` and `runErrors: {<let>: {code, message, node}}`.
     The instance still lists, and `list` and `show` never answer 500.
   - The trace is `GET /api/_trace?limit&initial`, with tagged values: the service holds the
     paths below `/api/_`, and `/api/trace` would be the route of a collection `trace`.
   - `GET /api/_routes` answers the served build's `spec-routes/1` document plus `systems`
     (collection, commands, queries).
   - Fact keys `fact.<text>` are `spec-model/2` canonical texts, each kind's text documented.
   - Run errors are `{code, message, node}`, as `spec sim --v2 --step` will give them.

## Items

The refusals of `embed` under (b) are those of 3d87b31. At 2346679 `embed` takes them (§ `embed`
over entaxis-ui's units). The slices still hold for the `spec 0.3` surface that `spec upgrade`
writes.

### 1. `.model/`: the IR, package `ui`

13 units and the manifest `.model/.spec` (`Project entaxis-ui`, `version = 2`). Read by
`spec install .model` (README), by `console/.spec`, by every writer and reader test through
`spec_check::check_sources`, and by entaxis-studio, which copies it.

- **(a)** Moves by `spec upgrade` (e), not by hand (adr-0050). The rewrite of map §3.2: a record
  with `check`, `require` or a machine becomes a `system`, a plain record a `struct`, a closed
  set an `enum`; `implies` (140 lines) becomes `!a || b`; `all`/`some x in` (47) become
  `all(c, |x| p)`/`any(…)`; `Text` (220) becomes `String`, `Option<T>` (138) `T?`, `Natural` (34)
  the alias of `Int` marked `natural` (G17); `#` comments (829) become `//`. The machines of
  `interaction.spec` and `live.spec` (64 transition lines) become operations over a lifecycle
  field. Their refusal transitions are all self-loops, so G2 does not apply. The inline enums
  (5) are lifted to `<Type>.<field>` (G6, decided). Undeclared predicates, the open obligations
  of `.model/`, become body-less `fn` marked `undeclared` (G10, built in 3d87b31).
- **(b)**
  - G4: `check` clauses, 384 lines in 10 files. `spec-model/2` has no form for them (map §2.1
    "`TypeDecl.checks` | none (G4)"), and `embed` refuses them (contracts v2, refusal G4).
    Slice B10.
  - G7: generic types `Loaded<T>` (`live.spec:17`) and `FormScope<A>` (`live.spec:53`).
    Slice B10.
  - G9: duration literals `0ms` (`http.spec:106-107`, inside `check` clauses) and `120ms`
    (`theme.spec:738`, an instance value). `embed` does not refuse them: one stands in a clause
    G4 refuses, and instance values keep `spec-model/1`'s `Value`. The `spec 0.3` surface still
    lacks the literal. Slice B7.
  - B4: a field that holds an instance of a declared record (`Page.entry : Component`, and most
    IR records, which refer to each other by instance name). `embed` refuses it with B4
    (contracts v2, refusals): 124 fields of 57 record types (probe, below). Org's answer 4: A4
    extends `embed` to cover it.
  - B6: the type `Decimal` (8 fields, such as `ui::Token.leading`) and decimal literals `0.0`
    and `1.0` as defaults (`ui::Size.units`, `ui::Size.weight`), 13 forms. Slice B6.
  - G8: the surface of instances (174 instance lines: themes, kit defaults). Slice B10.
  - B2: none. `embed` refuses no B2 form of `.model/` (probe, below).
- **(c)** Answered (org's answer 5): IR records stay named instances wherever `spec 0.3` keeps
  instances. `spec 0.3` has struct literals (def §4, §5.1), and instances keep `spec-model/1`'s
  `Instance` (contracts v2, choice 2).

### 2. `console/`: package `ui::console`

`console.spec` (route plans and uses), `page.spec`, and the manifest `console/.spec`
(`Project entaxis-ui-console`, sources `../.model`, `.`, `../writers/fixtures/kit`,
`../writers/fixtures/console`). Installed by `spec install console`.

- **(a)** Moves by `spec upgrade` (e).
- **(b)** G9: `refresh = 2s` (`console.spec:29`) and `timeout = 10s` (`:41`), slice B7. These
  are instance values, so they are surface only; `embed` takes them. G14:
  `use ui::{…}` in both units, since systems/1's `use` names packages (map §6.3), slice B2. G8:
  instance surface and the manifest as `spec 0.3`, slice B10.
- **(c)** The route plans `api/{collection}` and `api/{collection}/{id}/{event}` with body
  `facts`, `args`, `out` describe the Go service of `spec build --entry service`.
  `spec-go-service` changes its names per operation (map §1.9). The new routes and bodies are not
  written down.

### 3. Reader fixtures: `writers/fixtures/kit`, `writers/fixtures/console`

45 units (`ui::kit`) and 7 units (`ui::console`). They are the JSX reader's expected answers to
`kit/*.jsx` and `console/screens/*.jsx`. The reader tests compare them byte for byte, and
`spec install console` installs them.

- **(a)** They are reader output, so they move when the reader writes `spec 0.3` (item 5). The
  proof is that the new reader's answer equals `spec upgrade` of the 0.1 files, so no file is
  converted by hand.
- **(b)** G8: instance surface (765 and 679 instance lines), slice B10. G14: `use ui::{…}` in
  each of the 52 units, slice B2. No duration literal outside text.

### 4. Other fixtures under `writers/fixtures/`

Reader fixtures (`parameters`, `scope`, `labels`, `messages`, `report`, `studio`, `tones`,
`trace`, `figures`, `document`, `brand`, `jsx/*/transport.spec`). Service-view fixtures
(`todo-demo`, `todo-docker`, `console-kinds`). Document fixtures (`documents/*.spec` with
`impl Tabled for …`). 35 units.

- **(a)** Reader output moves as item 3; library sources and service fixtures move by
  `spec upgrade`. Machines (46 transition lines) become operations. Their refusal transitions are
  self-loops and read `<e>.in.<x>` (G3, decided: `read{input, op}`).
- **(b)** B6: `Decimal` fields of `console-kinds/kinds.spec`, 6 forms. G9: `effort : Duration = 0ms`
  (`console-kinds/kinds.spec:35`, the one duration literal `embed` refuses, as a field default),
  `shelfLife = 0s`/`336h`
  (`documents/catalog.spec:70`, `:81`), `refresh = 2s`/`timeout = 10s` (`jsx/{messages,tones,
  trace}/transport.spec`). G8: `impl` (6 lines in `documents/`) is kept as configuration (N11,
  profile §3), but its surface is B10. G14: `use` in 31 units.

### 5. The JSX reader's output: `writers/ui-reader`, `writers/jsx-syntax`

The reader writes the line `spec 0.1`, `package <p>`, `use ui::{…}`, `# <comment>` and instances
`name : Type {` / `    field = value` / `}` (`ui-reader/src/lib.rs:687-705`). It writes text
literals by `spec_model::Value::Text` canonical text (`:429`). It writes `Binding.expression` as
the `spec-model/1` canonical text of `Expr::Field`, `Expr::Member`, literals and `==`/`!=`
(`:449-480`), which `ui-web/src/expr.rs` parses back. Provenance is by node id
`instance:<name>`, coverage per construct. The resolver reads the request's model
(`ReaderRequest.model`) through `Model.types`, `TypeDecl.fields`/`closed`/`params`, `Instance`,
`BUILTIN_TYPES` and `TypeRef::Enum`/`Signature` (`ui-reader/src/resolve.rs:42`, `:627-760`).

- **(a)** Readers of `/1` and `/2` keep writing 0.1 units until the switch. After it spec
  refuses them `unsupported-protocol` (map §2.7, G21, slice B12). So the reader must write
  `spec 0.3` over the model/2 protocol (d). Its resolver must then read `Type` (struct, enum,
  alias) and `System`, with no `TypeRef::Signature` and no inline `TypeRef::Enum` (contracts v2,
  Type references). Parameter types are written as authored (`Text`), which becomes `String`.
  The node ids `instance:` are kept (map §2.4).
- **(b)** G8: how an instance is written in `spec 0.3` (D23: "systems/1's surface style"), slice
  B10. The reader writes nothing else. G14: `use` with braces, slice B2. G21: refuse `/2`
  readers or convert in memory, slice B12. Protocol /4: not built (a, d).
- **(c)** `Binding.expression` is entaxis-ui's own binding language, printed with
  `spec-model/1`'s canonical text. `spec-model/1` stays frozen and kept (map §1.1), so nothing
  forces a change. Whether bindings follow systems/N's canonical text (`&&`, `E.m`) is this
  repository's decision, after the IR is `spec 0.3`.

### 6. ui-web's input: `writers/ui-web`

`WriterRequest.model`, a `spec-model/1` model over `spec-plugin/2`. Fields read:

- `Model.types`, `instances`, `impls`, `spans` (`instance:<name>`);
- `TypeDecl.name`, `package`, `params`, `closed`, `fields`, `machine` (`field`, `states`,
  `initial`, `transitions`: `from`, `to`, `event`, `refusal`), `collection`, `checks`;
- `Field.ty`, `scope`, `derived`, `default`;
- `TypeRef::Named`, `Enum`, and `Signature` (`params`, `results`, `refuses`);
- `Instance.name`, `ty`, `package`, `values`;
- `Value::Text`, `Nat`, `Bool`, `List`, `Ref`, `Member`, `Duration`;
- `Expr` and `BinOp` of `check` clauses, compiled into the answer decoders
  (`ui-web/src/answer.rs:91`), and `identity(f)`/`unique(f)` read from `checks`
  (`ui-web/src/types.rs:119`);
- `spec_document::expand` over `Impl` (`ui-web/src/lowering.rs:117`).

- **(a)** Under `spec-model/2`: a closed set is `Type` `enum` (`members`). A record is
  `Type` `struct` (`fields`) or `System` (`params`, `state`, `lets`, `operations`,
  `invariants`, `lifecycle`, `collection`). A signature field is an `Operation` (`input`;
  `returns` the lifted struct `<T>.<o>.Result`, G15; `refusal_set` and `refuses`). `scope` is
  `params`, `derived` is `lets`. `Text` is `String` and `Nat` is `int{natural}`. Instances,
  impls and their `Value`s keep `spec-model/1`'s types (contracts v2, choice 2), so the IR
  lowering (`model.rs`, `lowering.rs`) changes least.
- **(b)**
  - G4: no `checks` in `spec-model/2`, so the answer decoders and RepeatKey identity lose their
    source. Slice B10.
  - Transitions: `spec-model/2` holds no transition list, and the state test in `Require` and
    `Outcome` is `embed`'s own choice (contracts v2, choices of A3, 3). Decided (org's answer 2):
    the state graph that `service.rs:69` and `ui-model` present reads `spec model --lifecycle`
    (`schemas/4/lifecycle.schema.json`, A4). The model's conditions are not read for it.
  - `spec-document`: map §1 covers 15 crates. `crates/document` came to main after the map's
    base 45cb08e and has no entry, so how `expand` reads `spec-model/2` is not designed.
  - Protocol: until `spec-plugin/4`, a `/2` writer gets `project(M2)` only inside `embed`'s
    image (map §2.7). The IR's G4, G7 and B6 forms lie outside it, so ui-web must speak /4 (a,
    d).
- **(c)** None beyond the gaps.

### 7. The service view: `writers/ui-model`

Reads the application's model (`todo-docker`, `console-kinds`): every type but closed sets, its
machine, fields (`scope`, `derived`, `default`), signature events (`params`, `results`,
`refuses` and the members of that closed set), instances, `collection`
(`ui-model/src/lib.rs:200-303`).

- **(a)** `ServiceType` comes from `System`: `params`/`state`/`lets` give the fields,
  `operations` the events (queries as `kind: query`), `lifecycle` the state field.
- **(b)** Transitions: read from `spec model --lifecycle`, as item 6. The trace changes (map
  §2.5, G20): `ambiguous` goes, `refusal` stands on every refusal, and `unknown` and `open` are
  added. The IR's `StepOutcome` (`.model/service.spec:229`, with `Ambiguous`) and `TraceLine`'s
  check `present(refusal) implies outcome == Moved` (`:255`) contradict that. G20 is settled in
  `schemas/4/trace-line.schema.json` and `sim-step.schema.json` (A4, org's answer 3). Those
  schemas say whether the IR or the trace changes.
- **(c)** The Go service's routes and bodies, as item 2.

### 8. Plugin protocol: `writers/spec-ui`

`PROTOCOL = Version::V2`, and for the writer since delivery d `PROTOCOL_4 = Version::V4`
(`spec-ui/src/lib.rs`). On main b951db0 `PROTOCOL = Version::V3` (D160) beside
`PROTOCOL_4`; `/2` is gone (§ On main b951db0). Protocol types used:

- spec-ui: `Request::from_json_as`, `WriterRequest`/`WriterAnswer`, `ReaderRequest`/`ReaderAnswer`,
  `CheckAnswer`, `Diagnostic`, `ProtocolError`, `to_json`;
- ui-reader: `CoverageEntry`, `Location`, `Provenance`, `RefusalClass`, `Severity`;
- ui-web: `File`, `Span`, `path_problem`.

Declared with `protocol = 2` in the `demo:todo:build` manifest (`Taskfile.yml:412-417`), in
README step 3, and in entaxis-studio's `ui/.spec`.

- **(a)** The model/2 protocol becomes `Version::CURRENT` at the switch (map §2.7, B12). The
  plugin declarations name its number.
- **(b)** It is `spec-plugin/4` (org's answer 1). Built for writers at cbbfe66: spec-ui answers a
  writer request of `/4` (§ Delivery d at cbbfe66). Checks and readers of `/4` are not built.
- **(c)** Whether `ProtocolError`, provenance and coverage keep their Rust shape. map §2.7 says
  they keep their JSON shape.

### 9. spec commands run by the Taskfile and the docs

| Command | Where | Change | Waits on |
|---|---|---|---|
| `cargo install --git … --rev <pin> spec-cli` | `Taskfile.yml:344-357` (`spec-cli`) | follows the one pin in `writers/Cargo.lock` | — |
| `spec model <file>` | `Taskfile.yml:367`, `:419` | gives `spec-model/2` for a `spec 0.3` file | b |
| `spec build --model … --target go --entry service` | `Taskfile.yml:368`, `:420` | the `spec-model/2` lowering and Go service | A6 |
| `spec install console` | `Taskfile.yml:409`, README | manifest as `spec 0.3` | B10 (G8), e |
| manifest written by `printf` (`Dependency`, `Project`, `Build`, `Plugin protocol = 2`) | `demo:todo:build` | `spec 0.3` surface, protocol /4 | B10; `/4` done in `writers:console4` (d), `demo:todo:build` keeps `/3` since main's D160 |
| `spec build <dir> --target ui-web` | `demo:todo:build`, `writers:console4`, README | model/2 to the writer | done over `/4` in `writers:console4` (d) |
| `spec install .model`, `spec install spec/contracts` | README | manifests as `spec 0.3` | B10, e |
| `spec read jsx … --with … --option package=…` | fixture READMEs; reader tests send the same request | reader over /4, output `spec 0.3` | d, B10 |
| `spec check`, `spec fmt --check` | fixture READMEs, README | `fmt` reads `spec 0.3` now (9e35c79); `check` | b |
| `spec_check::check_sources[_with]` | every writer and reader test | gives `spec-model/2` for `spec 0.3` text | b |

No task runs `spec sim` or `spec test`.

### 10. Outside this tree

- **entaxis-studio** depends on this repository's writers, the JSX reader, the kit and `.model`
  (`records/migration.md` item 6). It also declares `protocol = 2` in a `spec 0.1` manifest. It
  moves with items 5, 6 and 8.
- **systems/1 sources** (numbered projects, `studio/`, `targets/`, `fixtures/*.spec`, root
  `*.spec`) are read by entaxis-systems, not by spec. systems/N reads no systems/1 file. Its
  converter is `spec read systems1` (def §1, map §1.17), which no branch has. The world class,
  UI included, is not systems/N (def §2). (c) for this move.

## Gaps by slice

| Slice | Gaps that block entaxis-ui |
|---|---|
| A4 / d | delivered at 2346679: `schemas/4`, `spec model --v2`, `--lifecycle`, G20, `embed` of records that hold instances, G4 as type rules, B6, G7, G9. The console with a service as one model embeds at `w16-embed` 6c0b98a. `spec build` sends `spec-plugin/4` to writers at `w16-writers4` cbbfe66. Open: checks and readers of `/4` |
| B2 | `spec model` of `spec 0.3`; G14 `use a::{B, C}`; `--lifecycle` for `systems 2` files |
| B4 | a field holding an instance of a declared record in `spec 0.3` source: 124 fields of 57 IR record types |
| B6 | built at bec9bb4 (`Int`, `Number`, the signed exact decimal, `/`). `Decimal` embeds as `decimal`: 8 fields and 5 defaults in `.model`, 5 places in `console-kinds` (§ `embed` and the checks at bec9bb4). The Go service on `spec-service/4` does not hold `Number` yet |
| B7 | G9 duration literals: surface everywhere. `embed` takes the field default of `console-kinds` |
| B10 | G4 `check` clauses (384 in `.model`, ui-web's decoders and keys); G7 generics (2); G8 the surface of instances, `impl` and the manifest |
| B11 / e | `spec upgrade` |
| B12 | G21 readers of `/1` and `/2` after the switch |
| A6 | the Go service on `spec-model/2`: built at a578054, its `commands` what can move at 09fe8e8, and `task writers:service` runs the console against it (§ Status, § spec-service/4 at 09fe8e8) |
| not planned | `spec-document` on `spec-model/2` |

Org's order after the checker (answer 6): B10 and B3, then B4, then B9 and B7.

## Pinned branch build (2026-12-18)

`writers/Cargo.toml` pins `spec-model`, `spec-protocol`, `spec-check` and `spec-document` to one
spec revision: first `w14-model-embed` 3d87b31 (65fbdb2), the commit that holds
`spec_model::v2`, then `w16-plugin-4` 1eb126a (80cab5b) and 2346679 (06f45e6), now `w16-embed`
6c0b98a (cacb83b), then `w16-sysn` a578054 (9b5e6e1), then `w16-writers4` cbbfe66
(0158159), then `w16-sysn` 09fe8e8 (b91ed9e), now `w16-sysn` bec9bb4 (07caa3d). The API
drift at 2346679: a `spec-model/2` duration is
`Duration { seconds }`, so `ui_model::value_v1` converts the seconds back to `spec-model/1`'s
milliseconds. 6c0b98a builds with no change; the view reads its `compat.collection` and the
lifecycle's `inferred`. a578054 builds with no change, and `spec model --v2` gives the
declarations of 6c0b98a, the spans now covering instances. cbbfe66 builds with no change: it
adds `v4::coverage_problems` and `spec build`'s writers over `/4`. The API drift at 09fe8e8:
an instance of `spec-model/2` holds values of `spec-model/2` (B2f, `v2::FieldValue`), so the
service view gives them as `spec-model/1`'s with `ui_model::value_v1`, as it does the other
values, and the reader's resolver with spec's `v2::step_value_of_v1`. The API drift at
bec9bb4 (spec main 67f83c4, § `embed` and the checks at bec9bb4):
- a writer's answer holds `WrittenFile`;
- `spec-model/1`'s `Value` has `Absent`;
- `spec_protocol::schemas` is `/3`'s;
- the checker refuses a missing resource file.

All four crates come from one revision: `spec-check`, `spec-protocol`
and `spec-document` depend on `spec-model`, so two
revisions in one graph would give two incompatible `spec-model` types. `w14-syntax-n` 9e35c79
changes only `spec-syntax`, `spec-check`'s language-line dispatch and `spec-cli`. The writers
need none of those for the 0.1 text they check.

- At 3d87b31: `cargo test --locked` builds with no source change, and its 51 suites pass, 420
  tests. The lock changes the source revision of the five spec crates only. No API drift.
- At 9e35c79, a trial not kept: the same tests pass (419 tests; the doc tests were not built).
- Nothing breaks, because both branches add `spec-model/2` and the systems/N reader beside the
  `spec-model/1` and 0.1 paths the writers use. The move's work starts with A4's deliveries.

### `embed` over entaxis-ui's units

At 2346679, `spec model --v2` and `--lifecycle` of that commit's spec-cli:

| Units | `spec-model/2` |
|---|---|
| `.model/` | 114 types (with `ui::ValueModel`, below), 5 systems, 44 functions, 174 instances |
| `.model/` with the kit; with the console package; with the kit and `labels`, `document`, `scope` or `parameters` | the same declarations; 939, 1654, 1017, 1129, 1004 or 994 instances |
| `todo-docker`, `todo-demo`, `console-kinds` alone | 4, 3 and 5 types; 1, 1 and 2 systems |
| the console with `todo-docker` or `console-kinds` | refused, 516 forms: 392 G4 and 124 B4. At `w16-embed` 6c0b98a: embeds, below |

- In-process, `embed` gives the CLI's digest and `v2::lifecycles` its lifecycle document. The
  tests therefore embed in-process and read no generated file. `project(embed(m))` equals `m`
  (digest and JSON) for all ten sets that embed.
- The refused console set was a gap for spec, now closed. `todo-docker` and `console-kinds`
  hold a `std::build::Api` instance, and such a unit gives every type it serves a `collection`
  (contracts §1, Service collections). In one model with the IR, 78 IR types got one. At
  2346679 `embed` made each of them a system, so their checks (G4) and the fields that hold
  their instances (B4) were refused. A writer request carries one model of the IR and the
  service, so the console could not travel over `/4`.
- At `w16-embed` 6c0b98a a served record with no behaviour is a struct with
  `compat.collection`. The console with `todo-docker` embeds as 117 types, 74 of them IR structs
  with `compat.collection`, and 4 served systems (`ui::Offer`, `ui::Panel`, `ui::Menu`,
  `TodoTask`). With `console-kinds` it is 118 types, the same 74 structs, and 5 served
  systems (`Ticket` and `Note` in place of `TodoTask`). The generic `ui::Loaded` and
  `ui::FormScope` have no collection. `project(embed(m))` has the digest of `m` for both sets.

At bec9bb4 all 19 sets below embed, no form refused (§ `embed` and the checks at bec9bb4).

Before 2346679, at 3d87b31: a throwaway example, not committed, gives the evidence below. It checks each source set as the
writer tests do (`spec_check::check_sources`), runs `spec_model::v2::embed` on the model, and
`project` on what embeds. The source sets are `.model/`, `.model/` with the kit, the console
package, the console with each service fixture, each service fixture alone, and `.model/` with the
kit and each reader fixture (`figures`, `labels`, `document`, `messages`, `report`, `studio`,
`tones`, `trace`, `scope`, `parameters`, `brand`).

| Units | `spec-model/1` | `embed` |
|---|---|---|
| `.model/` | 112 types, 174 instances, 71 obligations | refused, 523 forms: G4 384 (`check` clauses), B4 124 (fields holding instances, 57 record types), B6 13 (`Decimal`), G7 2 (`ui::Loaded`, `ui::FormScope`) |
| every set with `.model/` (kit, console package, reader fixtures) | 112 to 117 types, up to 1633 instances | refused, the same 523 forms, plus those of the fixture's own types: `report` and `studio` 2 more G4 each; console with `console-kinds` its 7 |
| `todo-docker` alone | 3 types, 5 instances | ok: 4 types, 1 system; `project` round-trips with the same digest |
| `todo-demo` alone | 2 types, 2 instances | ok: 3 types, 1 system; same digest |
| `console-kinds` alone | 5 types, 4 instances | refused, 7 forms: B6 6 (`Decimal`), G9 1 (`effort : Duration = 0ms`) |

No G2, G5, G6, G10, G18 or B2 form is refused: inline enums lift, undeclared predicates become
functions, and the refusal transitions are self-loops. Instance values are never refused, since
they keep `spec-model/1`'s `Value` (contracts v2, choice 2). The kit's and the console's units add
instances only, so the IR's types alone block their models.

## Status at a578054

### Coded on this branch

The branch is `eui-spec03` (acc7bab). It and `eui-spec03-main` (8d85de6) were deleted on 22 December
2026, after 399d8df had brought their content to main. entaxis-org keeps both with their full history in
`entaxis-ui-spec03-branches-20261222.bundle`, where the commits this record names resolve.

| Commit | What |
|---|---|
| 80cab5b, 06f45e6, cacb83b | the pin: `w16-plugin-4` 1eb126a, then 2346679, then `w16-embed` 6c0b98a. cacb83b also reads a struct's `compat.collection` as the served record's collection and an `inferred` lifecycle (G11) |
| 1ff2c38 | reading of `spec-model/2`. `ui_model::service_view_v2` builds the service view from a `System` and the lifecycle document (`ui_model::lifecycle`, the `lifecycle` schema). `ui_reader` resolves names over a `spec-model/2` model (`Types::of_v2`, `ui_reader::v4::ReaderRequest`). `ui_web::v4::WriterRequest` and `render_with_service`. The `spec-model/1` path is kept |
| 05a8c53 | G20: the trace line of `spec-model/2` (`transition`, `unknown`, `open`, contracts §4's rules as checks), the TraceLine screen and the runtime's `readTraceLine`. `writers/fixtures/plugin4/trace-lines.json` is held to `trace-line`. Since f1e116b it is `ui::TraceLine4` and `ui::StepOutcome4`, and `ui::TraceLine` is `spec-model/1`'s again |
| b768d2f | the trace page and the browser test server read `GET api/_trace` (answer 7). This is correct for a `spec-model/1` build too |
| 9cf4578 | the runtime's tagged values of `spec-model/2`, with the model decision below. `values.json` (spec's own examples) is held to the `Value` definition, and `sim-v2-todo.json` (real `spec sim --v2` answers) to `trace-line`, `sim-step` and `Value` |
| 3b63bf5 | the reading held to spec's embedded models. The twelve reader directories answer their expected units over `/4`, valid against `reader-answer`. The console over `todo-docker` and `console-kinds` with the `spec-model/2` service view is the `spec-model/1` page, except for the type names and the state graph |
| cacb83b | the same page comparison with the whole console build (IR, kit, console, service) embedded as one model. The served types match those of the service alone, and the IR's structs with `compat.collection` are not listed (the IR's package) |
| 9b5e6e1 | the pin `w16-sysn` a578054; the reading checks pass unchanged |
| f1e116b | the console on `spec-service/4` (below), selected by the build's model version; the `spec-model/1` pages byte for byte those of main. `task writers:service` gains a second case against the Go service on `spec-model/2` |
| 38a0e0c | a Choice names its closed set (`ui::ServiceInput.closedSet`, `ui::Element.closedSet`, `data-closed-set`), so a member of `spec-model/2` is sent as `{kind: member, type, name}`, alone, as a list's item and as a map's key; a draft's map is a Map, sent on `spec-model/2` as `{kind: map, entries}`. `task writers:service` gains console-kinds on `spec-service/4` |
| c7a13a2 | the value and simulation fixtures of 6c0b98a. `values.json` and `sim-v2-todo.json` are unchanged but for their descriptions. `sim-v2-kinds.json` is new: `spec sim --v2` over `console-kinds`, with real decimals and durations, held to `trace-line`, `sim-initial`, `sim-step` and `Value`. Each step's `set` texts are the runtime's canonical texts of the values the step leaves |

The page comparison (3b63bf5; cacb83b with the console as one model) shows exactly two
differences:

- A type is named as `spec-model/2` names it: `Text` is `String`, `Decimal` is `decimal`.
- The state graph shows the moves alone, because `spec-model/2` has no refusal transitions. The
  13 refusal transitions of `todo-docker` and the 9 of `console-kinds` are gone. Every move is
  the same.

Every event's form edits the same inputs.

### What each schema of `schemas/4` changes for us

| Schema | For entaxis-ui |
|---|---|
| `spec-model` | the model that `ui-model`, `ui-reader` and `ui-web` read (`Type`, `System`, `Operation`). Its `Value` kinds are the runtime's codec, unchanged from 2346679 to 6c0b98a: a duration is its seconds as a decimal numeral (`1.5s`), a time its milliseconds. A generic system has `type_params`. A served record's `compat.collection` lists it in the console. `Emit` and `Explore` are not read |
| `writer-request` | `ui_web::v4::WriterRequest`: the model, its digest and `schemas` |
| `reader-request`, `reader-answer` | `ui_reader::v4`. The answer keeps `/2`'s fields under protocol `spec-plugin/4`, and its schema holds it valid |
| `writer-answer` | `/2`'s fields under protocol `spec-plugin/4`. Not yet held to the schema |
| `lifecycle` | the console's states and transitions (`ui_model::lifecycle`). An `inferred` lifecycle is the machine of a system that names none |
| `trace-line` | G20: the IR's `TraceLine4` and `StepOutcome4` (`TraceLine` stays `spec-model/1`'s), `TraceLine4.jsx`, `readTraceLine` |
| `sim-step`, `sim-initial` | test input (`sim-v2-todo.json`, `sim-v2-kinds.json`). A `spec-service/4` instance has the shape of their states |
| `sim-error` | not used yet: the JSON of a run error of `spec sim --v2 --step` |
| `check-request`, `check-answer` | none; no check plugin here |

### How a page knows which model an answer carries

Each use names it. `ui::HttpUse` gains `values : ValueModel = SpecModel1`
(`ValueModel = SpecModel1 | SpecModel2`). A use on `SpecModel2` writes `"values": "spec-model/2"`
into the live program, and the runtime decodes its answers, encodes its bodies and builds its
queries in that model. A value of the other model is refused by name.

- The JSON alone cannot decide it: `member`, `list`, `ref` and `bool` exist in both models.
- A page may read a service of one model and a simulation of the other.
- JSON `null` in a `spec-model/2` value is a value nobody knows. It shows as the page's
  `ui::Page.unknownText` (default `unknown`), which the live program carries as `unknown`. The
  runtime holds no English for it.

### What waits

- **The IR on `spec-model/2`.** ui-web reads the IR from `spec-model/1`: instances, and the IR
  types' defaults and `check` clauses, which it compiles into the answer decoders and the
  identity and unique keys. Over `/4` it reads them from the projection of the request's model
  (§ Delivery d at cbbfe66). Reading the `spec-model/2` type rules (G4) itself waits on the IR
  written in `spec 0.3` (B10, B4). Until then every model of the IR is a 0.1 embedding, which
  `project` takes.
- **The Go service.** Done: `task writers:service` builds todo-docker's Go service twice with
  the pinned CLI (a578054), on `spec-model/1` and with `spec build --v2` on `spec-service/4`.
  It runs the two actors against each, the `spec-model/1` console against the first and the
  console on `spec-service/4` (`tests/golden/todo-docker-v2`) against the second (f1e116b). A
  third case builds console-kinds with `spec build --v2` and sends its member inputs from
  `tests/golden/console-kinds-v2` (38a0e0c). All three pass.
- **A Choice in a draft.** Done (38a0e0c): the service view gives a `spec-model/2` member input
  its closed set, the kit's Choice takes it, the writer writes it as `data-closed-set`, and the
  draft's member carries it. console-kinds' `prioritize`, `plan` (a list's items) and `stock`
  (a map's keys) reach a578054's Go service on `spec-service/4` (`task writers:service`).
- **The reader's output.** It stays `spec 0.1` until G8 and G14 (B10, B2). The IR's type texts
  stay `spec 0.1` too, and the `spec-model/2` resolver reads them with `embed`'s names.
- **`spec-document`** on `spec-model/2`: not planned.

### The console on `spec-service/4` (f1e116b, on answer 7)

The service view's version selects the path: the writer gives each `ui::ServiceType` its `model`
(`SpecModel1`, `SpecModel2`), and `TypeScreen.jsx` reads the instances of `instances4` when it is
`SpecModel2`, else those of `instances` as before. The `spec-model/1` pages are byte for byte
those of main. The trace line is split for it: `ui::TraceLine` and `ui::StepOutcome` are
`spec-model/1`'s again, the line a service built from `spec-model/1` answers (05a8c53 had made
them G20's, so the `spec-model/1` console refused its own service's lines), and G20's line is
`ui::TraceLine4` and `ui::StepOutcome4`, shown by `TraceLine4.jsx`. Against the plan:

1. **Instances**, as planned, in a type of their own, `ui::ServiceInstance4` (`ServiceInstance`
   stays for `spec-model/1`): `lifecycle`, `params`, `state`, `lets` and a served record's
   `fields` as lists of named `Value`s, `runErrors` by let (`ui::LetRunError`, `ui::RunError`
   `{code, message, node}`), `commands` and `queries` (`ui::Availability` `{name, unknown,
   runError}`). `InstanceView4.jsx` shows the lifecycle state, the four groups, an unknown let as
   the page's `unknownText` and each stopped let with its code and message. The use
   `instances4` is on `values = SpecModel2` and names `type` unread.
2. **Availability.** A form is shown for each operation the instance's `commands` or `queries`
   list now; an operation not listed has no form. One listed `unknown` carries a neutral note,
   since 09fe8e8 no longer a badge (§ spec-service/4 at 09fe8e8). No
   transition table is read. Not shown: "Unavailable" for an operation the list leaves out (the
   binding slice has no membership test), and an availability's `runError`. D116 is on
   `eui-batch-b`, not on this branch; its `spec-model/1` path stays as it is there.
3. **The machine view**, as planned: the lifecycle document's moves, no refusal transitions;
   the refusals per operation are the event's `refusals`.
4. **Fire**, as planned: `fire4` and `fireEvent4` (`EventForm4.jsx`) send `spec-model/2` values
   and read the G20 trace line; `runErrorOf` reads the run error object by its code.
5. **Idempotency**, as planned: the key is sent and ignored.
6. **Trace.** The trace page's use is on `values = SpecModel2`: `/api/_trace` is
   `spec-service/4`'s alone, and takes `int` and `bool` query values.
7. **Routes.** The console keeps its build-time routes. The service test holds the page's
   collection to `GET /api/_routes`.
8. **Facts.** No console use sends facts yet; `canonical2` gives their texts.
9. **Dev seed.** Not done: `serve.mjs --seed` (D115) is on `eui-batch-b`.

The writer now compiles pages on a thread with a 64 MiB stack: the console on `spec-service/4`
nests a form in an operation in an instance in a query in a tab, deeper than a test thread's
2 MiB allows in a debug build.

Found on spec's side (sent to spec by the coordinator, 2026-12-18):

- build §5.1 (An instance, `commands`): outcomes and the lifecycle take no part, so for an
  embedded `spec 0.1` unit, whose requires are guarded by the state, an operation with no outcome
  from the instance's state is listed: at `Absent` `rename`, `complete`, `reopen` and `delete`,
  at `Open` `add`. Each answers `no-outcome`. The console therefore shows their forms. Fixed at
  09fe8e8 (§ spec-service/4 at 09fe8e8).
- build §5.1 (A step, the canonical texts of fact keys) writes a duration `1500ms`; contracts §1
  (`spec-model/2`, Canonical text) writes `1.5s` (G9). Fixed at 09fe8e8: seconds and `s`,
  `late(1.5s)` (build 09fe8e8 :997).
- build §4.9: writer plugins on `spec-model/2` (`spec-plugin/4`) are not built, and `spec build`
  refuses a plugin that declares protocol 4 (docs/plugins.md §6.7). The console on
  `spec-service/4` is therefore built by the writer's own tests (`tests/golden/todo-docker-v2`),
  not by `spec build --target ui-web`. Built at cbbfe66 (§ Delivery d at cbbfe66).

## Delivery d at cbbfe66

`w16-writers4` cbbfe66 (on `w16-sysn` a578054): `spec build --target <writer>` calls a writer of
`protocol = 4` over `spec-plugin/4` (plugins §6.7, **Writers (built)**). The request carries
`model` (`spec-model/2`: a systems/N unit's model as checked, a spec 0.1 unit's embedding with
its spans under the node ids of `spec-model/2`), `digest`, `options` and `schemas`. It has no
route table, resources or libraries yet; those join `/4` after `/3` lands. The answer is
`WriterAnswer::of_version(Version::V4, …)`, and spec holds its coverage to the model's spans
(`v4::coverage_problems`). An entry at a node without a span, such as the alias `Natural` that
`embed` adds, is `bad-answer`. A 0.1 form `embed` cannot carry stops the build as
`unsupported-construct`, naming it, before the writer is called.

### On this branch

- **Pin** (0158159): the four spec crates at cbbfe66, with no source change.
- **spec-ui** speaks `/2` and `/4` side by side. It reads the version each request names
  (`Version::of_message`). A request of `/4` is read with spec's own types
  (`spec_protocol::v4::Request`), which replace the request ui-web had typed from the schema.
  The writer `ui-web` answers it in `/4`. A check of `/4` gets `unknown-plugin`, as on `/2`. A
  reader request of `/4` goes to `ui_reader::v4::read`; spec sends none, since readers of `/4`
  are not built. A plugin declaration names one version per contribution: `writers:console4`
  declares `ui-web` with `protocol = 4`, and `demo:todo:build` and README keep `protocol = 2`.
- **ui-web over `/4`** (`ui_web::v4::write`):
  - The service comes from `model` as sent: `ui_model::service_view_v2` with spec's lifecycle
    document (`Lifecycle::of_model` over `spec_model::v2::lifecycles`, what `spec model
    --lifecycle` prints). The console is the one on `spec-service/4` (f1e116b, 38a0e0c).
  - The IR, the kit and the console units come from `spec_model::v2::project(model)`, spec's
    inverse of `embed`. For an embedded 0.1 unit, `project(embed(m))` is `m`. The renderer
    still reads `spec-model/1`: instances and the IR types' `check` clauses (decoders, identity
    and unique keys). A model outside `embed`'s image is refused as `ui-web-unsupported`,
    naming each form `project` names. Reading the IR natively, from type rules instead of
    checks (G4), waits on the IR written in `spec 0.3` (B10, B4).
  - Coverage, all `mapped`, each at its node's span in `model`:
    - each `ui::Page` instance (`instance`);
    - each served system or struct (`system` or `type`);
    - its params, state, lets or fields;
    - its operations.

    A node without a span gets no entry: `Natural`, or the lifted lifecycle enum
    `TodoTask.state`.
- **Tests.** `tests/model2.rs` sends the console with each service, embedded as one model, to
  `v4::write`. The files equal those of the in-process path, which the goldens
  `todo-docker-v2` and `console-kinds-v2` hold byte for byte. `coverage_problems` is empty,
  and there is one entry per page, served system, field and operation. A hand-written
  `spec-model/2` model outside `embed`'s image is refused by name, a model of
  `spec-model/1` is refused, and an embedded unit without a page is `ui-web-invalid`.
  `spec-ui/tests/protocol.rs` runs the program on a `/4` request. The answer is valid against
  `schemas/4/writer-answer`, reads back as `/4`, and holds its coverage; the same program
  still answers `/2`. `cargo test --locked`: 55 suites, 438 tests.

### Real builds over `/4`

`task writers:console4` does the following for each service:

1. Installs the console package (`spec install console`).
2. Writes a manifest that depends on it and declares `uiWeb : Plugin { protocol = 4,
   contributes = [Writer], program = <spec-ui> }`.
3. Runs `spec build <dir> --target ui-web`.

| Service | `spec build` prints | `index.html` |
|---|---|---|
| todo-docker | `ok todo ui-web … 213756 bytes; coverage 11 mapped, 0 as comments, 0 refused` | 89052 bytes |
| console-kinds | `ok kinds ui-web … 307524 bytes; coverage 21 mapped, 0 as comments, 0 refused` | 182820 bytes |

Both `index.html` files equal the goldens `todo-docker-v2` and `console-kinds-v2` byte for
byte. `app.css` equals the console's and `app.js` the runtime. `task writers:service` now runs
`writers:console4` first. Its two `spec-service/4` cases serve those built files
(`UI_WEB_CONSOLE4`, `UI_WEB_CONSOLE4_KINDS`) in front of the Go services, where they served
the goldens before. All three cases pass against the CLI of the pin (`slot --here`, 3 of 3).

`task spec-cli` now builds each pinned revision in its own target directory. With one shared
directory, `cargo install` at cbbfe66 took the a578054 build it found there as fresh and installed
it under the new revision. The first `writers:service` run then failed: that CLI does not speak
`/4` to writers, so the build stopped with `FAIL todo: unknown-plugin: no plugin ui-web makes a
writer`.

### What spec refused

Nothing. Neither build hit `unsupported-construct`: every unit set of ours embeds (6c0b98a),
the console with a service as one model included. Neither hit `bad-answer`: every coverage
entry is the span of a node, and no entry names `Natural` or `TodoTask.state`, which have no
span.

## spec-service/4 at 09fe8e8

`w16-sysn` 09fe8e8 holds cbbfe66's writers over `/4`, B2f's checker fixes, B4's checker and
interpreter, and these `spec-service/4` fixes (build 09fe8e8 :967-984, :997):

- `commands` lists what can move: the command's requires hold and one of its outcomes can be
  taken from the instance's state. It is `unknown: true` when either is unknown. A command
  whose inputs are not yet given therefore comes back unknown.
- A command the list leaves out still answers `200`, refused with `no-outcome`.
- A fact key's duration is its seconds and `s`: `late(1.5s)`.

The pin moves to 09fe8e8 (b91ed9e); the console follows in a4c5c84.

### What the Go services list

What the services list, read from the binaries `spec build --v2 … --entry service` writes at
09fe8e8 (`?` is `unknown: true`):

| Service | State | `commands` |
|---|---|---|
| todo-docker, `milk` | `Absent` | `add?` |
| | `Open` | `rename?`, `complete?`, `delete?` |
| | `Done` | `reopen?`, `delete?` |
| console-kinds, `t1` | `Absent` | `open?` |
| | `Open` | `estimate?`, `quote?`, `comment?`, `plan?`, `stock?`, `prioritize?`, `close` |
| | `Closed` | none |

`complete` at `Done` and `estimate` at `Closed`, neither listed, answer `200` with `{"outcome":
"refused", "refusal": "no-outcome"}`.

### The console

- **The note.** An operation listed `unknown` shows a neutral note in its place, a paragraph,
  where it showed a badge "<name>: a require is unknown". `InstanceView4.jsx` authors the note's
  text as the parameter `unknownNote: Text = "depends on your inputs"`. The reader writes it
  into the IR as that parameter's default (`writers/fixtures/console/InstanceView4.spec`), and
  the writer renders it at build time. The runtime holds no text for it. The goldens
  `todo-docker-v2` and `console-kinds-v2` change only there.
- **Forms.** A form is shown for each listed operation. A step that moves the instance out of
  the states where its command can move takes that command's form away with the refresh after
  the fire. `add` goes at `Open`, `complete` at `Done`, `open` at `Open`.
- **Tests.**
  - `service.spec.mjs` holds the forms and notes of each card to the lists above, for both
    actors, at each state. It reads the moves from the state and the trace page, since the form
    that fired may be gone. A `complete` at `Done` gets `200` refused `no-outcome`.
  - The test server's stand-in of `spec-service/4` (`api4.json`) lists console-kinds' `t1` at
    `Open` as the real service does.
  - `writers/fixtures/plugin4/service4-todo.json` is recaptured from the todo service at
    09fe8e8; the runtime's test of it reads `add` alone at `Absent`.

### Checks at 09fe8e8, all through the pool

| Check | Where | Result |
|---|---|---|
| `cargo test --locked` | the build node | 55 suites, 438 tests pass |
| `cargo clippy --all-targets -D warnings`, `cargo fmt --check` | the build node, here | clean |
| `node --test ui-web/runtime/*.test.mjs` | `slot --here` | 116 pass |
| `task writers:browser` (test server, its `/v2/` stand-in) | `slot --here` | 52 pass |
| `task writers:console4` (`spec build --target ui-web` over `/4`, CLI of the pin) | `slot --here`, within `writers:service` | todo `ok … 213623 bytes; coverage 11 mapped, 0 as comments, 0 refused`, `index.html` 88919 bytes; kinds `ok … 307249 bytes; coverage 21 mapped, 0 as comments, 0 refused`, 182545 bytes; each byte for byte its golden |
| `task writers:service` | `slot --here` | 3 of 3: the `spec-model/1` console, the console on `spec-service/4`, console-kinds on `spec-service/4` |

`task spec-cli` built the pin's CLI in its own target directory (`build/spec-cli/target/09fe8e8…`),
a fresh build, as intended (§ Delivery d at cbbfe66).

### What spec refused

Nothing. Neither real build hit `unsupported-construct` (plugins §6.7) or `bad-answer`
(`v4::coverage_problems`). The Go services answered every step as build §5.1 says.

## `embed` and the checks at bec9bb4

`w16-sysn` bec9bb4 holds 09fe8e8 and adds the following:

- B6's numbers: `Int`, `Number`, the signed exact decimal, `/`, `idiv`, `irem`, `mod`, and named
  run errors (`docs/numbers.md`);
- B2g's checker fixes G1 to G10;
- spec main 67f83c4, with `spec-plugin/3` published.

`/4` is unchanged for a writer. Its request still has no route table, libraries or resources,
which `/3` gives a writer; `/4`'s schema has no field for them yet (bec9bb4 `docs/plugins.md`
:811-813). That line still says "until `/3` lands here", while bec9bb4 holds `/3`. The Go service on `spec-service/4` does not hold `Number` values
yet; that fix is on another spec branch, and no unit of ours has a `Number`.

The pin moves to bec9bb4 (07caa3d).

### `embed` over every unit set

`spec model --v2` (spec's `v2::embed`) of bec9bb4 runs over the 19 sets of the probe at 3d87b31
(§ `embed` over entaxis-ui's units):
- `.model/`;
- `.model/` with the kit;
- the console package, alone and with each service;
- each service alone;
- `.model/` with the kit and each reader fixture.

Each set embeds. No form is refused under any gap or slice:

| Units | `spec-model/2` |
|---|---|
| `.model/` | 120 types, 5 systems, 174 instances |
| `.model/` with the kit; with each reader fixture | 120 to 122 types, 5 systems, 943 to 1177 instances |
| the console package; with `todo-docker`; with `console-kinds` | 120, 123, 124 types; 5, 6, 7 systems; 2114 to 2119 instances |
| `todo-docker`, `todo-demo`, `console-kinds` alone | 4, 3, 5 types; 1, 1, 2 systems |

Of the 523 forms refused at 3d87b31 in `.model/`, every one now embeds:

| Form | Count | Embedded since | Now |
|---|---|---|---|
| G4 | 384 | 2346679 | type rules |
| B4 | 124 | 2346679 | instance values |
| B6 | 13 | 2346679 | `decimal` |
| G7 | 2 | 2346679 | `type_params` |

`console-kinds`' seven forms embed too:
- B6, 6: `decimal`;
- G9, 1: a duration.

**Decimals** at bec9bb4:
- The IR's eight `Decimal` fields are `decimal`, for example `ui::Token.leading`.
- Its five decimal defaults are decimal values, for example `ui::Size.units` `0.0` and
  `ui::Size.weight` `1.0`.
- `console-kinds` has five `decimal` places: the state `cost` and the inputs of `quote`,
  `comment`, `plan` and `stock`. `cost`'s default is the decimal `0.0`, and `effort`'s default
  is the duration `{"seconds": "0"}`.

### Checks at bec9bb4, all through the pool

The API drift at bec9bb4, fixed in 07caa3d:

- **Written files.** `spec-plugin/3` adds binary files: a writer's answer holds `WrittenFile`,
  text or bytes (bec9bb4 `docs/plugins.md` :452). ui-web writes text files only.
  `ui_web::v4::write` builds its answer from them with `WriterAnswer::of_version`, and the
  tests read a file through `WrittenFile`.
- **`Absent`.** `spec-model/1`'s `Value` has `Absent`, the known absence of an `Option`
  (`docs/records.md` §2).
  - The answer decoders leave out a check clause that compares with it, like other clauses the
    runtime does not evaluate.
  - A default of `absent` has no form in an answer and is refused by name.
  - No unit of ours writes `absent`.
- **Schemas.** `spec_protocol::schemas` gives `/3`'s. spec-ui still speaks `/2`, so its protocol
  test holds its messages to the frozen `/2` schemas in the pinned checkout
  (`crates/protocol/schemas/2/`).
- **Resource files.** The checker refuses a `Product` resource whose path names nothing,
  relative to the file that declares it (`resource-missing`, `docs/resources.md` :94). The
  tests of links to shipped files (D108) name their unit beside two synthetic files committed
  for them, `writers/fixtures/resources/report.csv` and `logs/run.txt`.

| Check | Where | Result |
|---|---|---|
| `cargo test --locked` | the build node | 55 suites, 438 tests pass |
| `cargo clippy --all-targets -D warnings`, `cargo fmt --check` | the build node, here | clean |
| `node --test ui-web/runtime/*.test.mjs` | `slot --here` | 116 pass |
| `task writers:browser` | `slot --here` | 52 pass |
| `task writers:console4` (`spec build --target ui-web` over `/4`, the pin's CLI) | `slot --here`, within `writers:service` | todo `coverage 11 mapped, 0 as comments, 0 refused`, kinds `coverage 21 mapped, 0 as comments, 0 refused`; each page, `app.css` and `app.js` byte for byte as before |
| `task writers:service` | `slot --here` | 3 of 3 |

`task spec-cli` built bec9bb4's CLI fresh in its own target directory. `spec --version`
prints `spec 0.1.0 (unknown)` for it, and for the CLI built in the spec worktree through the
pool: neither build sees a `.git` (cargo's git checkout, slot's synced tree).

### What spec refused

Nothing. `spec model --v2` embeds all 19 sets. Neither real build hit `unsupported-construct`
(plugins §6.7) or `bad-answer` (`v4::coverage_problems`). The Go services answered as at
09fe8e8.

## On main b951db0

The branch was brought onto entaxis-ui main b951db0 by cherry-pick, in order, from its base
20b8dd0. Main had moved on by 54 commits:
- the compact console (D110 to D120);
- the graph (D121 to D128) and the editor (D129 to D137);
- the kit's gaps (D140 to D143), the runtime's values of spec-model/2 (D144, taken from this
  branch's 9cf4578) and IntegerField (D145);
- follow-ups (D146 to D152);
- spec-plugin/3 at spec main d458bb2 (D160 to D165) and live-graph marks (D166).

### What was taken, dropped or cut

- **Pin.** The eight pin steps become one commit that pins w16-sysn bec9bb4. It holds spec main
  67f83c4, which is later than main's d458bb2. The pin-only commits 65fbdb2, 80cab5b, 9b5e6e1
  and 0158159 are dropped. 06f45e6, cacb83b, b91ed9e and 07caa3d keep their code alone.
- **Already on main.**
  - b768d2f, the trace at `api/_trace`, is main's own fix and is dropped.
  - 9cf4578 is D144, except its tests of schemas/4. Those tests are taken: the values and the
    simulated lines against `schemas/4`.
  - 38a0e0c, the Choice's closed set, is main's D150 and D151 in the IR, the reader, the kit,
    the writer and the runtime. Main's version is taken. The branch keeps one meaning beyond
    it: `ServiceInput.closedSet`, the closed set of a member input in the service view of
    spec-model/2, which InputControl gives its Choice.
  - 07caa3d's `Absent`, written files, schemas of `/3` and resource files are on main
    (`writers/fixtures/shipped`). Only its `/4` part is taken, and
    `writers/fixtures/resources` is not.
- **Decisions.** The branch added no D-number to console-design.md, so none was renumbered.

### What changed to fit main

- **Routes over `/4`.**
  - On main a service type names its list path and an event its fire path from the route
    table (D160). Uses `instances` and `fire` name no path; each call gives its own.
    `service_value` refuses a view without a table.
  - `/4`'s request carries no route table, so `ui_web::v4::default_table` derives the default
    table of routes.md §5 from the model. Each type outside the IR with a collection (a
    system's `collection`, a struct's `compat.collection`) gets its five routes, in view order.
    The console calls those paths.
  - The model2 tests hold it equal to the default table of todo-docker and console-kinds.
    No `routes.json` is written over `/4`.
  - The service view of spec-model/2 no longer reads `collection`, as main's view does not.
- **The console on spec-service/4.**
  - `instances4` and `fire4` take the whole path, as `instances` and `fire` do on main.
  - TypeScreen reads `instances4` at `type.listPath` when `type.model == SpecModel2`. Otherwise
    it reads main's `instances`, decided when the page is built. EventForm4 fires at
    `event.firePath`.
  - The v1 pages are main's byte for byte.
- **Protocols.** spec-ui speaks `/3` (main dropped `/2`, D160) and `/4` side by side. The graph
  module of ui-layout (D165) is built into spec-ui and answered over `/3`. An answer of `/4`
  holds text files alone (`schemas/4/writer-answer`), so the module does not travel over it,
  and `ui_web::v4` refuses a binary file by name.
- **The writer's thread.** The `/4` writer renders on main's writer thread with its own stack
  (D137), through `render_with_view`.
- **The order of transitions is open again.**
  - Main decided `ServiceType`'s `declaredMembers(transitions)` as the rule
    `all t in transitions : t.index < count(transitions) and transitions[t.index] == t`, the
    index of a list of spec-plugin/3 (D164).
  - `embed` at bec9bb4 refuses the index of a list: "the index of a list, which
    spec-model/2's index does not keep apart from a map's (B2)". The console's build over `/4`
    embeds `.model/` with it, so `writers:console4` stopped with `unsupported-construct`.
  - The rule is the open predicate again, as D128 kept it while spec-plugin/2 could not carry
    it, until B2 carries the index of a list. It is a gap for spec (B2). d3624f3d carries it,
    and the rule is back (§ The pin at d3624f3d).
  - records/ir-mapping.md and console-design.md D164 describe main's line.
- **A text is shown as it is (D117).** The value tests of spec-service/4 expect a string
  without quotes.
- **spec-cli.** The task builds the pinned revision with `SPEC_COMMIT=<rev>` in the build's
  environment, then checks that `spec --version` names it. The job runs here, so `slot` needs
  no `SLOT_ENV`. It prints `spec 0.1.0 (bec9bb4953a6fce84476aa22858a8768ab0a909d)`.

### Checks on the merged line

Every check ran through the pool. The CLI is bec9bb4's, from `task spec-cli`.

| Check | Where | Result |
|---|---|---|
| `task layout:wasm` | `slot --here` | built `build/layout-wasm` (graph.mjs, graph.wasm) |
| `spec check` of `.model/`, the console and the kit, each service, each reader fixture, the documents with spec's contract | here | 0 errors in every set; `.model/` 84 open obligations (main 78 with the same CLI) |
| `spec fmt --check` of `.model`, `console`, the console's and the kit's units | here | canonical |
| `spec read jsx` with spec-ui of this tree over `/3` | here | console 10 units, 1521 declarations, 0 refused; kit 73 units, 0 refused; the fourteen sets of `writers/fixtures/jsx` unchanged |
| `node --test` of the runtime and `serve.test.mjs` | `slot --here` | 165 pass |
| `task writers:browser` | `slot --here` | 102 pass |
| `task writers:console4` | `slot --here` | todo `coverage 11 mapped, 0 as comments, 0 refused`, kinds `coverage 21 mapped, 0 as comments, 0 refused`; each page as its golden |
| `task writers:service` | `slot --here` | 5 of 5: todo on its moved routes; the binding moved alone; the live graph's site; todo and console-kinds on spec-service/4 |
| `task layout:cir` | `slot --here` | 600 of 600 functions, 0 refused |
| ui-proof `Boundary` (`task -n portable`) | `slot --here` | 3 scenarios, 0 failed |

The 84 open obligations are main's 78 and six more:
- identity of `Availability`, `LetRunError` and `ServiceInstance4`;
- `present` and `absent` of `TraceLine4`'s transition;
- `declaredMembers` of `ServiceType`, open again.

**Pages through spec-ui over `/3`.** spec-ui of this tree wrote each model the writer's tests
render: `spec model` of the same units, and the tests' route table from `spec routes --json`.
- Equal to main's goldens: figures, console-kinds, todo-docker (`index.html`, `routes.json`),
  messages, workbench, tones, editor, studio, report and the document's guide.
- `single-file/figures.html` differs from main's only by the runtime it embeds.
- `trace-page` differs only by TraceLine4 and StepOutcome4, as on the branch.
- The v2 pages `todo-docker-v2` and `console-kinds-v2` are what `spec build --target ui-web`
  writes over `/4`.

**cargo on the build node.**
- `cargo test --locked`: 67 suites, 566 tests pass. Every golden reads the same, so none
  regenerates with a difference.
- `cargo clippy --all-targets -D warnings`: clean. `cargo fmt --check`: clean.

The first run stopped in `ui-web/tests/model2.rs`, which compares the v1 and v2 pages. It
still read the console as it was before main's compact console:
- A field's type now stands in its own paragraph (`>Text</p>`).
- console-kinds gained optional, list and map inputs (D140 to D143), whose types name
  `Text` and `Decimal` as arguments.
- The tabs' radio is `console.main.types`.

The test now renames a type name wherever it stands in a type, and leaves out the radio by
its name on main. No page changed.

## The pin at d3624f3d

The writers pin w16-sysn d3624f3d (`spec 0.1.0 (d3624f3db39733343e58498de9c4b1feee674521)`, built
in a spec worktree with `SPEC_COMMIT`). What it brings over bec9bb4 that touches us:

- **The index of a list over spec-model/2** (108d141d, 08bd848c). `index` keeps the list mark
  through `embed` and `project`, so main's rule `all t in transitions : t.index <
  count(transitions) and transitions[t.index] == t` (D164) goes over `/4`. `.model/service.spec`
  has it back, as on main, and the open `declaredMembers(transitions)` is gone.
- **A case is named by a text** (ca670b7d). `trace-line` and `sim-step` take `case` as a string
  alone; an unnamed case is its index as a text.
  - `writers/fixtures/plugin4/trace-lines.json`: the initial line of a run of cases names its case
    `"0"`, and the same line with the number `0` is invalid.
  - The runtime's `readTraceLine` reads a text alone.
- **A step's lines** (232805b7). `spec sim --v2 --step` answers `lines`: the step's line and the
  lines its run caused, in run order. `sim-step` requires them. `sim-v2-todo.json` and
  `sim-v2-kinds.json` are recaptured with the d3624f3d CLI. Their trace and initial state are
  unchanged, and each step answer gains `lines`.
- **B6 numbers in the Go service, B4's forms, B7 time.** No unit of ours uses `Number` or time.
  - The Go services of todo-docker and console-kinds build and answer as before.
  - `trace-line` now allows `t` and `fired` on a line, which the runtime does not read. Like
    `delivered`, `emitted`, `failure` and `reacted` before, such a line is refused by name. No
    service of ours writes one.
- **Secret fails closed.** The checker refuses every type written `Secret`.
  - No unit spec reads names it: `.model`, `console`, `kit` and `writers/fixtures` have no
    `Secret`.
  - The word stands as text alone in two systems/1 files that spec does not read: a form label in
    `fixtures/fields.spec` and a book title in `website/entaxis-ui-gallery.spec`.
  - `spec check` refuses nothing.

### Checks at d3624f3d, all through the pool

| Check | Where | Result |
|---|---|---|
| `spec check` of `.model/`, the console and the kit, each service, each reader fixture, the documents with spec's contract | here | 0 errors, 0 warnings in every set. `.model/` has 83 open obligations; main has 78 with the same CLI |
| `spec fmt --check` of `.model`, `console`, the console's and the kit's units | here | canonical |
| `spec read jsx` with spec-ui of this tree over `/3` | here | console 10 units, kit 73 units, 0 refused. Every unit, and the fourteen sets of `writers/fixtures/jsx`, unchanged |
| `cargo test --locked` | the build node | 67 suites, 566 tests pass |
| `cargo clippy --all-targets -D warnings`, `cargo fmt --check` | the build node, here | clean |
| `node --test` of the runtime and `serve.test.mjs` | `slot --here` | 165 pass |
| `task writers:browser` | `slot --here` | 102 pass |
| `task writers:console4` | `slot --here`, within `writers:service` | todo `coverage 11 mapped, 0 as comments, 0 refused`, kinds `coverage 21 mapped, 0 as comments, 0 refused`; each page as its golden |
| `task writers:service` | `slot --here` | 5 of 5 |
| ui-proof `Boundary` | `slot --here` | 3 scenarios, 0 failed |

The 83 open obligations are main's 78 and five more:
- the identity of `Availability`, `LetRunError` and `ServiceInstance4`;
- `present` and `absent` of `TraceLine4`'s transition.

**Goldens.** Only `single-file/figures.html` changed. spec-ui wrote it over `/3`, and it is main's
page with the runtime it embeds. Every other page reads the same.

## `spec upgrade`

No pushed spec branch has it. `main`, `w14-syntax-n`, `w14-model-embed`, `w14-systems-n` and
`plugins-ts-systems-n` hold no `upgrade` command or module in `crates/`, and neither do the
heads of `w16-plugin-4` (2346679), `w16-sim-v2` (52835e2) and `w16-lower-v2` (193ec82) on
2026-12-18. It is designed in map §3,
and slice B11 is last (e). No dry run was possible, and no spec-cli was built for it.
