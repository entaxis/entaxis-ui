# Values of a model in an authored page

Design of how an authored page (JSX read into the IR, rendered by `ui-web`) shows values of the
model it is built from: records, their fields, derived fields and answers, resolved when the page
is built and written into the one static file. No code existed for it when it was written. The
record is written for the owner and for the sessions that maintain this repository and spec.

The owner chose A of §6 on 2026-12-22 (org adr-0235): the `spec` that checks a unit evaluates the
values, and the writer's request carries them. Part 1 of §3 is built and the same whoever
evaluates. The two argument forms of §2.2 for stored values and the refusals of §4.2 that need no
evaluator are `records/console-design.md` D170. A page over the draft `spec-plugin/4` shows what the
systems of a unit in spec 0.3 compute (D214, §9.4). A derived field over `/3` and an answer are refused
by name. `task writers:values` holds the pages to what spec prints (D202). The digest as a value a page shows
(§5.4) is D171; the digest in the head of every page (§4.1) is not built. A link in authored JSX
(§5.1) is D172. The filter control and the dependency graph (§5.2, §5.3) are not built. §9 holds
what spec sends and what the writer builds with it.

How to read it:

- Read for it: this repository at `ada7f77`; spec at main `32f39e8a` (the writers pin `d458bb2`,
  `writers/Cargo.toml:16-19`); the gap log of entaxis-org as it stood on 2026-12-19. A path
  without a prefix is this repository's; a path after "spec" is spec's at `32f39e8a`.
- A statement with a place was read at that place. *Reading* marks an inference from what was
  read, *Judgement* an assessment, *Proposed* a form this record puts forward. All three are the
  author's, an agent of entaxis-org. Nothing was built or run for this record.
- Decisions that bound it: a front end is authored UI and no writer holds a screen's structure
  (org adr-0036); every page is written with entaxis-ui and rendered by ui-web (adr-0069); a page
  opened from a file has no API (adr-0070); verification tools are spec commands and the page
  writer is this repository's (adr-0019, adr-0020); a published protocol version never changes
  and a plugin names the version it speaks (adr-0031, adr-0037); a spec has no function bodies
  (adr-0039); no workaround, the cleanest correct variant (adr-0010, adr-0015); repositories
  depend on each other by git revision (adr-0023).

## 1. The requirement

The first consumer is a page over a model of governance records (gaps, milestones, decisions):
figures, tables with chosen columns and ranked lists computed from the records, as one file
opened from disk. No page of the new line can be that today:

- An authored page takes build-time data only as plain values typed into the page's arguments
  (Text, Natural, Bool) or as the service view (`.model/page.spec:16-21`;
  `writers/ui-web/src/compile.rs:532-540, 593-600`). A parameter of a record type is refused:
  "an entry's parameter takes a plain value (Text, Natural, Bool) from the page's arguments, or
  the service view for a ui::Service" (`compile.rs:595-597`).
- Records reach an authored page only through a live `Query` (`.model/ir.spec:604-616`): the
  service view holds types and no instance (`ServiceType` and `Service`,
  `.model/service.spec:152, 197`). A single file with live bindings is refused
  (`writers/ui-web/src/lib.rs:642-655`; D104, `records/console-design.md:1242`).
- The only page built from a model's records is a lowered document: one table per type with
  every field as a column (D70, D82, `records/console-design.md:1160, 1194`). A table of a type
  with a derived field is refused whole, since "a derived field, whose value only an executor
  computes" has no text form (spec `docs/library.md:498-501`).

