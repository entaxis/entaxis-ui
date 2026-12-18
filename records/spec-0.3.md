# spec 0.3 and spec-model/2: what entaxis-ui reads of spec

Inventory for the move to entaxis:systems/2 (systems/N) and its spec profile `spec 0.3`. Every
item below reads or writes spec today, at the pin d0572a4 (spec main). Each item says:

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

What the branches hold: `spec_model::v2` (types, JSON, canonical text, digest, `embed` from
`spec-model/1` and `project` back) on `w14-model-embed`; the systems/N lexer, parser,
formatter, highlighter and the language-line dispatch on `w14-syntax-n`. There `spec check`
refuses a `spec 0.3` or `systems 2` file with `unsupported-construct` at its first item
(`crates/check/src/unit.rs`, `systems_file`). Nothing produces a `spec-model/2` model from
source yet, and no branch builds the protocol that carries it or `spec upgrade`.

## Deliveries, in org's order

| Id | Delivery | Slice | On the branches |
|---|---|---|---|
| a | `spec-model/2` JSON Schema | A4 | no: `crates/protocol/schemas/` holds `1` and `2` on all three branches. map §1.2 and §2.7 name it `schemas/3` and `spec-plugin/3`. Org's order names it `schemas/4` and `plugin/4`. |
| a′ | `spec model --v2` of a 0.1 file | A4 | no; `v2::embed` exists as a library function (3d87b31) |
| b | `spec model` of a `spec 0.3` file as `spec-model/2` | B2 | no; the checker branch `w16-check-n` comes later |
| c | `spec sim` on `spec-model/2` | A5 | no |
| d | writer and reader requests carrying `spec-model/2` | A4 + B2 | no |
| e | `spec upgrade` 0.1 to 0.3 | B11 | no: designed in map §3, waits on B2 to B10 and every gap G1 to G23 (map §5.2 B11) |
| — | `spec build --model` of a `spec-model/2` model to the Go service | A6, map §1.6, §1.9 | no; not in org's list a to e |

## Items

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
  - G9: duration literals `0ms` (`http.spec:106-107`) and `120ms` (`theme.spec:738`).
    Slice B7.
  - B4: a field that holds an instance of a declared record (`Page.entry : Component`, and most
    IR records, which refer to each other by instance name). `embed` refuses it with B4
    (contracts v2, refusals).
  - G8: the surface of instances (174 instance lines: themes, kit defaults). Slice B10.
  - B2: forms `embed` cannot keep apart, such as `not a or b` and a machine of one state
    (contracts v2, refusal B2). Not counted yet; the probe of §2 lists them.
- **(c)** Whether IR records stay instances that refer to each other by name. `spec 0.3` has
  struct literals (def §4, §5.1), and instances keep `spec-model/1`'s `Instance` (contracts v2,
  choice 2). That is an IR design decision for this repository. Spec does not make it.

### 2. `console/`: package `ui::console`

`console.spec` (route plans and uses), `page.spec`, and the manifest `console/.spec`
(`Project entaxis-ui-console`, sources `../.model`, `.`, `../writers/fixtures/kit`,
`../writers/fixtures/console`). Installed by `spec install console`.

- **(a)** Moves by `spec upgrade` (e).
- **(b)** G9: `refresh = 2s` (`console.spec:29`) and `timeout = 10s` (`:41`), slice B7. G14:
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
- **(b)** G9: `effort : Duration = 0ms` (`console-kinds/kinds.spec:35`), `shelfLife = 0s`/`336h`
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
  - Transitions: `spec-model/2` holds no transition list. The state graph that `service.rs:69`
    and `ui-model` present can only be read back from `Require` and `Outcome` conditions, whose
    state test is `embed`'s own choice ("design §4.1 and def §6.3 give no shape for the state
    test", contracts v2, choices of A3, 3).
  - `spec-document`: map §1 covers 15 crates. `crates/document` came to main after the map's
    base 45cb08e and has no entry, so how `expand` reads `spec-model/2` is not designed.
  - Protocol: until /4, a `/2` writer gets `project(M2)` only inside `embed`'s image (map
    §2.7). The IR's G4, G7, G9 and B4 forms lie outside it, so ui-web must speak /4 (a, d).