The 0.6.x line can: such a page is built inside one engine, where queries select the facts,
functions build a tree of `PageNode`s (`0-spec/entaxis-ui/page.spec:5`), `DocumentPage` renders it
(`2-web/entaxis-ui-document.spec:93`) and a task compares a fresh render with the tracked file
(the consumer's side of this was read in its repository and is not cited here). That engine is
stopped (org adr-0001, adr-0075), and its shape does not carry over: functions that build a page
tree are a writer holding a screen's structure (adr-0036) and function bodies in a spec
(adr-0039).

The requirement, each part with what a test observes:

| | Requirement | Test observes |
|---|---|---|
| R1 | An authored page declares in its own source which values of the model it shows: typed entry parameters and field paths from them. No value is typed by hand and no program stands between the model and the page. | The fixture's JSX and page record hold no figure of the fixture's records. |
| R2 | The build resolves every such value and writes it as production HTML. The page has no live binding. | `output = single-file` accepts the page; the golden file holds the values; they show with scripting off. |
| R3 | A value the model cannot give fails the build with one error that names the page, the path and the instance and field. Nothing is written. | One negative fixture each for an unknown value, an evaluation that stops and a query that does not answer (§4.2). |
| R4 | The page says which state of the model it shows: the model's digest. A check tells a stale file. | The digest in the page equals the one `spec check --json --phase build` prints for the fixture (D202); a changed record changes it; the freshness check of §4.1 fails on an edited file. |
| R5 | Every value in the page is the value `spec` gives for the same model. The page computes none by rules of its own. | The fixture's values equal the state `spec sim --step --initial` prints for the unit. |
| R6 | The structure stays authored: the writer adds no element the JSX does not hold, and a list shows in the order its value has. The page does not sort, filter or count a subset. | The golden's elements map one to one to the JSX; a ranked list is in the order of the value. |

The closing test of `entaxis-ui-page-from-evaluated-values` in entaxis-org's log reads: "A
fixture page whose source repeats over the instances of a record type of the build's model shows
a field of each and a count over them, and the single-file output accepts it". *Judgement:* it is
not enough. It holds R1 and R2 for stored fields and nothing else:

- "A field of each" is met by a stored field, and "a count over them" by the page's own
  `count(path)`, which ui-web folds itself (D140, `records/console-design.md:1331`). The test
  passes with no evaluated value, though the gap is about evaluated values.
- It has no negative case (R3), no digest (R4), no comparison with what spec prints (R5) and no
  ordered list (R6).

*Proposed* closing test, for entaxis-org to record: a synthetic fixture unit with a stored
field, a derived field that reads other records through references and, once the language has
them, an answer that is a list of records. Its page shows a figure, a table with chosen columns
and a ranked list. The tests are those of the table above.

## 2. The shapes

### 2.1 What exists

| | Fact | Place |
|---|---|---|
| E1 | A page is built by `spec read jsx … --with …` into units, then `spec build --target ui-web` of a Build whose sources hold them. | `records/console-design.md:563-567` |
| E2 | The reader types a parameter of any type of the `--with` model and every field path from it, "each further segment a field of the type reached". A derived field is a field. A signature, an event or a query, is refused in a path. | `writers/ui-reader/src/resolve.rs:10-11, 27-31, 644-711` |
| E3 | The writer binds an entry parameter of type `ui::Service` from the request's model with no argument; "No unit holds a `Service` instance, so nothing can drift from the model". | `writers/ui-web/src/compile.rs:532-540`; `lib.rs:407-416`; `records/console-design.md:486` |
| E4 | The writer has build-time values (`PVal`: text, natural, decimal, duration, Boolean, member, list, record) and expands a production Repeat and Choose when the page is built. | `writers/ui-web/src/expr.rs:111-121`; `records/console-design.md:519` |
| E5 | The writer evaluates binding expressions itself: a path, literals, comparisons, `and`, `or`, `not`, `count(path)`. Every other form is refused, "so nothing is evaluated that the runtime would evaluate differently". | `writers/ui-web/src/expr.rs:1-15` |
| E6 | The writer reads `options`, `routes`, `resources` and `model` of its request and not `digest`. | `writers/ui-web/src/lib.rs:313-325` |
| E7 | The writers link spec-model, spec-protocol and spec-document, and spec-check in tests, at one pinned revision. The plugin speaks `spec-plugin/3` alone. | `writers/Cargo.toml:16-19`; `writers/spec-ui/src/lib.rs:39` |
| E8 | A writer's request of `/3` is `{protocol, contribution, plugin, options, model, digest, schemas, resources, routes?}`. It names no revision of spec. | spec `docs/plugins.md:323-325`; `crates/protocol/src/lib.rs:597` |
| E9 | The model holds an instance's declared values and a derived field as its expression. | spec `docs/contracts.md:32, 43-44` |
| E10 | spec-model reads a stored field of an instance, one that "never changes in a run": "the value assigned to the instance, else `g`'s default". The function is in the crate the writers link, at their pin too. | spec `docs/contracts.md:3227`; `crates/model/src/builtin.rs:448` (`:310` at `d458bb2`) |
| E11 | `spec sim <unit> --step --initial` prints every instance with every field, "a derived field with its value then, each value in the model's encoding", `null` for an unknown one. In Rust it is `spec_sim::State` of `Sim::snapshot`. | spec `docs/contracts.md:3850-3856`; `crates/sim/src/state.rs:17-20, 134` |
| E12 | A query is asked by a step that names it. Its answer is in the trace line as canonical text, in Rust `BTreeMap<String, String>`. No command evaluates a named query over a unit and prints values. | spec `docs/contracts.md:3830, 3528-3534`; `crates/model/src/scenario.rs:621`; `crates/cli/src/lib.rs:73-118` |
| E13 | `spec-plugin/3` is published: "A published version never changes". "A change a reader of `spec-plugin/3` cannot read is `spec-plugin/4`." | spec `docs/plugins.md:355-357` |
| E14 | `spec-plugin/4` is "a draft, not published", carries `spec-model/2`, is spoken to writers only, "may change until the switch", and has "no binary file, resource or route table yet". | spec `docs/plugins.md:749, 755-763, 796, 813` |
| E15 | spec-sim depends on spec-model, spec-pattern, spec-lower, cir, cir-run and cir-traits. "A repository outside spec depends on `spec-model` … and `spec-protocol` … only". spec-build links spec-sim already. | spec `crates/sim/Cargo.toml:10-15`; `docs/plugins.md:509-512`; `crates/build/Cargo.toml:15` |
| E16 | `Model::digest()` covers types, instances, obligations and library digests, not sources and spans. A resource's bytes are no part of it. | spec `docs/contracts.md:167-170`; `crates/model/src/model.rs:102-118`; `docs/plugins.md:551-552` |
| E17 | A build takes another build's output in two forms: `Build.routesOf` (built) and `ProgramOf`, a program as a resource of another build (design, not built). | spec `docs/manifest.md:310-323` |

### 2.2 The binding form, the same in every shape

*Judgement:* how a page names a value should not depend on who evaluates it, so the form below
is one form and the shapes of §2.3 to §2.5 differ only in where its values come from.

*Proposed:* a page names values as it names the service view today, by typed entry parameters
and field paths. The JSX needs no new syntax: E2 reads all of it today. New are two ways a page
gives an entry parameter its value, both members of `ArgumentForm` (`.model/ir.spec:423-438`):

- `Record`: the parameter is of a record type `T` and the argument names one instance of `T`.
- `Instances`: the parameter is of type `List<T>` and takes every instance of exactly `T`, in
  the model's order, as a lowered table does (spec `docs/library.md:473`).

The value bound is the instance with every field: a stored field as E10 reads it, a derived
field and an answer as spec evaluates them. A path through a reference reads the named
instance's own fields. The text and the bindings the reader writes are today's: a run of form
Binding with the path as its expression, a Repeat with its collection, item and key
(`.model/ir.spec:509-516, 583-588, 646-650`). No Body form is added.

A synthetic model and its page:

```spec
package gov

type Gap {
    id : Text
    title : Text
    status : Open | Resolved = Open
    needs : List<Gap> = []
    derived ready : Bool = status == Open and (all n in needs : n.status == Resolved)
}

type Milestone {
    id : Text
    title : Text
    needs : List<Gap> = []
    derived open : Natural = count(needs.status, Open)
}

type Board {
    # The ranked list. Its expression needs forms the language lacks today (§3); the
    # page binds it as any list.
    derived next : List<Gap> = …
}
```

```jsx
---
summary: Milestones with their open gaps, every gap, and what to solve first.
args:
  board: gov::Board
  milestones: List<gov::Milestone>
  gaps: List<gov::Gap>
---
<Stack id="page">
  <Each of={milestones} as="m">
    <StatTile id="milestone" key={m.id}>
      <Label id="name">{m.title}</Label>
      <Paragraph id="open">{m.open} of {count(m.needs)} open</Paragraph>
    </StatTile>
  </Each>
  <DataTable id="gaps">
    <TableCaption id="caption">Gaps</TableCaption>
    <TableRow id="head">
      <TableHeader id="title">Gap</TableHeader>
      <TableHeader id="status">Status</TableHeader>
      <TableHeader id="ready">Ready</TableHeader>
    </TableRow>
    <Each of={gaps} as="g">
      <TableRow id="gap" key={g.id}>
        <TableCell id="title">{g.title}</TableCell>
        <TableCell id="status">{g.status}</TableCell>
        <TableCell id="ready">{g.ready}</TableCell>
      </TableRow>
    </Each>
  </DataTable>
  <RankedBars id="next" label="What to solve first">
    <Each of={board.next} as="g">
      <RankedBar id="g" key={g.id} value={count(g.needs)}>{g.title}</RankedBar>
    </Each>
  </RankedBars>
</Stack>
```

```spec
boardPage : Page {
    file = "index.html"
    title = "Gaps and roadmap"
    entry = boardScreen
    arguments = [boardPage_board, boardPage_milestones, boardPage_gaps]
}

boardPage_board : Argument {
    parameter = "board"
    form = Record
    record = "board"
}

boardPage_milestones : Argument {
    parameter = "milestones"
    form = Instances
}

boardPage_gaps : Argument {
    parameter = "gaps"
    form = Instances
}
```

- The figure is `{m.open}`, a derived field. The table chooses its columns by naming them. The
  ranked list is `board.next` in the order spec gives it.
- The components are the kit's as they are (`kit/StatTile.jsx`, `kit/DataTable.jsx`,
  `kit/RankedBars.jsx`), and the page record is written as a fixture's is
  (`writers/fixtures/jsx/report/page.spec:13-24`).
- `record` is a text: spec 0.1 has no type for a reference to an instance of any type, so the
  writer holds the name to an instance of the parameter's type and refuses it by name, as it
  holds today the open rule that each argument is of its parameter's type
  (`.model/page.spec:47-49`).
- *Reading:* a page cannot ask a query in this form. The reader refuses a signature in a path
  (E2) and a function call in an expression (`writers/jsx-syntax/src/expr.rs:507`). A value per
  argument is written as a derived field of one declared record per argument value, such as one
  board per goal.

### 2.3 S1: the writer evaluates

ui-web links spec's interpreter and evaluates the request's model itself.

- **Who evaluates.** `spec_sim::Sim` of the revision the writers pin: `Sim::new`, `snapshot`,
  `query_with` (spec `crates/sim/src/lib.rs:307, 512`; `state.rs:134`), in the writer's process,
  for the instances the page reads.
- **The page writes** the form of §2.2. A query with arguments from the page could be added
  later, since the writer can ask while it compiles.
- **spec changes.** No command and no protocol version. `docs/plugins.md:509-512` gains
  spec-sim as a crate a repository outside spec may link, and spec keeps its API for that
  caller. An answer has to come as values: `TraceLine.answer` is text (E12).
- **entaxis-ui changes.** `writers/Cargo.toml` and `writers/ui-web/Cargo.toml`: spec-sim and,
  through it, spec-pattern, spec-lower, cir, cir-run and cir-traits (E15), six crates the lock
  does not hold; spec-syntax, which the lock holds for the tests' spec-check, becomes part of
  the plugin (spec `crates/lower/Cargo.toml:11`). A new module of ui-web from the model to
  build-time values, with the refusals of §4.2. `compile.rs:585-626` (the two argument forms),
  `expr.rs:111-121` (a record that is an instance). `.model/ir.spec:423-438` and
  `.model/page.spec:16-21, 44-49`. A fixture under `writers/fixtures/jsx/`, its golden, a test
  in `writers/ui-web/tests/` and a browser expectation. `records/ir-mapping.md`.