- **(c)** None beyond the gaps.

### 7. The service view: `writers/ui-model`

Reads the application's model (`todo-docker`, `console-kinds`): every type but closed sets, its
machine, fields (`scope`, `derived`, `default`), signature events (`params`, `results`,
`refuses` and the members of that closed set), instances, `collection`
(`ui-model/src/lib.rs:200-303`).

- **(a)** `ServiceType` comes from `System`: `params`/`state`/`lets` give the fields,
  `operations` the events (queries as `kind: query`), `lifecycle` the state field.
- **(b)** Transitions, as item 6. The trace changes (map §2.5, G20, slice A5/B2): `ambiguous`
  goes, `refusal` stands on every refusal, and `unknown` and `open` are added. The IR's
  `StepOutcome` (`.model/service.spec:229`, with `Ambiguous`) and `TraceLine`'s check
  `present(refusal) implies outcome == Moved` (`:255`) contradict that.
- **(c)** The Go service's routes and bodies, as item 2.

### 8. Plugin protocol: `writers/spec-ui`

`PROTOCOL = Version::V2` (`spec-ui/src/lib.rs:28`). Protocol types used:

- spec-ui: `Request::from_json_as`, `WriterRequest`/`WriterAnswer`, `ReaderRequest`/`ReaderAnswer`,
  `CheckAnswer`, `Diagnostic`, `ProtocolError`, `to_json`;
- ui-reader: `CoverageEntry`, `Location`, `Provenance`, `RefusalClass`, `Severity`;
- ui-web: `File`, `Span`, `path_problem`.

Declared with `protocol = 2` in the `demo:todo:build` manifest (`Taskfile.yml:412-417`), in
README step 3, and in entaxis-studio's `ui/.spec`.

- **(a)** The model/2 protocol becomes `Version::CURRENT` at the switch (map §2.7, B12). The
  plugin declarations name its number.
- **(b)** Not built (a, d). Its number differs: map §2.7 says `/3`, org says `/4`.
- **(c)** Whether `ProtocolError`, provenance and coverage keep their Rust shape. map §2.7 says
  they keep their JSON shape.

### 9. spec commands run by the Taskfile and the docs

| Command | Where | Change | Waits on |
|---|---|---|---|
| `cargo install --git … --rev <pin> spec-cli` | `Taskfile.yml:344-357` (`spec-cli`) | follows the one pin in `writers/Cargo.lock` | — |
| `spec model <file>` | `Taskfile.yml:367`, `:419` | gives `spec-model/2` for a `spec 0.3` file | b |
| `spec build --model … --target go --entry service` | `Taskfile.yml:368`, `:420` | the `spec-model/2` lowering and Go service | A6 |
| `spec install console` | `Taskfile.yml:409`, README | manifest as `spec 0.3` | B10 (G8), e |
| manifest written by `printf` (`Dependency`, `Project`, `Build`, `Plugin protocol = 2`) | `Taskfile.yml:412-417` | `spec 0.3` surface, protocol /4 | B10, d |
| `spec build <dir> --target ui-web` | `Taskfile.yml:418`, README | model/2 to the writer | d |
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
| A4 / d | the model/2 protocol (/3 in map §2.7, /4 in org's order) and its schema; `spec model --v2` |
| B2 | `spec model` of `spec 0.3`; G14 `use a::{B, C}`; G20 the trace keys; forms `embed` refuses with B2 |
| B4 | a field holding an instance of a declared record: the whole IR |
| B7 | G9 duration literals (`.model`, `console`, fixtures) |
| B10 | G4 `check` clauses (384 lines of `.model`, ui-web's decoders and keys); G7 generics; G8 the surface of instances, `impl` and the manifest |
| B11 / e | `spec upgrade` |
| B12 | G21 readers of `/1` and `/2` after the switch |
| not planned | `spec-document` on `spec-model/2`; the transition graph of a system in `spec-model/2`; routes and bodies of the Go service |