- **A second consumer.** Every page ui-web writes gets it: a board of an organization's
  records, a page of the website. entaxis-studio gets nothing: it takes its data from spec
  commands and its screens are live. No other writer gets it, and a lowered table still has no
  text for a derived field (spec-document "depends on `spec-model` alone", spec
  `docs/library.md:457`).
- **Cost to keep.** One interpreter at two revisions. The `spec` that checks the unit and the
  interpreter in spec-ui are built from different revisions wherever a project installs them
  apart; this repository's gate builds both from one (`Taskfile.yml:348-349`). A `/3` request
  names no revision of spec (E8), so the writer cannot tell. *Judgement:* R5 then holds by
  discipline, and a page can show a value that `spec sim` on the same machine prints
  differently, with no error. Besides: six more crates by revision, three of cir among them,
  beside the cir revision the layout tools pin (`Layout.yml:9`).
- **Cannot be done.** A model that calls a library other than std: the request carries the
  library's name and digest (spec `docs/contracts.md:27`), not its module, which the
  interpreter needs (`crates/sim/src/lib.rs:265`). Values for any other writer.

### 2.4 S2: spec evaluates, the request carries the values

`spec build` evaluates the build's model and the writer's request carries the result.

- **Who evaluates.** spec's interpreter in the `spec` that checked the unit. spec-build links
  it already (E15).
- **The page writes** the form of §2.2. Not a query with arguments from the page: spec cannot
  know them before the writer runs, and the protocol is one request and one answer (spec
  `docs/plugins.md:309-310`).
- **spec changes.** `WriterRequest` gains the evaluated state, the document of E11, and later
  the answers (`crates/protocol/src/lib.rs:597`, the schemas under `crates/protocol/schemas/`,
  `docs/plugins.md` §6.2 or §6.7). `crates/build/src/plugin.rs:512-533` fills it. A value's JSON
  form exists: the model's tagged `Value` (`docs/contracts.md:55-57`), which the writers read
  already (`writers/ui-web/src/model.rs:7`). Which version carries it is open: not
  `/3` (E13), so the draft `/4` or a version after it. One field was added to `/2` after it was
  published, optional and left out when empty (`docs/plugins.md:446-448`); *Judgement:* org
  adr-0031 rules that out here.
- **entaxis-ui changes.** `writers/spec-ui/src/lib.rs:39` and every plugin declaration name the
  new version (as D162 did, `records/console-design.md:1360`). `writers/ui-web/src/lib.rs:313-325`
  reads the field. The binding work is S1's without the interpreter. If the version is `/4`,
  ui-web, ui-model and ui-reader read `spec-model/2` first, and `/4` first carries resources,
  the route table and binary files, which pages need today (E14; D160, D161, D165).
- **A second consumer.** Every writer of that version, in this repository and outside it, and
  spec-document, whose refusal of a derived field could end. entaxis-studio gets nothing new:
  `spec sim --step --initial` prints the same state today.
- **Cost to keep.** A field of a protocol version and its schema. Every plugin that wants
  values names that version (org adr-0037). The request grows by every evaluated instance, the
  IR's own among them, unless the build names the types.
- **Cannot be done.** A query whose arguments come from the page. Evaluation of only what the
  page reads. Anything on `/3`.

### 2.5 S3: spec evaluates, the values are a file the build names

Two variants were looked at. Only the second is a shape.

- **A file a command writes before the build**, declared as a `Product` resource, whose bytes a
  `/3` request carries already (spec `docs/plugins.md:540-552`). *Judgement:* not a shape of its
  own and not offered. It is S2 with the carrying step moved into a task: a copy of the values
  lies between two commands, and nothing holds it to the model, since the document of E11
  names no digest (spec `docs/contracts.md:3850`). That is a stand-in (org adr-0010).
- **A document `spec build` makes inside one build**, which the manifest names as it names
  `routesOf`: the page's build says which build's evaluated state it takes, and the request
  carries it as the bytes of a resource. *Judgement:* a shape of its own in its carrier and its
  cost, S2 in its evaluator.

For the second variant:

- **Who evaluates.** As S2.
- **The page writes** the form of §2.2, with S2's limit on queries.
- **spec changes.** A library type beside `ProgramOf` and a resource whose bytes a build makes
  (`docs/manifest.md:317-323`, `docs/resources.md:83`: design, not built), their checks, the
  order of the builds in `crates/build`, and a committed schema of the state document, which
  `crates/protocol/schemas/3/` does not hold. No protocol version: a `/3` request stays as
  published.
- **entaxis-ui changes.** The writer finds the resource among `Options.resources`
  (`writers/ui-web/src/lib.rs:257`), reads the document and binds as in S2. No version change.
- **A second consumer.** Any writer of `/3` and any tool that reads the file.
- **Cost to keep.** A document format with a version of its own, outside the protocol. A
  declared edge between builds in every project that wants values.
- **Cannot be done.** As S2. *Reading:* nor values of a build of another unit, if the rule of
  `ProgramOf` is kept (`foreign-program`, spec `docs/manifest.md:407`).

### 2.6 Side by side

| | S1 writer evaluates | S2 values in the request | S3 values as a built resource |
|---|---|---|---|
| Evaluator | spec-sim at the writers' pin | the `spec` that checked the unit | the `spec` that checked the unit |
| R5 holds by | discipline: two revisions | construction | construction |
| Protocol | `/3` as it is | a version not yet published | `/3` as it is |
| spec builds | an API promise, answers as values | a request field, its schema, the fill | library types, checks, build order, a schema |
| Other writers | no | yes | yes |
| Libraries other than std | no | yes: `spec build` takes their modules (spec `crates/cli/src/build.rs:71`) | as S2 |
| Query with page arguments | possible later | no | no |
| Evaluates | what the page reads | what the build names | what the build names |

Not shapes: evaluated values written into the model's own `Instance.values` would change what a
published model form means, its declared values and the digest over them. A page that counts,
filters or sorts by its own expressions is logic in the page or the writer (org adr-0019,
adr-0036).

### 2.7 Alternatives that need a running process

Out of scope: the owner asked for a page that comes with a repository as a file. Two other ways
exist and both need a process at view time. A served model with a live page: the unit declares
an `Api` and a route table, the page reads the `list` and `ask` routes through `Query` (spec
`docs/routes.md:256, 261`) and is written as a site that the service serves at `/` (D104); it
needs a deployment that runs while the page is read. A screen in entaxis-studio: it needs the
field values of record instances in studio's data and a new part under its routes. Both need the
language forms of §3 for every computed value.

## 3. What the language lacks, and what works without it

The evaluator is spec's in every shape, so each shape needs the same forms for the same value.
The gap ids are those of entaxis-org's log.

| Value on the page | Needs | Gap id |
|---|---|---|
| A stored field of a record; a path through a reference; every record of a type in the model's order; the number of items of a list | nothing, and no evaluator: E10 | none |
| A derived field over one record and the records it names (`ready`, `open` of §2.2) | nothing in the language; an evaluated state (E11) | none |
| A figure computed over all records of a type, or a list chosen from them | the records of a type outside a check: "only a check holds it, and no executor evaluates a check" (spec `docs/contracts.md:3230`) | `spec-all-instances-of-a-type`, `spec-queries` |
| What a record reaches in any number of steps | a closure over a field of references (spec `docs/functions.md:82-84`) | `spec-closure-over-instances` |
| A count or a list of the items a predicate holds for | "A list computed item by item" (spec `docs/functions.md:75-78`) | none found |
| A ranked list | an order (spec `docs/functions.md:79-81`), over an ordered closed set too (spec `docs/library.md:328-331`) | none found |
| A value chosen by a condition | a conditional value in a derived field (spec `docs/functions.md:69-71`) | none found |
| The distinct items of several lists | a union: the table of built-ins has `unique(l)`, a Boolean, and `append(l, x)`, and none (spec `docs/contracts.md:589-660`) | none found |
| An answer of a query | the answer as a model value: it is text today (E12) | `spec-answers-as-json` |

- "None found" is a search of the log's gap titles on 2026-12-19; entaxis-org records them.
- The log gives `entaxis-ui-page-from-evaluated-values` the need `spec-answers-as-json`.
  *Reading:* that holds for answers alone. Stored and derived fields need no answer: the state
  holds them as values (E11). In S1 the need is the same, as a Rust value (E12).
- Not read to the end: in which line of the language (spec 0.1, `systems 2`, `spec 0.3`) the
  missing forms land. spec 0.3's closures are "design, not built" (spec
  `docs/profile-spec.md:3, 73-75`), and a unit cannot hold files of both lines
  (`spec-mixed-version-unit`).

So the parts of the first consumer's page split three ways:

1. **With no evaluator and no change in spec:** tables with chosen columns of stored fields,
   values read through references, the total of a list, the digest (§5.4). The log's closing
   test is met by this part alone.
2. **With an evaluated state (S1, S2 or S3) and today's language:** a derived value per record
   over the records it names, such as the open gaps a milestone needs.
3. **Only with the forms above:** every figure over all records, every ranked list, every
   reach. No shape shortens this part.

## 4. Freshness and refusal

### 4.1 A stale page

- The page carries the digest of the model it was built from, `WriterRequest.digest` (E8, E16):
  as a value the page shows (§5.4) and, *Proposed*, in the head of every page the writer writes.
- Two checks, of different strength. The digest in the tracked file against
  the one `spec check --json --phase build` prints (D202) tells that the records moved
  since the build, without a writer. A fresh build compared byte for byte with the tracked file
  tells everything else too: the writer, the kit, the theme, the evaluator. It needs a build
  that gives the same bytes for the same request, and a command that compares, which spec does
  not have: `spec-generated-fresh` in the log.
- The digest does not cover the interpreter's revision (E16). In S2 and S3 that is the `spec`
  that built the page. In S1 it is the pin of spec-ui, which only the byte comparison sees.

### 4.2 A value the model cannot give

*Proposed*, the same in every shape. The writer refuses the page with one error diagnostic,
`ui-web-invalid`, and writes nothing, as for every refusal (`writers/ui-web/src/lib.rs:9-11`).
The message names the page, the path as the JSX writes it, the instance and the field.

| Case | Source | Refusal says |
|---|---|---|
| The path names no field, or an event | the reader, at the JSX position (E2) | as today |
| The argument names no instance, or one of another type | the writer | the argument, the name, the type |
| The value is unknown: `null` in the state | spec `docs/contracts.md:3856` | "unknown in the model's initial state" |
| The evaluation stops with a run error | spec's named error | the error as spec writes it |
| A query is `refused`, `ambiguous` or `unknown` | spec `docs/contracts.md:3534-3535` | the outcome and the refusal's member |
| A list holds an unknown item | the list is unknown whole (spec `docs/contracts.md:3223, 3227`) | as the third row |

- An absent `Option` is a known value and shows nothing, as a lowered table writes it (spec
  `docs/library.md:446-449`). `Page.unknownText` (`.model/page.spec:29`) stays the text of live
  values alone.
- Only a value the page reads refuses the page. What spec does in S2 and S3 with a stopped
  evaluation of a value no page reads, fail the build or carry the error by field, is spec's.

## 5. Four smaller things the first consumer needs

Each is an item for entaxis-org to record, with its place and a closing test. None is designed
here.

1. **A link in authored JSX.** The slice refuses `Link` as "the portable kind"
   (`writers/jsx-syntax/src/slice.rs:265-273`). The IR has the kind and its destinations, whose
   addresses are text runs, literal or bound (`.model/ir.spec:132, 388-392`), and a lowered
   document writes links (`writers/ui-web/src/lowering.rs:23-26`; D108,
   `records/console-design.md:1250`). *Closing test:* a fixture JSX with a Link to an anchor, to
   a page of the site, to a shipped file and to an https address reads into units whose
   destinations check; the golden holds each address; an address of another scheme is refused by
   name. An external address composed with a field of a record is not built until the form in
   which a value enters an external address is decided (D172).
2. **A filter control.** The kit has no component that filters or sorts rows (`kit/`). Tabs are
   native radio groups in the style sheet and switch one dimension with no script
   (`writers/ui-web/runtime/app.css:864-866`). A combination needs state in the runtime
   (`writers/ui-web/runtime/app.js`). Not read to the end: whether a control with state local to
   the page counts among the live bindings a single file refuses
   (`writers/ui-web/src/lib.rs:642`). *Closing test:* a single-file fixture with a table whose
   rows carry two attributes and one control per attribute; the browser expectation chooses a
   value of each and reads only the rows that have both; with scripting off every row shows.
3. **A dependency graph beside the state-machine graph.** A Graph draws a `ui::StateGraph`
   alone: an edge must hold transitions (`.model/graph.spec:44`), and the layout places nodes
   row by row in at most four columns (`writers/layout/src/diagram.rs:22-24, 63, 1072`). A graph
   known when the page is built is placed by the writer through ui-layout
   (`writers/ui-web/src/lib.rs:58-65`; `diagram.rs:5-6`), and a graph of a model's values is
   such a graph; the wasm module of org adr-0068 is for a graph known at run time alone, which
   a single file refuses (D165, `records/console-design.md:1368`). Needed: a graph of nodes with
   a kind and edges without transitions, a layered layout in `writers/layout` (in Spec since
   2026-12-24, [kit-gaps.md](kit-gaps.md) section 4), which cir reads
   whole (`Layout.yml:28-30`), a kit component and its drawing. *Closing test:* a fixture page
   binds a graph of records and their references; the golden holds every node once and every
   edge from its source to its target, no two node boxes meet, and every edge points the same
   way across the layers; `task layout:cir` reads every new function; the single-file output
   accepts the page.
4. **The build's digest as a page value.** E6. Place: `writers/ui-web/src/lib.rs:313-325` and a
   type-directed entry parameter as `ui::Service` is (`compile.rs:532-540`;
   `.model/page.spec`). *Closing test:* a fixture page shows `sha256:` and 64 hex digits equal
   to the one spec prints for its unit in the phase `build` (D202); changing a record's value
   changes it; reformatting the source does not.

## 6. Options for the owner

Each is the author's statement of what it does and costs, from the places of §2.

- **A. spec evaluates; the writer's request carries the values (S2).** One evaluator, the
  `spec` that checked the unit; every writer gets the values. Costs: a field in a protocol
  version that is not published yet, and this repository's writers moved to that version,
  which, if it is `/4`, means `spec-model/2` in the writers and resources, routes and binary
  files in `/4` first; work in spec and here; a page cannot ask a query with its own arguments.
- **B. The writer links spec's interpreter (S1).** Needs no protocol version and can be built
  on `/3`. Costs: the values come from the interpreter of the writers' pin, not from the `spec`
  that checked the unit, and nothing tells the two apart, so a page can differ from spec with
  no error; six more crates by revision in the writers; an API spec keeps for an outside
  caller; no model with a library other than std; no other writer gets values.
- **C. spec evaluates; the values are a resource `spec build` makes (S3).** One evaluator, no
  protocol version. Costs: library types and build machinery in spec whose nearest kin is
  design, not built; a document format with a version of its own; a declared edge between
  builds in every project.
- **D. Not now.** Nothing is built. The lowered document stays the only page of the new line
  built from records, and the first consumer's page stays on the stopped engine or stays a
  listing.

A second question, whatever the letter: **whether part 1 of §3 is built first** (stored fields,
references, totals and the digest, in this repository alone, on `/3`, with spec-model's own
reading of a field). It costs a first page with no computed figure and no ranking. It is the
same binding in every shape, so no later letter undoes it.

**Recommendation** (*Judgement*): A, with part 1 of §3 first, because then the `spec` that
checks a unit is the only evaluator of its values, a page cannot show a value spec would print
differently, and every writer gets the values instead of ui-web alone.

## 7. Not decided by this record

| Open | Who decides |
|---|---|
| The letter of §6 and its second question | decided: A, and part 1 first (org adr-0235) |
| Whether this work is inside the focus rule (org adr-0080) | the owner; entaxis-org holds the question |
| Which protocol version carries the values, and which instances a build evaluates | the draft `/4` (§9.2); the instances are proposed there, entaxis-spec designs |
| The surface form for the records of a type outside a check | the owner; entaxis-org has put the question |
| The other forms of §3 and the line of the language they land in | entaxis-spec; entaxis-org records the gaps |
| The names in the IR (`Record`, `Instances`, `record`), the refusal texts, the decision numbers in `records/console-design.md` §7 | this repository's session, or entaxis-org while it is not running (org adr-0009) |
| The closing test of §1 and the need of §3 in the log; the four items of §5 | entaxis-org |
| The first consumer's page, its figures and its definitions of rank | the consumer |

## 8. To confirm

Statements about spec that were not read to the end, or that only a run can tell. §9.5 answers them as
far as they are answered:

1. That a derived field of a record without a machine that reads a stored field of other
   records through a list of references has a value in the initial state (the `ready` and
   `open` of §2.2). The rule read is spec `docs/contracts.md:3227`; `spec sim --step --initial`
   on such a unit tells.
2. Whether `Sim::snapshot` fails whole or gives `null` for the field when one derived field
   stops with a run error (it returns a `Result`, spec `crates/sim/src/state.rs:134`).
3. Whether spec means spec-sim's API for a caller outside spec (S1).
4. Whether a new request field goes into the draft `/4` or a version after it, and whether `/4`
   carries resources, the route table and binary files before it is published (S2).
5. Whether the evaluated state of a whole unit that holds the IR is acceptable in size, or a
   build names the types it evaluates (S2, S3).
6. Whether the model's tagged `Value` is the form of an answer once `spec-answers-as-json`
   closes, in `spec-model/1` and in `spec-model/2`.
7. Whether a rule like `foreign-program` would hold for evaluated values of another unit (S3).

Not established in this repository: whether the boundary check places a new file under
`records/` (the file set is `ui-proof.spec:731-735`; only the gate tells); and the point of
§5.2 on a control with local state.

## 9. What Spec sends and what the writer builds

The shape after the owner's choice of A, on the terms entaxis-org accepted on 2026-12-22. Points 1 and 2
of §9.2 are in spec since `6df4da86`, and §9.4 is built on it (`records/console-design.md` D214).
*Measured* marks what the `spec` at the pin `81573681` printed for a small synthetic unit; *Reading*
and *Proposed* are as at the top.

### 9.1 What a model can compute today

In spec 0.3 a system holds computed values as lets, and a page's figures, chosen lists and rows are
such values. The model of §2.2 in that form:

```spec
spec 0.3

package gov;

enum Status { Open, Resolved }

struct Gap { id: String, title: String, status: Status, weight: Natural, needs: List<Gap> }

struct Row { gap: Gap, ready: Bool }

system Board {
    params { gaps: List<Gap> }
    let open: Natural = count(params.gaps, |g| g.status == Status.Open);
    let next: List<Gap> = sort_by(filter(params.gaps, |g| g.status == Status.Open), |g| g.weight);
    let rows: List<Row> = map(params.gaps, |g| Row {
        gap: g,
        ready: g.status == Status.Open && all(g.needs, |n| n.status == Status.Resolved),
    });
}
```

| | Measured | Consequence |
|---|---|---|
| M1 | `spec sim --v2 --step --initial` prints `open`, `next` in the order of the weights and `rows` under `lets` of the instance `gov::board`, and each `Gap` with its stored fields under `state`. | A figure, a ranked list and a computed column need no new form of the language. The rows of §3 "a list computed item by item", "a ranked list" and "a count of the items a predicate holds for" are closed in spec 0.3 and stay open in spec 0.1. |
| M2 | A struct has no computed field. A value for each record is a list of rows that name the record. | The table of §2.2 repeats over `board.rows` and reads `r.gap.title` and `r.ready`. |
| M3 | Of a spec 0.1 unit, `spec sim --v2` prints a derived field of a record that no other record names (`Milestone.open`). A record with a derived field that another record names is refused: "a value holding an instance of `gov::Gap`, which embeds as a system: a part or a port". | *Reading* (spec `docs/plugins.md` §6.7): a writer on `spec-plugin/4` gets no request at all for such a unit, also when its page reads no derived field. `spec sim` without `--v2` prints the same unit. |
| M4 | An index outside its list in one let ends the whole answer with exit 2 and one error at its node, `system:gov::Board/let:head`. No value of another instance is printed. | The document of today cannot say which values are known when one is not. |

All records of a type have no name outside a check yet (`spec-all-instances-of-a-type`), so the board
names its gaps one by one.

### 9.2 What the request carries

*Proposed* to entaxis-spec, which designs it:

- The `state` of `schemas/4/sim-initial.schema.json`, for the instances of systems alone. The model
  of the request holds the stored values of a struct already, and what a page is written in are instances
  of structs, so a page adds nothing to the document.
- For each let its value, `null` when it is unknown, or the error its evaluation stopped with, by
  code, message and node. A page that reads another let is built.
- Computed by the `spec` that checks the unit, from the instances' start, as `--initial` is.

The order, as accepted:

1. The values in the request of `spec-plugin/4` (`spec-writer-request-carries-no-evaluated-values`).
   A page of text files alone proves it.
2. Bytes, resources and the route table in the same draft
   (`spec-draft-plugin-protocol-lacks-routes-and-bytes`). Until then a page with an icon, a font or a
   graph known at run time stays on `/3` and gets no value.
3. Answers as values (`spec-answers-as-json`), when a page shows the answer of a query. The gap of
   this record does not need it.

M3 is not in that order. It holds back a consumer whose model is in spec 0.1 and derives a field of a
record that others name. The consumer moves to spec 0.3; `spec-model/2` gets no new form for that shape
(decided by entaxis-org on 22 December 2026).

### 9.3 What a page writes

Nothing new in the JSX. The entry takes the board as a parameter and the page names its instance with
the form `Record`, which is built for record types (D170):

```jsx
<Paragraph id="open">{board.open} open</Paragraph>
<Each of={board.rows} as="r">
  <TableRow id="gap" key={r.gap.id}>
    <TableCell id="title">{r.gap.title}</TableCell>
    <TableCell id="ready">{r.ready}</TableCell>
  </TableRow>
</Each>
```

The reader gives a system's params, state and lets as fields already
(`writers/ui-reader/src/types.rs:19`). A list of the model shows in the order spec gives it. The
filter and the order of an `Instances` argument (D185, D189) stay for stored fields.

### 9.4 What this repository builds with the values

| | Part | Place |
|---|---|---|
| 1 | The page's own units are projected to `spec-model/1`. A declaration of the unit that has no form there is read by its shape: a struct, an enum or a system as a record type, with its aliases resolved. A function, a contract and the like are left out. A form of the IR itself without a projection is refused by name. | `writers/ui-web/src/evaluated.rs` |
| 2 | `Record` takes an instance of a system. | the same, a system as a record type |
| 3 | A path that reads a param, a state field or a let of a system takes its value from the request. On `/3` the refusal stays. | `writers/ui-web/src/records.rs` |
| 4 | Four refusals, each with the page, the path, the instance and the field: no such instance, an unknown value, a stopped evaluation with spec's error, a list with an unknown item. A param and a state field of one name, a secret and a value a page has no form for are refused too. | `writers/ui-web/tests/computed.rs` |
| 5 | The unit of the screen `Progress.jsx`: a figure, a table over rows, a ranked list, a value that may be absent, and a let that calls a function. | `writers/fixtures/jsx/computed/`, `task writers:values` (D202) |

`task writers:values` compares every value in the page, in its order, with what `spec sim --v2 --step
--initial` prints for the unit, and the page with its golden file. It also builds the page of
`jsx/stamp` in Spec 0.3 over the draft and holds its digest to the one `spec check --json --phase build`
prints. That page is a tracked file of its project (`Build.tracked`), and `spec build --check` refuses
it by name once the file or a record of the model has changed: the check of §4.1. The values are in the
HTML: `tests/browser/records.spec.mjs` reads them with scripts off, from the page of a site and from a
single file. `spec test` cannot hold that comparison: it runs no plugin of a build, and a scenario reads
no file that a build wrote. `values.rs` stays until it can.

### 9.5 The points of §8

1. Yes for spec 0.1 without `--v2`: `ready` and `open` of §2.2 have values in the initial state.
2. It fails whole (M4).
3. and 7. fell away with the owner's choice.
4. The draft `/4`, in the order of §9.2.
5. The document holds the instances of systems alone, so its size is the board's and not the page's.
   Not measured on a model of the first consumer's size.
6. Open until `spec-answers-as-json` closes.

### 9.6 A record that a file of data gives

A file of data holds its records as maps. Where a unit takes such a map from the world of its build
(`board.spec.world.spec`) and puts it unchanged into a field whose type is a struct, the run keeps the
map, and so does the request: the value at the place of a `Note` is a `map`, not a `record`. The writer
refused it as a Map, and the message named the let of the system and not the field below it that held
the value.

- **The declared type of the place decides.** A map at a struct is that struct: each of its fields by
  the key of its name, a field left out takes its default, and one that may be absent is absent.
- **It is held to the struct by name.** A field without a default that is missing and a key that is no
  field refuse the page, and so does a text where a closed set is declared: a text is no member.
- **The message names the whole path**, `view.notes[1]`, for a record, a list and a map alike.
- A map where a `Map` is declared stays one, which a page does not show.

The screen `Notes.jsx` shows both words of `notes.yaml`. `task writers:values` compares them with the
file, `writers/ui-web/tests/computed.rs` holds the defaults and the refusals.
