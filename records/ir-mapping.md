# IR mapping: the 0.6.x library contract in Entaxis Spec

Phase 1 of the [move to Entaxis Spec](migration.md#move-to-entaxis-spec) starts on types. The units in [`.model/`](../.model) hold the library IR as spec 0.1 types of the package `ui`, and the tutorial chapter card of [chapter.json](chapter/chapter.json) as instances of the same package. The owner's rule of 2026-12-17: no feature of 0.6.x may be lost. This record maps every struct, enum and field of the 0.6.x library contract, every JSX element and every kit component to its new type and field, or marks it open with the spec feature it waits on. The last section lists, for the four layout packages that stay in Entaxis Spec (org `adr-0017`), the spec features each function needs.

Checked with the spec command line at spec main d458bb2, the writers' pinned revision (records/console-design.md D164), as at 5618d6e (D128), d0572a4 (D81) and 0078078 (spec batch 2b): `spec check .model` reports 0 errors, 0 warnings and 78 open obligations since records/console-design.md D164, which decides `declaredMembers` of ServiceType as the rule over the index of a list that D128 found, now that the reader and the writer speak spec-plugin/3 (79 before it, with `imageSource` of D161; 78 since D142, `emphasisName` of Appearance and `formCall` of Call; 76 before it, since D129; 75 at the pin, as at d0572a4: batch 2d's checker decides `declaredMembers` of ServiceType written with the index of a list, which spec-plugin/2 cannot carry, so it stays open, D128; 66 at 0078078; since records/console-design.md D85 the token's value adds one, `tokenValue`, D99 the overlay's logo, `brandLogo`, D100 the tone, `toneName`, and the report page `meterParts` and `barParts`, D105 and D107, and the description lists `descriptionGroups`, D111, and the state graph three, `identity(id)` of GraphNode, `distinctEdges` and `oneInitial`, D121, and the code editor's attributes `editorAttributes`, D129; 94 at d871e02; D66)); `spec fmt --check .model` finds every unit canonical; `spec check .model/.spec` checks the manifest. `spec fmt` leaves a manifest out by design. Phase 1 ended at 48 obligations; the console IR (records/console-design.md §6.1, [below](#console-ir-ir-1-to-ir-9)) adds 21, the changes [after it](#after-the-console) 15 and the [document kinds](#document-kinds-d51-to-d58) 13.

## Units

| Unit | Holds |
|---|---|
| `.model/.spec` | the manifest: project `entaxis-ui`, sources `.` |
| `ir.spec` | `Module`, `Component`, `Parameter`, `SlotDecl`, `Body`, `Element`, `Route`, `Destination`, `ArgumentForm`, `Argument`, `SlotFill`, `Call`, `TextRuns`, `Run`, `InlineForm`, `Message`, `Choose`, `Repeat`, `SlotRef`, `Query`, `Binding`; the resolved `Instance`, `ResolvedRun`, `RouteIntent` |
| `layout.spec` | the declared requests of entaxis-ui.md §6: `Size`, `Length`, `Layout`, `Track`, `Frame`, `Variants`. No layout computation. |
| `appearance.spec` | `TokenKind`, `Token` with its value, `Color`, `ColorScheme`, `Theme` as a list of tokens, `Appearance` |
| `theme.spec` | the kit's default theme `night` as instances: `nightTheme` (Dark), `nightLightTheme` (Light), the tokens of their colors and the tokens of the type, spacing, radii, borders, elevation and motion both share ([Tokens](#tokens-d85)) |
| `semantics.spec` | `Role`, `Control`, `Semantics` |
| `editor.spec` | the markers and the lines of a code editor and a code view: `MarkerRange`, `MarkerSpan`, `Marker`, `CodeRun`, `CodeLine` ([Code editor](#code-editor-d129-to-d136)) |
| `interaction.spec` | `Action`, `EventBinding`; the machines `Offer`, `Panel`, `Menu`; `PagerFocus`, `FilterLayout`, `DisclosurePolicy` and the 0.6.x policy values as instances |
| `forms.spec` | input rules, form layouts and record stores of the surface |
| `surface.spec` | the expression graph of an interactive surface |
| `http.spec` | the HTTP transport |
| `live.spec` | the live scopes a screen binds, as machines: `Loaded<T>` of a Query, `FormScope<A>` of a form; `PageTimes`: the times a page measures of itself (records/console-design.md D212) |
| `service.spec` | the service view and the service API's values: `ValueKind`, `ServiceField`, `ServiceInput`, `ServiceEvent`, `ServiceTransition`, `ServiceType`, `Service`, `ValueEntry`, `ServiceInstance`, `StepOutcome`, `TraceLine` |
| `page.spec` | `Page`: a published page |
| `graph.spec` | `StateGraph`, `GraphNode`, `GraphEdge`: a state machine's graph; `Diagram`: what an element of kind Graph draws and marks (records/console-design.md D121) |
| `run.spec` | a program run in the page: `ProgramForm`, `RunGrant`, `ListenerTable`, `RunListener`, `ProgramRun`, `OutputStream`, `OutputLine`, `ApiBase`, `RunCommand`, `ProgramScope` ([Run host](#run-host-recordsrun-host-designmd)) |
| `recorded.spec` | the answers a build shows in place of its origin's: `RecordedAnswer`, `Recording` (records/console-design.md D211) |
| `chapter.spec` | the chapter card `ChapterLink` as 49 instances of the package `ui`, the library's own as 0.6.x `eui_chapter_definition` is (records/console-design.md D73) |

## Readings

- **Per-instance rules are `check`.** `spec check` holds every instance to a type's `check` clauses. It does not evaluate `require`, which is a state invariant the executors evaluate before the first step and after every step. The IR records are declared, not run, so their rules are `check`; the machines of `interaction.spec` keep `require` for their state invariants.
- **Open obligations.** A rule spec 0.1 cannot decide is a call of a named predicate, or of `present` and `absent`, which are not evaluated at check time. Each is listed by `spec check --obligations` and carries a comment naming the missing feature.
- **Unions are tagged records.** §5 has `Body = Element | Call | TextRuns | Choose | Repeat | SlotRef` and `TextRuns = List<Literal | Binding | Message>`. spec 0.1 refuses a union of record types (`unsupported-union`), and an instance of a refining type does not fit a field of the refined type (tried: `invalid-value`). `Body` and `Run` therefore hold a closed-set tag `form` and one optional field per form, the shape 0.6.x `UiNode` already has (a `kind` and optional fields). That the tag's field is present and no other is an open obligation.
- **Paths through `Option`.** A check cannot read through an `Option<T>` field (`unknown-field`). A field optional in 0.6.x stays `Option<T>` (`Element.semantics`, `Length.token`), and a check that reads through it is an open obligation whose comment holds the expression it stands for (org, 2026-12-17: the type is not changed to fit a checker gap).
- **References, not nested values.** spec 0.1 has no record literal: every record is a named instance and a field refers to it by name. A node table (`UiDefinition.nodes`) becomes the instances reachable from the component's body.
- **Literal or bound text is `TextRuns`.** An href, an accessible name and a variant may be literal or bound in JSX; each is `TextRuns`.
- **Representation changes.** `String` is `Text`, `T?` is `Option<T>`, `Map<String, V>` is `Map<Text, V>`. Enum members are capitalized (`docked` is `Docked`). `Int` is `Natural` where 0.6.x refuses or never produces a negative value. A string with a fixed set of values is a closed set (`Term.op`, `BorrowView.available`, the track widths of `PageVariant`, the trace's `outcome` as `StepOutcome`).
- **Scopes are machines.** A live scope (`Loaded<T>`, `FormScope<A>`) declares its phases as a machine whose events the runtime fires, so `spec sim` runs the protocol of the console design §4.3. `error` is the empty text in every phase but Failed (and Disposed), held by `require`; the other optional values stay `Option`.

## Spec 0.1 gaps

| Gap | What waits on it |
|---|---|
| Collections and quantifiers: `all`, `any`, `map`, `filter`, `fold` over list items | distinct IDs, child shapes, slot and argument matching, control groups, page validity, track and bound rules; the body members of a route, the commands an HTTP use reloads after, a Query's arguments against its use, the declared members of a service type |
| Projection of a field over list items (`components.symbol`, spec library gap 7) | distinct symbols, names and keys; distinct inputs, service types and collections |
| Recursion or loops over a tree | rooted trees, descendants of a page, `PageWalk` |
| `present` and `absent` at check time | the tagged unions `Body`, `Run` and `Argument`, the kinds that take text, a destination, `enabled` or a form scope, labels of controls; a resolved form key and option value, a polling query, a machine's state field, a trace line's refusal |
| A built-in that matches a text pattern | safe IDs, local page links, selector names, target symbols, HTTP paths and field names; page files and collection segments |
| Signed integers | `IntegerRange.minimum`, `IntegerRange.maximum` |
| A type for an arbitrary value: closed by spec batch 2b, the built-in `Value` (records/console-design.md D64) | none |
| Rules over several instances, or over instances of another type | one effect per offer (§8 race fixture), an HTTP use against its binding |
| Division and powers | the contrast of the theme's color pairs |
| The value of a binding at check time | a heading's level from 1 to 6 (`headingLevel`) |
| Unions of record types, or subtype fitting through `refines` | `Body`, `Run` and `Argument` as native sums |
| Paths through `Option` fields in checks | the role, decoration, control, form key, requirement, option value, form scope and event rules of `Element` through `semantics` (10), the spacing rule of `Length` through `token` (1), an action's transport (1), an HTTP use's own route (1) |
| Scenario arguments of a closed-set type: a step's arguments are texts, naturals, Booleans and lists, and a text never equals a member | driving with `spec sim` the focus overrides of `Panel` (its events' `current`) and the availability an `Offer` response carries; a trial run reproduced the rest of the §8 protocol of `Offer` |

Two readings of the checker also shaped the units: a machine's state field must be an inline enum, so `PanelMode` is the inline enum of `Panel.mode`; and an inline enum of one name is an unknown type, so `Menu` has the states `Closed` and `Open`.

## 0-spec/entaxis-ui.spec

| 0.6.x | New | Status |
|---|---|---|
| struct `UiNode` | `ui::Element`; the kinds Choose, Repeat and Slot are `ui::Body` forms, Run is `ui::Run` | mapped |
| `UiNode.id` | `Element.id`; `Call.id` for a call | mapped |
| `UiNode.kind` | `Element.kind` (`ElementKind`); `Body.form` for Choose, Repeat, Slot; a `Run` for Run | mapped |
| `UiNode.role` | `Appearance.variant` for the text roles label, title, body, secondary, status; `Semantics.role` for a role named after the kind | mapped |
| `UiNode.label` | `Semantics.label` | mapped |
| `UiNode.text` | `Element.text`; `Run.literal` for a Run | mapped |
| `UiNode.route` | `Destination.route` (`ui::Route`) | mapped |
| `UiNode.argument` | `Destination.argument` (Link); `EventBinding.arguments` (Button); `Semantics.label` (Image, its alternative text) | mapped |
| `UiNode.action` | `EventBinding.action` (`ui::Action`) | mapped |
| `UiNode.enabled` | `Element.enabled` | mapped |
| `UiNode.children` | `Element.children`; `Choose.thenBody`, `Choose.elseBody`; `Repeat.body` | mapped |
| `UiNode.layout` | `Element.layout`; the keys width, gap and padding are `Layout.width` (`Size`), `Layout.gap` and `Layout.padding` (`Length`) | mapped |
| `UiNode.key` | `Repeat.key`, a key by identity; `Repeat.keyBy` also keys by position ([below](#after-the-console)) | mapped |
| `UiNode.source` | `Repeat.collection` (Repeat); `Run.binding` (Run) | mapped |
| `UiNode.slot` | `SlotRef.name` | mapped |
| `UiNode.test` | `Choose.predicate` | mapped |
| `UiNode.decorative` | `Semantics.decorative` | mapped |
| struct `UiDefinition` | `ui::Component` | mapped |
| `UiDefinition.schema` | `Module.schema` | mapped |
| `UiDefinition.symbol` | `Component.symbol` | mapped |
| `UiDefinition.root` | `Component.body` | mapped |
| `UiDefinition.nodes` | the `Body` and `Element` instances reachable from `Component.body` | mapped |
| struct `UiRun` | `ui::ResolvedRun` | mapped |
| `UiRun.id` | `ResolvedRun.node` | mapped |
| `UiRun.role` | `ResolvedRun.variant` | mapped |
| `UiRun.text` | `ResolvedRun.text` | mapped |
| struct `UiRoute` | `ui::RouteIntent` | mapped |
| `UiRoute.route` | `RouteIntent.route` (`ui::Route`) | mapped |
| `UiRoute.id` | `RouteIntent.id` | mapped |
| struct `ChapterView` | `ui::Instance` of kind Link | mapped |
| `ChapterView.instance` | `Instance.path` | mapped |
| `ChapterView.role` | `Instance.role` | mapped |
| `ChapterView.name` | `Instance.name` | mapped |
| `ChapterView.content` | `Instance.content` | mapped |
| `ChapterView.destination` | `Instance.destination` | mapped |
| `ChapterView.href` | `Instance.href` | mapped |
| `ChapterView.available` | `Instance.available` | mapped |
| struct `BorrowView` | `ui::Offer` | mapped |
| `BorrowView.book` | `Offer.subject` | mapped |
| `BorrowView.available` | `Offer.availability` (`OfferState`): `available` is Available, `unknown` Unknown, any other text Unavailable | mapped |
| `BorrowView.message` | `Offer.message` | mapped |
| `BorrowView.revision` | `Offer.revision` | mapped |
| `BorrowView.label` | `Offer.label` | mapped |
| `BorrowView.action` | `Offer.action` (`ui::Action`) | mapped |
| `BorrowView.enabled` | `Offer.enabled`, derived: shown, available and with a subject | mapped |

## 0-spec/entaxis-ui/page.spec

| 0.6.x | New | Status |
|---|---|---|
| struct `PageNode` | `ui::Instance` | mapped |
| `PageNode.id` | `Instance.id` | mapped |
| `PageNode.kind` | `Instance.kind` (`InstanceKind`, which adds Slot and Card to the element kinds) | mapped |
| `PageNode.control` | `Instance.control` | mapped |
| `PageNode.role` | `Instance.role` | mapped |
| `PageNode.style` | `Instance.variant` | mapped |
| `PageNode.layout` | `Instance.layout` (`ui::Variants`, by reference instead of by name) | mapped |
| `PageNode.text` | `Instance.text` | mapped |
| `PageNode.label` | `Instance.name` | mapped |
| `PageNode.href` | `Instance.href` | mapped |
| `PageNode.current` | `Instance.current` | mapped |
| `PageNode.slot` | `Instance.slot` | mapped |
| `PageNode.children` | `Instance.children` | mapped |
| `PageNode.card` | `Instance.card` | mapped |
| struct `PageVariant` | `ui::Frame` | mapped |
| `PageVariant.max` | `Frame.max` | mapped |
| `PageVariant.tracks` | `Frame.tracks` (`ui::Track`): 0 is Share, n > 0 is Fixed n, -1 is Withheld | mapped |
| `PageVariant.gap` | `Frame.gap` | mapped |
| `PageVariant.limit` | `Frame.limit` | mapped |
| `PageVariant.inset` | `Frame.inset` | mapped |
| `PageVariant.leading` | `Frame.leading` | mapped |
| struct `PageLayout` | `ui::Variants` | mapped |
| `PageLayout.name` | `Variants.name` | mapped |
| `PageLayout.variants` | `Variants.frames` | mapped |
| struct `PageWalk` | the bounded walk of `page_walk` over sixteen levels; with loops, `valid_page` is a check over the descendants of an `Instance` and this record retires | open: loops or recursion |
| `PageWalk.nodes` | as the struct | open: loops or recursion |
| `PageWalk.frontier` | as the struct | open: loops or recursion |

## 0-spec/entaxis-ui/controls.spec

| 0.6.x | New | Status |
|---|---|---|
| enum `UiControl` | `ui::Control`, with the same twelve members: Form, TextField, Checkbox, SubmitButton, ActionButton, AccessNotice, Tabs, Tab, Dialog, Collection, Choice, Option | mapped, 12 members |

## 0-spec/entaxis-ui-jsx.spec

| 0.6.x | New | Status |
|---|---|---|
| element `portable` (abstract) | the fields every `ui::Element` has | mapped |
| `portable.id` | `Element.id`; a bound id is `Element.anchor` | mapped |
| `portable.role` | `Semantics.role` | mapped |
| `portable.control` | `Semantics.control` | mapped |
| `portable.variant` | `Appearance.variant` | mapped |
| `portable.key` | `Repeat.key` of the repetition that holds the element | mapped |
| `portable.label` | `Semantics.label` | mapped |
| `portable.layout` | `Layout.responsive` (`ui::Variants`) | mapped |
| element `Column` | `Element.kind` Column | mapped |
| `Column.width` | `Layout.width` (`Size`) | mapped |
| `Column.gap` | `Layout.gap` (`Length`) | mapped |
| `Column.padding` | `Layout.padding` (`Length`) | mapped |
| element `Row` | `Element.kind` Row | mapped |
| element `Grid` | `Element.kind` Grid | mapped |
| element `Text` | `Element.kind` Text; its body is `Element.text` | mapped |
| element `Link` | `Element.kind` Link | mapped |
| `Link.route` | `Destination.route` | mapped |
| `Link.argument` | `Destination.argument` | mapped |
| `Link.href` | `Destination.href` | mapped |
| element `Host` | `Element.kind` Host | mapped |
| `Host.name` | `Element.capability` | mapped |
| `Host.href` | `Destination.href` | mapped |
| `Host.text` | `Element.text` | mapped |
| element `Include` | `ui::Call`, a `Body` of form Call | mapped |
| `Include.name` | `Call.component` | mapped |
| `Include.key` | `Call.key` | mapped |

## 0-spec/entaxis-ui-surface.spec

| 0.6.x | New | Status |
|---|---|---|
| enum `PanelMode` (docked, closed, opened) | the inline enum `Panel.mode`: Docked, Closed, Opened | mapped, 3 members |
| enum `PanelEvent` (dock, compact, activate, escape, leave) | the events of `ui::Panel`, signatures taking the current focus | mapped, 5 members |
| enum `PanelFocus` (keep, trigger, panel) | `ui::PanelFocus`: Keep, Trigger, Panel | mapped, 3 members |
| struct `PanelChange` | a transition of `ui::Panel` | mapped |
| `PanelChange.mode` | the transition's target state | mapped |
| `PanelChange.focus` | the transition's update `set focus` | mapped |
| struct `Profile` | `ui::SurfaceProfile` | mapped |
| `Profile.controls` | `SurfaceProfile.controls` | mapped |
| `Profile.bindings` | `SurfaceProfile.bindings` (`Map<Text, List<Natural>>`) | mapped |
| struct `Term` | `ui::Term` | mapped |
| `Term.op` | `Term.op` (`TermOp`, the fifteen operations of `surface_arity`) | mapped |
| `Term.symbol` | `Term.symbol` | mapped |
| `Term.args` | `Term.args` (`List<Natural>`) | mapped |
| `Term.keys` | `Term.keys` | mapped |
| `Term.value` | a literal of any kind (`Any`) | `Option<Value>`, the built-in tagged value (spec batch 2b) |
| struct `Local` | `ui::Local` | mapped |
| `Local.names` | `Local.names` | mapped |
| `Local.source` | `Local.source` | mapped |
| struct `Component` | `ui::SurfaceView` | mapped |
| `Component.name` | `SurfaceView.name` | mapped |
| `Component.bindings` | `SurfaceView.bindings` | mapped |
| `Component.terms` | `SurfaceView.terms` | mapped |
| `Component.root` | `SurfaceView.root` | mapped |
| struct `Surface` | `ui::Surface` | mapped |
| `Surface.area`, `.id`, `.main`, `.name`, `.views` | the same fields of `ui::Surface` | mapped, 5 fields |
| struct `FieldExamples` | `ui::FieldExamples` | mapped |
| `FieldExamples.initial`, `.change`, `.canonical`, `.invalid`, `.conflict`, `.conflictCanonical` | the same fields | mapped, 6 fields |
| struct `InputRule` | `ui::InputRule` | mapped |
| `InputRule.component`, `.required`, `.max`, `.limit`, `.mode`, `.pattern`, `.remove`, `.prefix`, `.example`, `.help`, `.message`, `.duplicate`, `.samples` | the same fields; `max` and `limit` are `Natural` | mapped, 13 fields |
| struct `IntegerRange` | `ui::IntegerRange` | mapped |
| `IntegerRange.minimum` | an inclusive limit that may be negative | open: signed integers |
| `IntegerRange.maximum` | an inclusive limit that may be negative | open: signed integers |
| `IntegerRange.required` | `IntegerRange.required` | mapped |
| `IntegerRange.unit` | `IntegerRange.unit` | mapped |
| struct `FormControl` | `ui::FormControl` | mapped |
| `FormControl.key`, `.label`, `.kind`, `.control`, `.range`, `.nullable` | the same fields | mapped, 6 fields |
| struct `FormGroup` | `ui::FormGroup` | mapped |
| `FormGroup.id`, `.prefix` | the same fields | mapped, 2 fields |
| struct `FormLayout` | `ui::FormLayout` | mapped |
| `FormLayout.owner`, `.name`, `.label`, `.fields`, `.code`, `.group` | the same fields | mapped, 6 fields |
| struct `InputPolicy` | `ui::InputPolicy` | mapped |
| `InputPolicy.partial`, `.fields`, `.layout` | the same fields | mapped, 3 fields |
| struct `ComponentUse` | `ui::ComponentUse` | mapped |
| `ComponentUse.scope`, `.name`, `.source`, `.page`, `.command`, `.field`, `.kind`, `.range`, `.nullable` | the same fields | mapped, 9 fields |
| struct `FormRequirements` | `ui::FormRequirements` | mapped |
| `FormRequirements.known`, `.controls`, `.bindings`, `.unresolved` | the same fields | mapped, 4 fields |
| enum `RecordNormalization` (trim, labels, lowercaseLabels) | `ui::RecordNormalization`: Trim, Labels, LowercaseLabels | mapped, 3 members |
| struct `RecordCollection` | `ui::RecordCollection` | mapped |
| `RecordCollection.ordered`, `.generated`, `.replace` | the same fields | mapped, 3 fields |
| struct `RecordStore` | `ui::RecordStore` | mapped |
| `RecordStore.rows`, `.detail`, `.key`, `.parameter`, `.parent`, `.create`, `.edit`, `.remove`, `.normalize`, `.writable`, `.collections` | the same fields | mapped, 11 fields |
| struct `RecordCheck` | `ui::RecordCheck` | mapped |
| `RecordCheck.view`, `.key`, `.parameter`, `.lookup`, `.parent`, `.created`, `.normalize`, `.writable`, `.collections` | the same fields | mapped, 9 fields |
| struct `RecordChecks` | `ui::RecordChecks` | mapped |
| `RecordChecks.valid`, `.bindings` | the same fields | mapped, 2 fields |
| struct `RecordPrecondition` | `ui::RecordPrecondition` | mapped |
| `RecordPrecondition.valid` | `RecordPrecondition.valid` | mapped |
| `RecordPrecondition.needsRead` | `RecordPrecondition.needsRead` | mapped |
| `RecordPrecondition.input` | the baseline values to compare (`Map<String, Any>`) | `Map<Text, Value>` (spec batch 2b) |
| struct `FilterLayout` | `ui::FilterLayout` | mapped |
| `FilterLayout.limit`, `.keep` | the same fields | mapped, 2 fields |
| enum `RowPart` (primary, secondary, field) | `ui::RowPart`: Primary, Secondary, Field | mapped, 3 members |
| enum `MenuKey` (up, down, home, end) | the events of `ui::Menu`; up and down take `atEdge` | mapped, 4 members |
| enum `MenuMove` (first, last, previous, next) | `ui::MenuMove`: First, Last, Previous, Next | mapped, 4 members |
| enum `PagerControl` (previous, next, size) | `ui::PagerControl`: Previous, Next, Size | mapped, 3 members |
| struct `DisclosurePolicy` | `ui::DisclosurePolicy` and the machines `Menu` and `Panel` | mapped |
| `DisclosurePolicy.compact_max_width` | `DisclosurePolicy.compact_max_width` | mapped |
| `DisclosurePolicy.compact` | `DisclosurePolicy.compact` | mapped |
| `DisclosurePolicy.wide` | `DisclosurePolicy.wide` | mapped |
| `DisclosurePolicy.menu` | `DisclosurePolicy.menu` (`Map<RowPart, Bool>`) | mapped |
| `DisclosurePolicy.edge` | the transitions of `Menu` with `atEdge` true, and home and end | mapped |
| `DisclosurePolicy.inside` | the transitions of `Menu` with `atEdge` false, and home and end | mapped |
| `DisclosurePolicy.changes` | the transitions of `Panel` | mapped |

## 1-kit/entaxis-ui-kit.spec and its parts

| 0.6.x | New | Status |
|---|---|---|
| struct `KitTheme` | `ui::Theme`, which adds `name`, `scheme` and `other`, the theme of the other mode (D223), and holds its values as `tokens` (records/console-design.md D85) | mapped |
| `KitTheme.background`, `.surface`, `.ink`, `.accent`, `.on_accent` | the Color tokens `background`, `surface`, `ink`, `accent`, `on-accent` of `Theme.tokens`, each a `ui::Color` instead of a list of three integers | mapped, 5 fields |
| `KitTheme.space`, `.radius` | the Spacing token `space-lg` and the Radius token `radius-lg` | mapped, 2 fields |

Each kit component is a `ui::Component`. Its `id` parameter is a `Parameter` that the root element binds as `Element.anchor`. Its `children` is a `SlotDecl` named `children`: Block for a Column, Row or Grid body, where a `Body` of form SlotRef shows it; Inline for a Text or Link body, where a `Run` of form SlotRef shows it. A `label` parameter binds `Semantics.label`.

| Component | Parameters | Body | Status |
|---|---|---|---|
| `Code` | id, filename, language, children | Text; role Code; label `filename`; variant bound to `language` | mapped |
| `Heading` | id, children | Text; role Heading; variant `kit-heading` | mapped |
| `Subheading` | id, children | Text; role Subheading; variant `kit-subheading` | mapped |
| `Paragraph` | id, children | Text; role Paragraph; variant `kit-paragraph` | mapped |
| `Badge` | id, children; `tone` since records/console-design.md D100, a `Value` since D141, `tones` since D101 | Text; role Paragraph; variant `kit-badge`; `Appearance.tone`, `.tones` | mapped |
| `TextLink` | id, href, children | Link; `Destination.href` bound to `href`; variant `kit-text-link` | mapped |
| `LinkButton` | id, href, children | Link; `Destination.href` bound to `href`; variant `kit-link` | mapped |
| `InfoCard` | id, title_id, text_id, title, children | Column; role Group; variant `kit-card`; children: a Call of Subheading with `id` from `title_id` and its slot from `title`, a Call of Paragraph with `id` from `text_id` and its slot from `children` | mapped |
| `Form` | id, label, children; since records/console-design.md D142 in `kit/`, with the seven messages of a failed submission, each a parameter with its English default; its call binds its scope and Submit (`Call.as`, `Call.events`) | Column; role Group; control Form; variant `kit-form`; `Semantics.messages` | mapped |
| `TextField` | id, label, children | Text; role Field; control TextField; variant `kit-field` | mapped |
| `Checkbox` | id, children | Text; role Checkbox; control Checkbox; variant `kit-checkbox` | mapped |
| `SubmitButton` | id, children; `variant` (primary, secondary, quiet) since records/console-design.md D142 | Text; role Button; control SubmitButton; variant `kit-submit`; `Appearance.emphasis` | mapped |
| `ActionButton` | id, children | Text; role Button; control ActionButton; variant `kit-action` | mapped |
| `AccessNotice` | id, children | Text; role Status; control AccessNotice; variant `kit-notice` | mapped |
| `Dialog` | id, label, children | Column; role Dialog; control Dialog; variant `kit-dialog` | mapped |
| `Choice` | id, label, children | Column; role Choice; control Choice; variant `kit-choice` | mapped |
| `Option` | id, children | Text; role Option; control Option | mapped |
| `Stack` | id, children | Column; role Group; variant `kit-stack` | mapped |
| `Inline` | id, children | Row; role Group; variant `kit-inline` | mapped |
| `Tiles` | id, children | Grid; role Group; variant `kit-tiles` | mapped |
| `Card` | id, children | Column; role Group; variant `kit-card` | mapped |
| `Tabs` | id, label, children | Column; role Group; control Tabs; variant `kit-tabs` | mapped |
| `Tab` | id, label, children | Column; role Group; control Tab; variant `kit-tab` | mapped |
| `Access` | id, allowed, denied, children | a `Choose` on `allowed`: then a Column with role Group and variant `kit-access`, else a Call of AccessNotice with `id` and its slot from `denied` | mapped |
| `Collection` | id, label, children | Column; role Collection; control Collection; variant `kit-collection` | mapped |

## 3-web/entaxis-ui-http.spec

| 0.6.x | New | Status |
|---|---|---|
| struct `HttpRoutePlan` | `ui::HttpRoutePlan` | mapped |
| `HttpRoutePlan.name`, `.method`, `.path`, `.body` | the same fields; `path` also takes the relative form of a front end (IR-3) | mapped, 4 fields |
| struct `HttpBinding` | `ui::HttpBinding` | mapped |
| `HttpBinding.route`, `.query`, `.fields`, `.required`, `.headers`, `.supported` | the same fields | mapped, 6 fields |
| struct `HttpUse` | `ui::HttpUse` | mapped |
| `HttpUse.name`, `.query`, `.fields`, `.opening` | the same fields | mapped, 4 fields |
| struct `HttpSession` | `ui::HttpSession` | mapped |
| `HttpSession.read`, `.input`, `.identity`, `.logout`, `.precondition`, `.readback` | the same fields | mapped, 6 fields |

## 3-web/entaxis-ui-publication.spec

| 0.6.x | New | Status |
|---|---|---|
| struct `Document` | `ui::Page` (IR-7) | mapped |
| `Document.title` | `Page.title` | mapped |
| `Document.theme` | `Page.theme` (`ui::Theme`, default `nightTheme`) and `Page.mode` (`ui::ThemeMode`, default System; records/console-design.md D86) | mapped |
| `Document.view` | `Page.entry`: the entry component that `ui_document` projects into `view`, with its `data` as `Page.arguments`; the writer projects it | mapped |

The file a Document is written to is the key of its producer's `files` (`index.html` in `3-web/starter/entaxis-ui-starter.spec` and `examples/form/entaxis-ui-form-site.spec`); it is `Page.file`.

## Functions of the contract files

The owner's rule names types and fields. Where the functions of these files went:

- **Checks of the new types**, decided where spec 0.1 can and open obligations otherwise: `eui_valid_chapter` (Instance), `valid_layout` (Frame, Variants, Track), `supported_node` and `valid_page` (Instance, Destination, Element), `control_kind` (Element), `control_shape` (Semantics, Instance), `control_group` and `valid_controls` (Instance), `record_fields_valid` and `record_checks` (RecordStore, RecordChecks), `surface_arity`, `surface_term`, `surface_view`, `surface_captured`, `surface_closed`, `surface_valid`, `surface_symbol` (Term, SurfaceView, Surface), `kit_unsigned` and `kit_palette` (Color, Theme), `http_path_ok`, `http_id`, `http_session_problems`, `http_use_problems` (the HTTP types).
- **Transitions**: `panel_change`, `disclosure_change`, `panel_transitions` (Panel), `menu_move` (Menu), and the §8 protocol behind `eui_borrow` (Offer).
- **Instances**: `eui_chapter_definition` (`chapter.spec`), `pager_focus` and `pager_policy` (`pagerFromNext`, `pagerFromPrevious`, `pagerFromSize`), `filter_layout`, `row_in_menu` and `disclosure_policy` (`compactFilters`, `wideFilters`, `disclosure`), `frame` (a `Frame` instance), `kit_theme` and `kit_dark_theme` (`kitTheme`, `kitDarkTheme` in `theme.spec`, both named `kit`, one per scheme). Not written, and expressible with these types: `eui_borrow_definition`. The kit components of `kit_components` are not written by hand: the JSX reader writes the new line's kit from `kit/*.jsx` ([IR-8](#ir-8-the-kit-through-the-reader)).
- **Projections and rules over values**, which need user-defined functions and collections, and for the record rules a type for an arbitrary value: `eui_node`, `eui_route_problem`, `eui_chapter`, `eui_chapter_run`, `eui_borrow`, `page_frame`, `page_walk`, `duplicate_feedback`, `record_content`, `record_input`, `record_identity`, `record_members`, `record_collection_matches`, `record_precondition`, `record_matches`, `surface_nonempty_text`, `requirement_control`, `input_sections`, `form_requirements`, `require_section`, `require_groups`, `form_with_requirements`, `public_inputs`, `valid_labels`, `normalized_input`, `surface_command`, `surface_group`, `group_reference`, `surface_library`, `http_identity_fields`, `http_precondition_ok`, `http_origin_ok`, `http_segments`. Their examples and the check functions `http_precondition_check`, `http_session_check`, `http_binding_check` also wait on project-level tests.

## Totals

| Item | Count | Mapped | Open |
|---|--:|--:|--:|
| Structs | 38 | 37 | 1 |
| Struct fields | 202 | 196 | 6 |
| Enums | 9 | 9 | 0 |
| Enum members | 40 | 40 | 0 |
| JSX elements | 8 | 8 | 0 |
| JSX attributes | 18 | 18 | 0 |
| Kit components | 25 | 25 | 0 |
| Total | 340 | 333 | 7 |

Open, and why:

- `PageWalk`, `PageWalk.nodes`, `PageWalk.frontier`: loops or recursion. The record carries the bounded walk of `page_walk`.
- `IntegerRange.minimum`, `IntegerRange.maximum`: signed integers. Natural and Decimal are never negative.
- `Term.value`, `RecordPrecondition.input`: typed `Value` since spec batch 2b (0.6.x `Any`).

At spec batch 2b the checker decides 28 of them and part of 5 more (records/console-design.md D66): quantifiers, projections, `matches` and the text built-ins, keys and the map index. The 66 still open wait on `present` and `absent` at check time, paths through `Option`, recursion, indexed list access, an element's parent, a rule over each list, division and powers and the value of a binding at check time, each named in its comment. Before batch 2b, the 94 open obligations of `spec check .model` waited on the gaps above: 9 on paths through `Option` in checks, 29 on collections, quantifiers, projections or recursion, 20 on `present` and `absent` at check time (one per type and predicate), 13 on a text pattern built-in, 10 on rules over several instances or over another type's instances, 1 on division and powers, 1 on the value of a binding at check time, and 11 on several of these.

## Console IR (IR-1 to IR-9)

The gaps of records/console-design.md §6.1, closed in `.model/` for the generic service console. Where 0.6.x has the concept, the new type maps it; where it has none, the row says so. A field of an arbitrary value stays undeclared, with a comment that names the missing type.

| Gap | Unit | New types and fields | 0.6.x source |
|---|---|---|---|
| IR-1 | `service.spec` | `ValueKind` (Text, Natural, Bool, Member, Other); `ServiceField` {name, typeText, kind, scope, derived}; `ServiceInput` {name, typeText, kind, members}; `ServiceEvent` {name, inputs, refusals}; `ServiceTransition` {index, from, to, event, refusal: Option}; `ServiceType` {name, collection, stateField: Option, states, transitions, fields, events, refusals}; `Service` {types}; `ValueEntry` {field}; `ServiceInstance` {id, state, values}; `StepOutcome` (Moved, Refused, Unknown, Ambiguous, Initial); `TraceLine` {step, instance, event, from, to, outcome, refusal: Option, set, violations} | none: 0.6.x screens bind application snapshots (`UiSnapshot`), not a service model. The view is the spec model's `TypeDecl`, `Machine` and `Transition` as the writers' `ui-model` reads them; `TraceLine` is a trace line of spec `docs/contracts.md` §4 |
| IR-2 | `ir.spec`, `http.spec`, `live.spec` | `BodyForm` member Query and `Body.query`; `Query` {source: HttpUse, arguments, as, body}; `HttpUse.route`, `.answer`, `.refresh`, `.after`; `Loaded<T>` {phase, data: Option<T>, error} with events answered, failed, dispose | a `query` element of a browser-app screen became an `HttpUse` with `query` true (`targets/web/entaxis-ui-http-web.spec` `http_app_uses`), found its route by name among the `HttpBinding`s (`http_use_problems`) and its answer type as the operation's `returns_type`; a reload was the explicit `refresh_link`. A failed read keeps the previous view as `UiUpdate` keeps the previous tree (`0-spec/entaxis-ui-engine/projection.spec`) |
| IR-3 | `http.spec`, `interaction.spec` | `HttpRoutePlan.path` absolute or relative, any path of spec docs/routes.md §3's grammar, never `//` (records/console-design.md D67; the held paths are the writer's); `HttpRoutePlan.emptyRecords`, `.records`; `HttpUse.timeout`; `Action.transport` | `http_path_ok` (absolute only, against the deployment origin `base`); 0.6.x body members are scalar input fields; the timeout was fixed in each target (`AbortSignal.timeout(30000)` in `targets/web/entaxis-ui-http-web/binding.spec`, 8000 ms in `targets/interactive`) |
| IR-4 | `interaction.spec`, `ir.spec` | `UiEvent` names its JSX attributes `onPress`, `onSubmit`, `onChange`, each an action call with named arguments; `Element` rule `raisedEvents` (an element binds only the events its kind raises) | corpus row 25: Core binds a view action `onClick={v.approve}` and refuses an event the kind does not raise (ES463); the 0.6.x projection refuses the attribute (UI401) |
| IR-5 | `ir.spec`, `live.spec` | `Element.as`; `FormScope<A>` {phase, answer: Option<A>, error} with events submit (refused Busy), answered, failed, dispose; `Element` rule `formScope` | the §8 protocol of `Offer` (0.6.x `BorrowView`, `eui_borrow`) for a form: activation, Busy while pending, a timeout with the outcome unknown, refused answers after disposal; the local draft of `targets/interactive` `BorrowSession.draft` |
| IR-6 | `semantics.spec`, `ir.spec` | `Control` member NaturalField (role Field, on a Text); `Element.field`, `.required`, `.value`; `Instance.field`, `.required`, `.value`; `Element` rules `keyedControl`, `requirableControl`, `optionValue` | `field` is the `name` that `form_controls` (`1-kit/entaxis-ui-forms.spec`) gives a control from `FormControl.key`; `required` is `InputRule.required`; without `value` an Option's value is its ID (`1-kit/entaxis-ui-kit/forms.spec` Choice). 0.6.x has no natural-number control: the surface's input kind `number` is a bounded signed whole number with an `IntegerRange` and a unit, whose limits stay open (signed integers) |
| IR-7 | `page.spec` | `Page` {file, title, entry: Component, theme: Theme = kitTheme} | `Document` of `3-web/entaxis-ui-publication.spec`, above |
| IR-8 | `theme.spec`; the reader's units of `kit/` | `kitTheme`, `kitDarkTheme` and their colors. The kit components are not written by hand; the reader writes them from `kit/*.jsx` with the types above, no new type ([below](#ir-8-the-kit-through-the-reader)) | `kit_theme`, `kit_dark_theme` of `1-kit/entaxis-ui-kit.spec`; the components of `1-kit/` |
| IR-9 | `ir.spec` | `Binding.resultType` is `Option<Text>`; `ArgumentForm` (Literal, Binding) and `Argument` {parameter, form, literal: Option<Text>, value: Option<Binding>} | corpus decision 4 replaces the host token, which joined literal text and `{...}` pieces in one string and doubled literal braces (A:44, A:184). The chapter bindings now state `resultType = "Text"`, the type of the `ChapterCard` fields |

Open, with the missing spec feature:

- `ValueEntry.value : Value` and `FormScope.draft : Map<Text, Value>` since spec batch 2b (S-2 closed, records/console-design.md D64); the `args` parameter of the console's action names `Map<Text, Value>`.
- The 21 obligations the console IR adds: paths through `Option` (`keyedControl`, `requirableControl`, `optionValue`); `present` and `absent` (`HttpUse`, `Argument` twice, `Instance`, `ServiceType`, `TraceLine`); a text pattern built-in (`pageFile`, `collectionSegment`); collections, quantifiers or projections (`bodyMembers`, `afterCommands`, `queryArgumentsMatch`, `distinctInputs`, `declaredMembers`, `distinctTypes`); several of these (`ownRoute`, `commandTransport`, `formScope`, `raisedEvents`).

### After the console

Changes to the console IR asked for by its consumers. Units written before keep their meaning.

| Change | Unit | New types and fields | Source |
|---|---|---|---|
| G3, keys by position (records/console-design.md D46) | `ir.spec`, `service.spec` | `RepeatKey` (Identity, Index); `Repeat.keyBy : RepeatKey = Identity`; `Repeat.key` is `Option<Binding>`, the field path of a key by identity, absent for a key by position; `check identity(<field>)`, the field that identifies an item among the items of a list, on `ServiceType`, `ServiceField`, `ServiceEvent`, `ServiceInput`, `ServiceInstance` (`name`), `ServiceTransition` (`index`), `ValueEntry` and `RunErrorEntry` (`field`); `TraceLine` `check unique(violations)` | `UiNode.key` keyed a repetition by a binding, whatever its values. entaxis-ui.md §5: a sibling index is no stable key, so a live list keyed by position holds no stateful or actionable node. `keyBy` defaults to Identity, so the reader's units, which state `key`, are unchanged |
| Entry arguments (records/console-design.md D47) | `page.spec` | `Page.arguments : List<Argument> = []`: the values of the entry's parameters of plain values (Text, Natural, Bool), each a literal text or a binding of a constant; `Page` rules `unique(arguments)` and `entryArguments` | `ui_document(title, theme, components, entry, data: Any)` of `3-web/entaxis-ui-publication.spec`: the public data the entry projects, typed by the entry's parameters here; until now the entry took a `Service` only |
| Query parameters (records/console-design.md D48) | `http.spec` | `HttpRoutePlan.queryParameters : List<Parameter> = []`, the names and types of a GET's query parameters, each sent once as the percent-encoded JSON text of one tagged value; `HttpUse.queryArguments : List<Argument> = []`, their values: a literal text, a constant or a field of the use; rules `nonempty(queryParameters) implies method == "GET"`, `nonempty(queryArguments) implies query`, `distinctQueryParameters` and `queryArgumentsBound` | none: 0.6.x `http_use_problems` maps every field to the path (`http_segments`), the body or a gateway header; spec batch 2b (A-8) adds query parameters to the service API |
| Decimal and duration inputs (records/console-design.md D76) | `service.spec`, `semantics.spec`, `ir.spec`; the reader's units of `kit/` | `ValueKind` members Decimal and Duration, the kind of an input of type `Decimal` or `Duration`; `Control` members DecimalField and DurationField: role Field, on a Text, keyed by `field`, labelled, always needing a value, so they take no `required`; the Semantics checks of the field role and the label, and the Instance checks of the role, the kind, `required` and the form key, list them where they list NaturalField; the comments of the open `fieldControlOnText`, `keyedControl` and `raisedEvents` name them, `requirableControl` stays as it is. The kit components `DecimalField` and `DurationField` (`kit/*.jsx`, Text roots as NaturalField), which the reader writes as `kitDecimalField` and `kitDurationField`; no other type or field | none: 0.6.x has no decimal or duration control, and the surface's input kind `number` is a bounded whole number (IR-6). The values are contracts.md §1's: a decimal the member named by its canonical numeral, a duration its milliseconds |
| Optional inputs (records/console-design.md D77) | `service.spec`, `semantics.spec`, `ir.spec`; the reader's units of `kit/` and `console/screens/` | `ValueKind` member Optional, the kind of an input of type `Option<X>`; `ServiceInput.label` (the control's label: a parameter's name, a part's `<input> <part>`) and `ServiceInput.parts : List<ServiceInput>`, the inputs of the values an input holds, an Optional's one part `value`, never itself an Optional; `Control` member OptionalField: role Group, on a Column, keyed by `field`, labelled, its children the control of its value, which the page shows while the person gives it; the Semantics and Instance checks of the role, the label, the kind and the form key list it with the group controls, and the comments of the open `containerControlOnColumn` and `keyedControl` name it. The kit component `OptionalField` (`kit/OptionalField.jsx`, a Column root as Choice), which the reader writes as `kitOptionalField`; InputControl calls itself for each part | none: 0.6.x has no optional control; an absent value is no member of `args` (contracts.md §2) and has no tagged value inside another (§1, absent is no kind) |
| List inputs (records/console-design.md D78) | `service.spec`, `semantics.spec`, `ir.spec`; the reader's units of `kit/` and `console/screens/` | `ValueKind` member List, the kind of an input of type `List<X>`, whose one part `item` is the input of each item; `Control` member ListField: role Group, on a Column, keyed by `field`, labelled, its children the control of one item, which the page repeats once per item the person adds; the Semantics and Instance checks list it with OptionalField. The kit component `ListField` (`kit/ListField.jsx`), which the reader writes as `kitListField` | none: 0.6.x has no list control; a list is the tagged `list` of its items (contracts.md §1) |
| Map inputs (records/console-design.md D79) | `service.spec`, `semantics.spec`, `ir.spec`; the reader's units of `kit/` and `console/screens/` | `ValueKind` member Map, the kind of an input of type `Map<K, V>`, whose parts `key` and `value` are the inputs of each entry's key and value; `Control` member MapField: role Group, on a Column, keyed by `field`, labelled, its children the controls of one entry, which the page repeats once per entry the person adds, two entries of one key refused by name; the Semantics and Instance checks list it with ListField. The kit component `MapField` (`kit/MapField.jsx`), which the reader writes as `kitMapField` | none: 0.6.x has no map control; a map is the tagged `list` of its entries, each the `list` of its key and value, keys unique (contracts.md §1) |
| Texts of the buttons of a list and a map (records/console-design.md D80) | `semantics.spec`, `ir.spec`, `page.spec`; the reader's units of `kit/` | `Semantics.addLabel` and `.removeLabel` (TextRuns): the texts of the buttons that add an entry of a ListField or a MapField and remove one, which both name and no other control does (open, as `label`); `Parameter.default : Text = ""`: the text a call or a page that gives no argument binds a Text parameter of a component to, `check default == "" or valueType == "Text"`; the rules of `Call` and `Page` that every parameter takes one argument take none for a parameter with a default. The kit's `ListField` and `MapField` take `addLabel` and `removeLabel` with the defaults `Add` and `Remove` (IR-10 closed) | none: 0.6.x has no list or map control; its kit's texts are the kit's own, as here, and a writer adds none |
| Messages of the runtime and labels of a part (records/console-design.md D83) | `ir.spec`, `semantics.spec`, `service.spec`; the reader's units of `kit/` and `console/screens/` | `MessageText {code, text : TextRuns}`: a message the runtime shows when it meets the case `code`, whose placeholders (`{name}`, an identifier) it fills with the case's machine values; `Semantics.messages` and `Query.messages : List<MessageText> = []`, each code once, the codes each control meets required and no other allowed (decided); `ArgumentForm` member Message and `Argument.message : Option<Message>`, a call's argument that is a `Message` filled when the page is built, its `key` a Text in scope and its arguments `unique(arguments.parameter)`; `Parameter.default` may hold placeholders. `ServiceInput.label` of a part is the label of the input that holds it. The kit's entry controls take their messages with English defaults; InputControl names a part by its messages `itemLabel`, `keyLabel`, `valueLabel` (IR-11 closed) | §4 Message (key and typed arguments, so translators reorder phrases), until now not filled by a writer; 0.6.x has no runtime and no message of its own |
| Meter and parameters a call may leave out (records/console-design.md D105) | `semantics.spec`, `ir.spec`; the reader's units of `kit/` | `Role` member Meter: a Text of that role is a measured value within its range, its `value` the measured value; `Element.min`, `.max`, `.low`, `.high`, `.optimum` (TextRuns, literal or bound; `Instance` the same as Text): its range, its low and high part and its best value, each a number; rule `meterParts` (open); `ui::Call` takes no argument for a parameter of type `Option<T>`, which a call leaves absent | the HTML `meter` a report shows; the kit component `Meter`, whose `low`, `high` and `optimum` a call may leave out |
| Landmarks of a page (records/console-design.md D106) | `semantics.spec`; the reader's units of `kit/` | `Role` members Header, Footer, Main, Navigation: a container of one of them is the page's banner, content information, main content or a set of links | the landmarks of a report in the owner's look; the kit components `PageHeader`, `PageFooter`, `PageMain`, `PageNav` |
| Ranked bars (records/console-design.md D107) | `ir.spec`; the reader's units of `kit/` | `ElementKind` and `InstanceKind` members BarList and Bar: a bar list, named by its label, holds bars, each holding runs, its label, and its `value`, a number; rule `barParts` (open) | the label and value pairs of a report drawn as bars in the order given; the kit components `RankedBars` and `RankedBar` |
| Links to a file beside the page and to a local server (records/console-design.md D108) | `ir.spec` | No new field: the text of the open rules `localPageLink` (an href may name a file the build ships beside the documents, the path of a `std::core::Resource` of placement Product) and `externalLink` (a host may be `[::1]`), and the decided checks of `ResolvedRun` and `Instance` on `href` and `external`, widened alike | the files a report links beside it and its local service |
| Keys of the data a page reads (records/console-design.md D109) | `http.spec`, `service.spec`; `console/console.spec` | `HttpUse.unread : List<Text> = []`, rule `unique(unread)` (decided): the keys the records of a use's answer carry that the page does not read and its type does not name, such as an instance's `type`, a keyword of spec no field can name; `TraceLine.answer : Map<Text, Text> = []`, the results a transition answered (contracts §4) | the decoder refusing every other key by name and its place |
| A state machine's graph (records/console-design.md D121) | `graph.spec` (new), `ir.spec`, `service.spec`; the reader's units of `kit/` | `ElementKind` and `InstanceKind` member Graph, an element without children; `Element.diagram : Option<Diagram>`, present on a Graph alone; `Diagram {graph : Binding, current, enabled, taken : Option<Binding>, messages : List<MessageText>}`: the StateGraph it draws, known when the page is built or live, the id of the current node, the indices of the transitions enabled now and of the one the last step took, and its texts `node` (`id`), `initial` (`id`) and `edge` (`from`, `to`, `labels`), all three required and no other; `StateGraph {nodes : List<GraphNode>, edges : List<GraphEdge>}`, `GraphNode {id, initial}`, `GraphEdge {from, to, labels, transitions}`, the shape of entaxis-studio's `graph` (schema/studio-data-1.schema.json at 781ea5e); `ServiceType.graph : Option<StateGraph>`, a machine's graph. The kit component `MachineGraph` (`kit/MachineGraph.jsx`, a Graph root without a slot), which the reader writes as `kitMachineGraph`. The positions are no IR type: spec 0.1 has no signed integers and no binary64 numbers, so their JSON is held by `writers/ui-web/runtime/positions.schema.json` | `entaxis-ui-graph` (`GraphRequest`, `GraphFit`, `GraphPoint`, `GraphArrow`) fits a grid whose cells, texts and edge identities the application owns; no 0.6.x element draws a graph |
| A graph known at run time alone (records/console-design.md D125) | `graph.spec`; the reader's units of `kit/` | `Diagram.messages` may hold `layout` (`detail`): the text a graph known at run time alone shows in its place when the runtime cannot place it, the reason a machine value; the writer requires it of a live graph. The kit's `MachineGraph` takes `layoutMessage` with the English default `The diagram cannot be drawn: {detail}`. The live positions keep `writers/ui-web/runtime/positions.schema.json`, now with `unplaced` (D124) | no 0.6.x element draws a graph; 0.6.x measured labels in the target (widget measurement), as the runtime does here |
| A machine's moves in the console (records/console-design.md D126) | `service.spec`; the reader's units of `kit/` and `console/screens/` | `ServiceType.moves : Option<StateGraph>`, the graph of a machine's moves alone, the transitions that are no refusal: the nodes of `graph`, one edge per ordered pair of states a move joins, labelled `event` once each, with the indices of its moves; `present(moves) == nonempty(states)` joins the open `present` rules, so no new obligation. The kit's `MachineGraph` takes `current : Option<Text>` and `enabled : Option<List<Natural>>`, which a call may leave out as it may `taken` | no 0.6.x element draws a graph |
| The console's paths from the route table (records/console-design.md D160) | `service.spec`, `http.spec`; `console/console.spec`, the reader's units of `console/screens/` | `ServiceType.listPath : Text` (the path of the type's first `list` route, relative) in place of `collection`, `ServiceEvent.firePath : Text` (the path of the first route that fires the event), decided `not startsWith(…, "/")`, `unique(types.listPath)`; an `HttpRoutePlan` path may be one placeholder of a whole path, `{field...}` (decided) | none: 0.6.x had no route table |
| Pictures of resources (records/console-design.md D161) | `ir.spec`, `appearance.spec` | `Element.source : Option<Resource>`, the picture of an Image, a `std::core::Resource` of placement Product; open `imageSource(kind, source)`; `Overlay.logo : Option<Resource>` in place of a path | 0.6.x `Image` with its source, here only a resource the build ships |
| The order of a service type's transitions (records/console-design.md D164) | `service.spec` | `ServiceType`'s open `declaredMembers(transitions)` is the decided rule `all t in transitions : t.index < count(transitions) and transitions[t.index] == t`, the index of a list of spec-plugin/3: one obligation fewer | none: 0.6.x had no service view |
| ui-layout's wasm module in the writer's answer (records/console-design.md D165) | none: no IR change | the writer answers `graph.wasm` and `graph.mjs` beside a page whose Graph is live; spec-ui builds them in | none: 0.6.x drew no graph |
| Undecided and failing guards of a graph, and its legend (records/console-design.md D168) | `graph.spec`; the reader's units of `kit/` | `Diagram.maybe` and `.failing : Option<Binding>`, the indices of the transitions whose guard cannot be decided now and of those whose guard stopped with a run error, an index in at most one of `enabled`, `maybe` and `failing`; `Diagram.messages` may hold `maybe` and `failing` (`from`, `to`, `labels`), the name of an edge in that state, and `legendCurrent` to `legendFailing`, the texts of the legend's entries; the rule listing the codes grows, no obligation is added. The kit's `MachineGraph` takes `maybe`, `failing : Option<List<Natural>>` and the seven messages with English defaults | none: 0.6.x drew no graph |
| Records of a model as entry arguments (records/console-design.md D170, records/page-values-design.md §2.2) | `ir.spec`, `page.spec` | `ArgumentForm` members Record and Instances; `Argument.record : Option<Text>`, the name of one instance of the model, as spec resolves a name in the page's unit; the checks of `Argument` that the value its form names is present and no other, and `record != ""`. Record gives a parameter of a record type of the model that one instance, Instances gives a parameter of type `List<T>` every instance of exactly the record type `T` in the model's order, or those the binding `Argument.filter` is true for (D185), in the order of the keys `Argument.order : List<OrderKey>` when it has any (D189); both stand in a page's arguments alone. `Page` is unchanged: its rules `unique(arguments)` and `entryArguments` hold for both forms | `ui_document(title, theme, components, entry, data: Any)` of `3-web/entaxis-ui-publication.spec`: the data the entry projects was one untyped value; here each parameter of the entry is typed by a type of the model and given the model's own instances |
| The model a page is built from (records/console-design.md D171, records/page-values-design.md §5.4) | `page.spec` | `Model`, with `digest : Text` and the rule `matches(digest, "sha256:[0-9a-f]{64}")`: an entry's parameter of type `ui::Model` takes the model the page is built from and no argument, as one of type `ui::Service` takes none, and its digest is the digest of the writer's request. The two rules of `Page` over the entry's parameters name both types | `eui_digest` of `0-spec/entaxis-ui-engine.spec`, the SHA-256 of a checked definition, which a projection is held to (`0-spec/entaxis-ui-engine/projection.spec`); it was no value a document shows |
| A link in authored JSX (records/console-design.md D172, records/page-values-design.md §5.1) | none | No field and no rule. The reader writes the portable kind Link as an `Element` of kind Link with its runs, its `Destination`, whose one address, `href` or `external`, is the TextRuns of the attribute, literal or bound, and `Semantics` of the role Link, as the open rule `linkHasLinkRole` asks. The rules of an address stay the open `localPageLink` and `externalLink`, which the writer holds where an address is known when the page is built | `Link` in `1-kit/entaxis-ui-kit.spec`, the root of `TextLink` and `LinkButton`: `<Link id={id} href={href} variant="kit-text-link">{children}</Link>`, its href local (D56) |
| Pictures in authored JSX (records/console-design.md D177) | none | No field and no rule: the slice reads the kind Image, whose `source` names a `std::core::Resource` | none |
| A count of the items that hold a value (records/console-design.md D178) | `ir.spec` | No field: the text of a `Binding` may be `count(path, value)` | none |
| Items an Each skips (records/console-design.md D179) | none | No field: the item of a `Repeat` may be a `Choose` that holds the keyed child | none |

The keys add 10 obligations: `present` and `absent` of `Repeat`, and `identity` of the eight types, a rule over several instances. The entry arguments add 1: `entryArguments`, which needs quantifiers and a projection of fields. The query parameters add 2: `distinctQueryParameters`, a projection of fields, and `queryArgumentsBound`, paths through `Option` and quantifiers.

The decimal and duration inputs add no obligation: each rule they join was decided or open before.

The optional inputs add no obligation: the checks of `ServiceInput.parts` are quantifiers and `length`, which the checker decides at the pin, and OptionalField joins rules decided or open before. The list and map inputs add none either.

The texts of the buttons add no obligation: their checks call `present`, which Semantics has open already, and the checks of `Parameter.default`, `Call` and `Page` compare texts and count, which the checker decides.

The state machine's graph adds 3 obligations: `identity(id)` of GraphNode, a rule over several instances, and `distinctEdges` and `oneInitial` of StateGraph, a projection of two fields and a count of the items a predicate holds for; `present(diagram) == (kind == Graph)` of Element and `present(graph) == nonempty(states)` of ServiceType join the `present` rules open there, and the checks of Diagram's messages are decided. `spec check .model` at d0572a4 reports 0 errors, 0 warnings and 75 open obligations.

The message `layout` adds no obligation: the rule of the message codes it joins is decided.

The messages add no obligation: the checks of `MessageText`, `Semantics.messages`, `Query.messages` and `Message.arguments` are `unique`, `contains` and quantifiers, which the checker decides at the pin, and the Message form joins the checks of `Argument`, open already for `present` and `absent`.

The report page adds 2: `meterParts` of Element, which reads through the optional semantics (paths through `Option` and `present`), and `barParts` of Element, which needs an element's parent. Its other rules join rules decided or open before: the bar's kind joins the decided `empty(children)` and the open `present(text)`, a meter's or a bar's value the open `optionValue` and Instance's `present(value)`, and the rule of `ui::Call` that a parameter of type `Option<T>` may take no argument compares texts and counts, which the checker decides.

The records of a model as entry arguments add no obligation: the checks of the forms Record and Instances join `present` and `absent` of `Argument`, open already, and the checker lists `record != ""` as no obligation. `spec check .model` of the command line at d458bb2 reports 0 errors, 0 warnings and 78 open obligations, as before them.

The model a page is built from adds no obligation: the rule of `Model.digest` is a `matches`, and the two rules of `Page` compare texts and count, which the checker decides; 78 stay open.

A link in authored JSX adds no obligation and changes no unit of `.model/`: the reader writes instances of types the IR has.

### IR-8: the kit through the reader

Closed on 2026-12-17 for the new line's kit. `kit/` holds 17 components as `.jsx` (records/console-design.md D19): the 16 of the 25 below that the console calls, with the controls of IR-6, and NaturalField. The reader's kit extension (records/console-design.md §3.6) reads rows 62, 61, 31, 3, 17 and 12 and writes one unit per component, the expected units of `writers/fixtures/kit/`, which check with `.model/` and replace the stubs the console's units checked with. Each lowers as the table of [1-kit/entaxis-ui-kit.spec](#1-kitentaxis-ui-kitspec-and-its-parts) says: the `id` parameter as `Element.anchor` of the root, with the local ID `n0` beside it (console-design D26), `children` as the SlotDecl `children`, Inline for a Text root and Block for a Column or Row root, shown by a Run or a Body of form SlotRef, `label` as `Semantics.label`, and `name`, `required`, `value` as `Element.field`, `.required`, `.value`. The kit needs no type or field `.model/` lacks; the units add no obligation to the 82 of `.model/`.

Not read, with the reason:

- Row 67 (`component` in a `.spec` file): the new line's kit is `.jsx` (console-design D10, D19); `1-kit/` stays as 0.6.x reads it. Refused as `declaration`.
- Row 46 (If as the root): only Access uses it, and `kit/` has no Access. Refused as `control:form`.
- The nine 0.6.x components `kit/` does not hold: Code, TextLink, LinkButton, InfoCard, Form, ActionButton, Dialog, Tiles, Access. They join `kit/` when a screen calls them; they need Link and Grid (row 3), `href={href}` and a bound variant on a portable kind (row 17), `{children}` in a call's text body (row 31, InfoCard) and row 46. Since records/console-design.md D172 the slice reads the portable kind Link with `href={href}`, and `kit/` holds TextLink, with ExternalLink beside it for an address outside the site.

The rows the extension was planned with, of records/jsx-corpus.md §1:

| Row | Construct | Kit use | IR |
|---|---|---|---|
| 67 | `component Name(args) { ... }` in a `.spec` file, beside the `package`, `part`, `use`, `struct` and `fn` items it skips; the `///` comment above it as the summary | all 25, in `1-kit/entaxis-ui-kit.spec` and its parts `forms.spec`, `layout.spec` | Component; a Parameter per typed argument, `String` as Text and `Bool` as Bool |
| 62 | `children: html` parameter | all 25 | SlotDecl `children`: Block for a Column, Row or Grid body, Inline for a Text or Link body |
| 61 | `{children}` insertion point of a Column, Row or Grid | Form, Dialog, Choice, Stack, Inline, Tiles, Card, Tabs, Tab, Access, Collection | Body of form SlotRef |
| 31 | `{children}` as the run of a Text or Link, or as the text body of a call | Code, Heading, Subheading, Paragraph, Badge, TextLink, LinkButton, TextField, Checkbox, SubmitButton, ActionButton, AccessNotice, Option; InfoCard's Paragraph | Run of form SlotRef |
| 3 | portable kinds Text, Row, Grid and Link (the slice reads Column) | all but the Column roots | Element kind; a Text's body is `Element.text` |
| 17 | expression attribute on a portable kind: `id={id}`, `label={label}`, `variant={language}`, `href={href}` | all 25 | `Element.anchor`, `Semantics.label`, `Appearance.variant`, `Destination.href`. A bound ID needs a literal local ID beside it, which the extension decides |
| 12 | the `role` values `code`, `heading`, `subheading`, `paragraph`, `field`, `checkbox`, `button`, `status`, `dialog`, `choice`, `option`, `collection` | all 25 | Role members |
| 46 | If as the template root | Access | `Component.body` of form Choose |

The controls of IR-6 also need kit source the 0.6.x kit lacks: a `name` on TextField, Checkbox and Choice, `required` on TextField, `value` on Option, and the component NaturalField, written with the portable attributes `name`, `required` and `value` (`Element.field`, `.required`, `.value`). The 0.6.x projection refuses any attribute outside its closed sets (A:166, A:301, UI401), so these cannot join `1-kit/` while 0.6.x users read it. They live in `kit/` (console-design D19), which the extension reads.

## Document kinds (D51 to D58)

Org decision of 2026-12-17 (decision B): ui-web renders the catalog contract `contracts::document` (Document, Section, Block: Paragraph, Bullets, Numbered, Code, Quote, Table; Row; the traits Tabled and Listed) as static pages, through a lowering of a document into this IR and ui-web's one mapping of elements to HTML. The lowering is built at the pin 0078078 (records/console-design.md D70) and writes only instances of the types below; a table's caption (`Block.caption`) is a Caption since the pin d0572a4 (D81), and the tables and lists of Tabled and Listed are the blocks the shared expansion crate spec-document gives at that pin (D82, where D71 refused them), which add no type. Each row is one change, with the 0.6.x source where one exists: `2-web/entaxis-ui-document.spec` (`DocumentNode`, `document_supported`) and `2-web/entaxis-ui-code-web.spec` (`CodeBlock`). Decisions: records/console-design.md D51 to D58.

| Change | Unit | New types and fields | 0.6.x source |
|---|---|---|---|
| Heading levels (D51) | `semantics.spec`, `ir.spec` | `Semantics.level : Option<Binding>`, a constant Natural from 1 to 6; rules `present(level) implies role == Heading` and `headingLevel(level)`; the resolved `Instance.level : Option<Natural>` with `check level >= 1 and level <= 6` and `present(level) implies role == Heading` | `DocumentNode` writes a Text of role `heading` as `h1` and of role `subheading` or `title` as `h2`; `document_supported` admits no other heading. The new kit component `SectionHeading` (id, level, children) is a Text of role heading with `level={level}` |
| Lists (D52) | `ir.spec` | `ElementKind` and `InstanceKind` members OrderedList, UnorderedList and ListItem; a ListItem holds runs (`Element.text`) or children, not both (records/console-design.md D215); rule `listItems(kind, children)`: a list holds list items and a list item is a child of a list | none: `document_supported` admits Text, Link, Row, Column and Grid, and a Collection is a control (`ul` with `list-style: none`), not a list of a document. The new kit components `BulletList` (UnorderedList), `NumberedList` (OrderedList) and `Item` (ListItem) |
| A kept address (D218) | `ir.spec` | `Element.fragment : Option<TextRuns>`, a second ID of the page as it is written; unique in the page and known when it is built, held by the writer | the `id` of an element, which 0.6.x wrote unchanged |
| Quote (D53) | `ir.spec` | `ElementKind` and `InstanceKind` member Quote, which holds runs, not children | none. The new kit component `Quotation` (Quote) |
| Table (D54) | `ir.spec` | `ElementKind` and `InstanceKind` members Table, TableRow, HeaderCell, Cell and Caption; header cells and captions hold runs, not children, and a cell runs or children, not both (records/console-design.md D143); rule `tableParts(kind, children)`: at most one caption, the table's first child, then rows; rows hold header cells and cells. A header cell's scope is no field: it is its row's, col in a row of header cells, else row | none. The new kit components `DataTable` (Table), `TableCaption` (Caption), `TableHeader` (HeaderCell) and `TableCell` (Cell, whose slot is a block since D143, so a cell holds text or kit elements); a screen writes the portable TableRow itself |
| Description lists (D111) | `ir.spec` | `ElementKind` and `InstanceKind` members DescriptionList, DescriptionGroup, DescriptionTerm and DescriptionDetails; a term holds runs, not children, and its details runs or children, not both (records/console-design.md D215); rule `descriptionGroups(kind, children)`: a list holds groups and a group holds terms and details | none. The new kit components `Properties` (DescriptionList), `Property` (DescriptionGroup), `PropertyName` (DescriptionTerm) and `PropertyValue` (DescriptionDetails) |
| Event availability (D116) | `service.spec` | `ServiceEvent.from : List<Text> = []`, the states a transition on the event starts from, refused or not, in the machine's order, with `check unique(from)`; none for a type without a machine | none |
| Brand (D118) | `semantics.spec` | `Role` member Brand: the brand of a page in its Header, its heading of level 1, which a branding overlay's brand fills; no new rule | none |
| Tone info (D119) | `appearance.spec`, `theme.spec` | the tone info beside neutral, ok, warn and error (the comment of the open `toneName`); the colors `info` and `info-surface` of each mode | none |
| Rings (D181) | `ir.spec`, `theme.spec` | `ElementKind` and `InstanceKind` members Ring and RingPart, a part with its `value` and its runs as a Bar; the colors `mark-ok`, `mark-info`, `mark-warn`, `mark-error` and `mark-neutral` of each mode; no new rule | none. The new kit components `RingChart` (Ring) and `RingSlice` (RingPart) |
| A bar in parts (D238) | `ir.spec` | `ElementKind` and `InstanceKind` member Strip, which holds RingParts as a Ring does; no new rule | none. The new kit component `PartsBar` (Strip) |
| A button that copies (D239) | `semantics.spec`, `ir.spec` | the control CopyButton, a Text of role Button whose `value` is the text it copies, with the messages `copied` and `refused` (`text`), both required and no other | none. The new kit component `CopyButton` |
| A fold that is open at first (D241) | `ir.spec` | `Element.opened : Option<Binding>`, on a Column (`present(opened) implies kind == Column`; the writer holds it to a Disclosure), a Bool known when the page is built | none. `Disclosure` and `OpenRow` take `opened` |
| A choice with a first answer (D244) | `ir.spec`, `semantics.spec` | `Element.initial` on a Column too, for a Choice, the value of the option it starts with; `Instance.initial` on the role Choice; the control Choice takes the message `changed` (`label`) | none. `Choice` takes `initial` and `changedMessage` |
| A button that says it is pressed (D245) | `ir.spec` | `Element.pressed : Option<Binding>`, on a Text (`present(pressed) implies kind == Text`; the writer holds it to an ActionButton), a Bool known when the page is built or of the data | none. `ActionButton` takes `pressed` |
| A form that sends itself (D246) | none: `UiEvent` has the member Change; the comment of the rule `raisedEvents` names a form among what raises it | none | none. `Form` takes `onChange` from its call in place of `onSubmit` |
| A choice as a list that opens (D247) | `ir.spec` | `Element.rows` on a Column too (`present(rows) implies kind == Text or kind == Column`; the writer holds it to a TextField, and as 1 to a Choice) | none. `Choice` takes `rows` |
| A field of several lines (D240) | none: `Element.rows` stands since the terminal | none | none. `TextField` takes `rows` |
| The past of a figure (D219) | `ir.spec`, `theme.spec` | `ElementKind` and `InstanceKind` member Line, `Element.points` with the type `Point` and `Instance.points` with the type `ResolvedPoint`; the color `figure-line` of each mode; the rule that a Line alone has points | none. The new kit component `KpiLine` (Line) |
| A track of steps (D220) | none | none: composed of the kinds OrderedList and ListItem, a Label and a Badge | none. The new kit components `StepTrack` and `Step` |
| How long something took, and when it was (D221) | `ir.spec` | `ElementKind` and `InstanceKind` member Time, `Element.since`, `until`, `asOf` and `at`, each a binding, and the same fields of `Instance`, each a Natural; the rules that a Time alone has times, and `since` or `at` | none. The new kit components `Age` and `ClockTime` (Time) |
| A table of figures (D222) | `ir.spec` | `Element.number`, `duration`, `total`, `unit`, `digits` and `sorts`, the enum `Total` with Sum and Largest, and `Instance.figure`; the rules that a Cell alone shows a figure, one of the three and no text beside it, and that a HeaderCell alone sorts | none. The new kit components `FigureCell`, `DurationCell`, `SumCell`, `LargestCell` and `EmptyCell` (Cell) and `SortHeader` (HeaderCell) |
| A table or a list without a row (D225) | `semantics.spec` | the message `empty` of a Table and of a Collection, and the rules that a Collection may have messages and has no other one | none. `emptyMessage` of the kit components `DataTable`, `RowList`, `FieldTable` and `Collection` |
| What a model declares (D235) | `facts.spec`, `ir.spec` | `System`, `Level` and the types they hold, `Declared` with its `ParameterPick`, the form `Declared` of an argument with the field `declared`; the rules that this form names a system and gives no other value, and that no other form names one | none. The new kit components `DeclaredTable`, `RollUpTable` and `DerivedTable` (Table) and `LevelList` (OrderedList) |
| A drawing that a script makes (D236) | `stage.spec`, `ir.spec` | `ElementKind` and `InstanceKind` member Stage, `Element.drawing` with the type `Drawing`; the rules that a Stage alone has a drawing, that it has no children, and that a drawing names its entries and the element that repeats them together | none. No kit component: a page writes the kind `Stage` itself |
| Names in a text from the data (D237) | `ir.spec` | `InlineForm` member Names; the rules that a run of this form reads a binding, and that no resolved run has it | none. A screen file has no word for an inline form |
| The frame of a site (D184) | `theme.spec` | the tokens `size-icon`, `measure-page` and `measure-narrow`; no field and no rule. The hub of D182 and the views of D183 are kit components of the kinds Row and Column | none |
| Menus (D183) | `semantics.spec`, `ir.spec` | the control Menu, a disclosure of links with a label, which closes when the person chooses one or clicks elsewhere; the role of a group as a Disclosure's | none here: the machine `Menu` of `interaction.spec` moves the focus among commands. The new kit component `Menu` |
| Rows that open (D186) | `semantics.spec` | the control Summary, the first part of a Disclosure without a label; the rule that a Disclosure has a label is the writer's now, which refuses one with neither a label nor a Summary, and one with both; a Summary has no label | none. The new kit components `RowList`, `OpenRow` and `RowHead` |
| Rows and their filters (D187) | `semantics.spec`, `ir.spec` | the controls Filtered, Filter and FilterCount and `Element.facet`, on a Filter and on a Text that shows its row's value; a FilterCount has the message `shown` | none. The new kit components `Filtered`, `Filter`, `FilterOption` and `FilterCount`; `Badge` takes `facet` |
| A button outside a form (D188) | none | No field and no rule: a Text of the control ActionButton had the event Press; the slice now reads it | none |
| Inline run forms (D55) | `ir.spec` | `InlineForm` (Plain, Emphasis, Strong, Code, Link); `Run.inline : InlineForm = Plain`, apart from `Run.form`, and `Run.destination : Option<Destination>`, the destination of a Link run, with the rule `(inline == Link) == present(destination)`; the resolved `ResolvedRun.inline` and `ResolvedRun.href : Option<Text>` with `(inline == Link) == present(href)` and `localPageLink(href)` | none: a 0.6.x run (`UiRun`) is plain text with a role, its variant (`ResolvedRun.variant`); `CodeView` colors tokens of a whole listing, no run of a text. No JSX form: the slice reads one-line runs and refuses text beside elements (rows 34, 37) |
| External destinations (D56) | `ir.spec` | `Destination.external : Option<TextRuns>`, an absolute http or https URL; a destination is a route with its argument, an href or an external address, one of them (the rule `present(route) == absent(href)` becomes three); rule `externalLink(external)`; the resolved `Instance.external` and `ResolvedRun.external : Option<Text>`, each beside `href` and never with it, with `externalLink` | `UiNode.href` and `PageNode.href` are local; `document_supported` admits `index.html` and an anchor of the page only, `localPageLink` a document of the site |
| Code language (D57) | `ir.spec` | `Element.language : Option<TextRuns>`, on a Text of role Code, with `present(language) implies kind == Text` and `codeLanguage(semantics, language)`: the role, and `^[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}$`; the resolved `Instance.language : Option<Text>` with `present(language) implies role == Code` and `codeLanguage(language)` | `CodeBlock(id, filename, language, source)` of `2-web/entaxis-ui-code-web.spec` writes the language as a label (`code-lang`) and picks its tokens by it (`code_tokens`: html, json, else the site's); the 0.6.x kit `Code` binds the variant to `language` and the label to `filename`. The new kit `Code` (id, language, children) binds `language={language}`; it takes no filename, which the contract's Code block has none of, and no token is colored |
| Nested page paths (D58) | `page.spec`, `ir.spec` | `Page.file` is page-safe segments joined by `/`, the last a document name: the decided `check count(split(file, "/")) == 1` is gone, and the open `pageFile(file)` is `^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html$`; `localPageLink` names a document of the site from the site's root directory, as `Page.file` does: `^(([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html)?(#[a-zA-Z0-9_.-]*)?$` | a producer's `files` key names a document of the output directory (`index.html`); `DocumentPage` links `theme.css` beside it |
| Closed set of a Choice (D150, D151) | `ir.spec` | `Element.closedSet : Option<TextRuns>`, on a Column, with `present(closedSet) implies kind == Column`: the closed set or enum the members of a Choice belong to, which a member of spec-model/2 names beside its own name (`member{type, name}`), a text or a binding of the data the page fills when it runs; the JSX attribute `closedSet` of a Column, which the kit's Choice takes as `closedSet: Option<Text>` | none: 0.6.x sends spec-model/1's member, its name alone |
| Accessible name of a Disclosure (D152) | `semantics.spec` | `Semantics.accessibleName : Option<TextRuns>`, the name of a Disclosure apart from the label its summary shows, with the open `present(accessibleName) implies control == Disclosure`; the JSX attribute `accessibleName` of a Column, which the kit's Disclosure takes as `accessibleName: Option<Text>` and the console's EventForm fills with the message `{event} {instance}` | none: 0.6.x names a disclosure by its summary alone |
| Availability of a Disclosure (D173) | `ir.spec` | `Element.available : Option<Binding>`, on a Column (`present(available) implies kind == Column`, open; the writer holds it to a Disclosure): whether the disclosure's action is available, a Bool known when the page is built or from the data, beside an Available note it holds (D116); the JSX attribute `available` of a Column, an expression, which the kit's Disclosure takes as `available: Option<Bool>` and the console's EventForm fills with `count(type.states) == 0`; ui-web writes the state `data-available` of the `details` | none: the row of actions and its availability are this line's (D110, D116) |

The heading levels add 1 obligation: `headingLevel`, the value of a binding at check time. The lists add 1: `listItems`, quantifiers over the children and the parent of an element. The quote adds none. The table adds 1: `tableParts`, quantifiers and indexed access. The description lists add 1 (D111): `descriptionGroups`, as `listItems`. The inline runs add 2, both of ResolvedRun: `present`, and `localPageLink`, a text pattern; Run's rule joins its `present` rules. The external destinations add 5: `externalLink`, a text pattern, of Destination, Instance and ResolvedRun, and `absent` of Instance and ResolvedRun. The code language adds 2: `codeLanguage` of Element (a path through `Option` and a text pattern) and of Instance (a text pattern). The nested page paths add none: the two rules they change are open already.

## Tokens (D85)

Every value of a page's look is a token of the IR (records/console-design.md D85, entaxis-ui.md §7). 0.6.x held a theme as `KitTheme` (five colors, `space`, `radius`) and, in the engine, as `UiToken {kind, ref, rgb, face, value}` maps merged in layers (`eui_palette`); the new IR holds a theme as its tokens.

| Change | Unit | New types and fields | 0.6.x source |
|---|---|---|---|
| Token kinds | `appearance.spec` | `TokenKind` gains Border: Color, Spacing, Typography, Radius, Border, Elevation, Motion; and Measure since D112, a length of the layout (`measure-card`, `measure-key`) | `eui_token_ok`'s kinds color, spacing, typography, radius, elevation, motion |
| Token values | `appearance.spec` | `Token` gains one optional field per form of value: `color : Option<Color>`, `units : Option<Natural>` (logical pixels), `face : Option<Text>`, `weight : Option<Natural>`, `leading : Option<Decimal>`, `tracking : Option<Decimal>`, `duration : Option<Duration>`; the decided `check` of its name, lowercase words joined by `-`, and the open `tokenValue`: the fields of its kind and no other, within their bounds | `UiToken.rgb`, `.face`, `.value` (lengths in logical units, motion in ms); `ref` is not mapped: a theme names each token's value |
| Themes as tokens | `appearance.spec` | `Theme {name, scheme, tokens : List<Token>}`: `background`, `surface`, `ink`, `accent`, `on_accent`, `space` and `radius` are gone into its tokens; `check unique(tokens)`, `unique(tokens.name)`; `contrastHolds(tokens)` stays open | `KitTheme`; `ThemePair`'s rule that both modes have one geometry |
| The kit's tokens | `theme.spec` | `kitTheme` and `kitDarkTheme`: the colors `background`, `surface`, `line`, `ink`, `muted`, `accent`, `on-accent` of each mode (`line` and `muted` the mixes of ink into surface the style sheet computed, 24 and 72 %), and the tokens both share: `font-body`, `font-code`, `text-body`, `text-small`, `text-h1` to `text-h6`, `leading-body`, `leading-heading`, `weight-strong`, `space-2xs` to `space-xl`, `radius-sm`, `radius-lg`, `border`, `border-strong`, `elevation-panel`, `motion-fast` | `kit_theme`, `kit_dark_theme` |
| The night look (D86) | `appearance.spec`, `theme.spec`, `page.spec` | `ThemeMode` (Light, Dark, System) and `Page.mode : ThemeMode = System` (Dark since D114); `Page.theme` defaults to `nightTheme`. `theme.spec` holds the kit's theme `night`, `nightTheme` (Dark) and `nightLightTheme` (Light), in place of `kitTheme` and `kitDarkTheme`, with the colors `background`, `surface`, `line`, `ink`, `muted`, `accent`, `on-accent`, `accent-hover`, `control`, `control-line`, `control-hover`, `link`, `focus`, `code-surface`, `code-ink`, `error` of each mode and the shared `font-body`, `font-code`, `text-body`, `text-small`, `text-control`, `text-badge`, `text-h1` to `text-h6`, `leading-body`, `leading-heading`, `weight-heading`, `weight-strong`, `weight-control`, `weight-badge`, `tracking-badge`, `space-2xs`, `space-xs`, `space-sm`, `space-md`, `space-lg`, `space-xl`, `radius-sm`, `radius-md`, `radius-lg`, `border`, `border-strong`, `elevation-panel`, `motion-fast` | `ThemeMode {bright, dark, sys}` and `ThemePreference.mode` of `1-kit/entaxis-ui-appearance.spec` |
| Branding overlay (D99) | `appearance.spec`, `theme.spec` | `Overlay {brand : Option<Text>, logo : Option<Text>` (`Option<Resource>` since D161)`, mode : Option<ThemeMode>, tokens, light, dark : List<Token>}`, decided `unique` of each list and its names, open `brandLogo(brand, logo)`; the Spacing token `size-logo` of `night`, the logo's height | `UiStyles`' layers merged over the platform's by `eui_palette`, a layer's token of another kind refused (UI203); `OrganizationIdentity.name` and `.mark` of `1-kit/entaxis-ui-appearance.spec` |
| Icon and fonts of a brand (D194) | `appearance.spec` | `Overlay.icon : Option<Resource>`, open `brandIcon(icon)`; `Overlay.fonts : List<FontFile>` with `FontFile {family, source : Resource, weight : Natural = 400, heaviest : Option<Natural>, italic : Bool = false}`, decided the family's letters and the least and the largest weight, open `fontsNamed(fonts, tokens)` and `fontSource(source, weight, heaviest)` | none: a 0.6.x face names installed fonts only |
| Tones, key figures (D100) | `appearance.spec`, `theme.spec`; the reader's units of `kit/` | `Appearance.tone : Option<TextRuns>` (neutral, ok, warn, error), open `toneName(tone)`; the colors `ok`, `ok-surface`, `warn`, `warn-surface`, `error-surface` of each mode of `night` and the shared `text-figure`, `weight-figure`; the kit components Badge (with `tone`), KpiRow, Kpi, KpiValue, KpiUnit, KpiLabel and KpiTrend | none: 0.6.x `Badge` has no tone and the kit no figure |
| Tones of live values (D101) | `appearance.spec`; the reader's units of `kit/` | `Appearance.tones : Option<TextRuns>`, a mapping `value=tone, ..., *=tone`; `toneName(tone, tones)`; Badge and KpiTrend take `tones` with the identity of the four tones and `*=neutral` as its default | none |
| The chapter's lengths | `chapter.spec` | `smallSpace` and `largeSpace` name the kit's tokens `space-sm` and `space-lg` (`nightSpaceSm`, `nightSpaceLg` since D86) (0.6.x `space.sm`, `space.lg`: a token name now joins its words with `-`, the name of the page's custom property `--ui-<name>`) | `eui_chapter_definition`'s layout |

Lengths are logical pixels, as 0.6.x writes them. The writer decides `tokenValue` for the tokens of a page's theme and the rule that the two modes of a theme share their geometry, type and motion; since D86 it decides `contrastHolds` too, for the modes a page takes, and holds them to every token its style sheet reads. `ThemeMode` and `Page.mode` add no obligation. The overlay adds 1 (`brandLogo`): 68. The tone adds 1 (`toneName`): 69. The token adds 1 obligation (`tokenValue`); `Theme`'s `contrastHolds` takes the tokens and stays 1.

## Code editor (D129 to D136)

A field of many lines of code for entaxis-studio's editing (its gap 2): its draft is its text, and the markers of a check, each a range of the text with its severity and message, come from the data (records/console-design.md D129 to D133); a read-only view of a source file's lines in spec's highlight classes with the same markers, which the editor can show too (D135); and a draft's first text from the data (D136). The markers and the lines are in the shapes entaxis-studio answers them (D134, D135). 0.6.x has no code editor: `CodeBlock` of `2-web/entaxis-ui-code-web.spec` shows a listing and colors its tokens, and no control edits code.

| Change | Unit | New types and fields | Source |
|---|---|---|---|
| The markers (D129, D130, D134) | `editor.spec` | `Marker {severity : Text, message : Text, span : Option<MarkerSpan>}`, the severity `error`, `warning` or `note` (decided); `MarkerSpan {file : Text, at : Option<MarkerRange>}`; `MarkerRange {line : Natural, column : Natural, endLine : Natural, endColumn : Natural}`, each from 1 (decided), the columns in Unicode code points from the line's start, the end excluded, the range not ending before it starts (decided). A CodeEditor or a CodeView takes a list of `Marker` or of a record type of the same fields, each of a type that fits (other fields unread); a marker without a span or a range, or of another file than the one it names, is not drawn | studio's diagnostic and place (entaxis-studio model2: `schema/studio-data-1.schema.json` `$defs.place`, `src/document.rs` `at`, `ui/studio.spec` `Diagnostic`, `Place`, `Position`); spec's diagnostic at d0572a4: `Severity` (error, warning, note), a `Span` of UTF-8 byte offsets `{file, start, end}`, placed by `spec_repl::show::line_col` as a line and a column from 1 in characters |
| The lines (D135) | `editor.spec` | `CodeRun {text : Text, class : Option<Text>}`, `CodeLine {runs : List<CodeRun>}`; a class is drawn when it is a lowercase name, colored where the theme names it, plain otherwise (decided) | studio's lines (`src/source.rs` `lines`, model2); spec's `spec_syntax::Class` and `spec tokens --json` at d0572a4: keyword, type, field, state, event, instance, call, text, number, comment, operator, punctuation, name |
| The controls (D129, D135, D136) | `semantics.spec`, `ir.spec`; the reader's units of `kit/` | `Control` members CodeEditor (role Field, on a Text, keyed by `field`, labelled, without `required`) and CodeView (role Code, on a Text, named); their messages `heading`, `error`, `warning`, `note` and `marker` (`severity`, `line`, `column`, `message`), a CodeEditor's also `changed` (`label`), each required and no other (decided); a TextField's `changed` alone (decided). `Element.markers`, `.lines`, `.file`, `.tabIndents` and `.initial : Option<Binding>`, each `present` only on a Text (Element's open `present`), and the open `editorAttributes(semantics, markers, tabIndents, lines, file, initial)`: the markers, the lines and the file belong to a CodeEditor or a CodeView, the Tab key to a CodeEditor, a first text to a CodeEditor or a TextField, and a CodeView has lines (paths through `Option`). A parameter of an `Option` type a call leaves out is absent (the Instance check of arguments, decided). The kit components `CodeEditor` and `CodeView` (`kit/CodeEditor.jsx`, `kit/CodeView.jsx`, Text roots) and `TextField`'s `initial` and `changedMessage` | `form_controls` (`1-kit/entaxis-ui-forms.spec`) names a control's key as for TextField; no 0.6.x control holds many lines |
| Its look (D132, D135) | `theme.spec` | the colors `editor-warning`, `editor-note` (the tones of a warning and a note; an error's is `error`), `editor-error-ground`, `editor-warning-ground`, `editor-note-ground` (the grounds of marked code) and `syntax-<class>` of the thirteen classes in each mode; the Spacing token `editor-height` (240), the textarea's least height, which both share | `CodeBlock`'s token colors (`2-web/entaxis-ui-code-web.spec`) by spec's classes |

The markers and the lines add no obligation: the checks of `MarkerRange` and `Marker` compare naturals and texts through record fields, which the checker decides. The control added 1, `editorAttributes`, paths through `Option`, which takes the new fields and stays one; the other rules join checks decided or open before. The tokens add none.

## Studio's kit gaps (D140 onward)

Gaps entaxis-studio found while it rebuilt its screens on the kit (records/console-design.md D140 onward). Units written before keep their meaning.

| Change | Unit | New types and fields | Source |
|---|---|---|---|
| Counts (D140) | `ir.spec` | none: `Binding.expression` holds `count(path)`, spec's built-in `count` of one argument, its path a dependency of the binding | 0.6.x had no expression of a count; spec `docs/contracts.md` §1, Built-in functions |
| Orderings and a tone that follows a count (D141) | `ir.spec`; the reader's units of `kit/` | none for the orderings: `Binding.expression` holds `<`, `<=`, `>` and `>=` and natural literals as operands; `Parameter.default` belongs to a `Value` parameter too (`check default == "" or valueType == "Text" or valueType == "Value"`), and Badge and KpiTrend take `tone : Value = "neutral"`, which their mapping `tones` maps by its text, so a tone follows the Boolean of a comparison | spec `docs/contracts.md` §3, the orderings; 0.6.x had no tone |
| A button's emphasis (D142) | `appearance.spec`; the reader's units of `kit/` | `Appearance.emphasis : Option<TextRuns>`, primary, secondary or quiet, open `emphasisName(emphasis)`; the JSX attribute `emphasis` on a Text; SubmitButton takes `variant : Text = "primary"` and binds it as its emphasis | 0.6.x kit SubmitButton (one look) |
| A form a screen calls (D142) | `ir.spec`; the reader's units of `kit/` | `Call.as : Option<Text>`, the form scope the content a call gives sees, and `Call.events : List<EventBinding> = []`, the Submit it binds on the form its component's body is; decided `unique(events)` and `as != ""`, open `formCall(component, as, events)`; the kit's Form, a Column of control Form with the seven messages of a failed submission | 0.6.x kit Form (`1-kit/`), whose action the IR's EventBinding carries |
| A data cell of kit elements (D143) | `ir.spec`; the reader's unit of `kit/TableCell.jsx` | Cell leaves the kinds whose children are empty: a Cell holds its `text` or its `children`, not both (in the open `tableParts`, which ui-web decides); the portable kind Cell holds nodes in the slice, so TableCell's slot is a Block, a Body of form SlotRef among the Cell's children; a HeaderCell keeps its runs | 0.6.x had no table |
| A use's model of values (D144) | `http.spec`, `page.spec` | `ValueModel = SpecModel1 \| SpecModel2` and `HttpUse.values : ValueModel = SpecModel1`, the model of the tagged values a use's answers, bodies and queries carry; `Page.unknownText : Text = "unknown"` with `check trim(unknownText) != ""`, what the page shows for a value of spec-model/2 nobody knows | spec `docs/contracts.md` §1, spec-model/2 (Values, Canonical text); 0.6.x read no spec-model/2 |
| A whole-number field (D145) | `semantics.spec`, `ir.spec`, `service.spec`; the reader's units of `kit/` and of InputControl | `Control` member IntegerField (role Field, on a Text, keyed by `field`, labelled, without `required`, listed wherever DecimalField is); its messages `empty`, `malformed`, `below` and `above`, each required and no other (decided); `ValueKind` member Int, spec-model/2's whole number, which a service view of spec-model/1 never gives; the kit's IntegerField, which InputControl picks for an input of kind Int | spec `docs/contracts.md` §1, spec-model/2 (`int`, -2^63 to 2^63 - 1); 0.6.x had NaturalField alone |

### Expressions of a binding

`Binding.expression` is spec 0.1's canonical text of an expression a screen writes in braces. The forms, each with what the reader writes, the live program's tree (records/console-design.md §4.2) and the runtime's reading (contracts §3):

| JSX | `Binding.expression` | Live program | Runtime | Since |
|---|---|---|---|---|
| `a.b.c` | `a.b.c`, a dependency | `{"p": [var, "b", "c"]}` | the value the path reaches, unknown past an absent one | D18 |
| `"text"`, `true`, `false`, `2` | the literal | `{"v": text \| bool}`, `{"n": digits}` | the value | D18, D51 |
| a bare name compared | the member | `{"m": name}` | the member | D21, D45 |
| `a == b`, `a != b` | the comparison | `{"eq" \| "ne": [a, b]}` | unknown when a side is; values of different kinds unequal | D18 |
| `count(path)` | `count(path)`, the path a dependency | `{"count": e}`; folded when the list is known when the page is built | the items of a list, also a tagged one, or the entries of a map; unknown for an absent value and every other kind | D140 |
| `present(path)`, `path != absent`; `absent(path)`, `path == absent` | as authored, the path the one dependency | none: folded when the page is built | none: a value of a running service or of its view is refused, since a page holds one absent value for an absent and for an unknown one | D191 |
| `a < b`, `a <= b`, `a > b`, `a >= b` | the ordering; its operands are values, never members | `{"lt" \| "le" \| "gt" \| "ge": [a, b]}`; folded when both sides are known when the page is built | two naturals, also tagged ones, or two tagged durations, compared exactly; unknown for any other pair | D141 |
| `1.5`, an operand of a comparison | the decimal's canonical numeral (contracts §1, Values: the member it names), `1.5` | `{"dec": numeral}`; a comparison with it `"of": "decimal"` | the numeral, as a field of Decimal holds one; a comparison of `of` decimal reads both sides as decimals, a numeral of either model or a tagged decimal, compared exactly; another kind unequal and unordered | D148 |
| `90s`, `1.5s`, `250ms`, an operand of a comparison | the duration's canonical text, its milliseconds, `90000ms`, `1500ms`, `250ms` | `{"dur": digits}`, its milliseconds; a comparison with it `"of": "duration"` | the milliseconds, as a field of Duration of spec-model/1 holds them; a comparison of `of` duration reads both sides as durations, milliseconds, seconds of spec-model/2 or a tagged duration of either model, compared exactly; another kind unequal and unordered | D148 |

## Run host (records/run-host-design.md)

A program run in the page (records/run-host-design.md §2, approved by entaxis-org on 2026-12-18). 0.6.x had no run host, so every type is new and maps no 0.6.x source.

| Unit | Types and fields | Rules |
|---|---|---|
| `run.spec` | `ProgramForm` (Compiled, Interpreted), `RunGrant` {stdio, process, envNames, clock, entropy, listeners, records}, `ListenerTable` (Empty, Served), `RunListener` {name, table}, `ProgramRun` {name, form, program : Resource, grant, args, env : Map<Text, Text>, stdin, listeners, autostart, keep, stopGrace = 10s}, `OutputStream` (Stdout, Stderr, Channel), `OutputLine` {seq, stream, text}, `ApiBase` {use, run, listener}, `RunCommand` (Start, Stop), `ProgramScope` {run, as, body, messages} | open: `identity(seq)` of an `OutputLine`, the key of a log's lines; `runProgram(program)`, a Product program (a Host resource is how adr-0028 binds a secret), which the writer holds until a rule can name a member of `std::core::Placement`; decided: a granted listener for each declared one and back, a granted name for each environment variable, `process` for arguments and environment names, a lower-case listener and run name, `keep` and `stopGrace` above 0, a base on a listener of its run, the five message codes of a scope |
| `live.spec` | `RunState`: the machine of the page's run, its phase Idle, Starting, Running, Stopping, Ended or Failed; `status`, `refusal`, `error`, `output`, `dropped`, `listening`, and `open`, the requirement keys the host admitted open (`admitted`) | `require`: a message in Failed, none and no refusal before the end |
| `ir.spec` | `BodyForm` Program, `Body.program : Option<ProgramScope>` | the form checks gain `absent(program)` and one for Program: open, `present` and `absent` at check time, as their peers |
| `interaction.spec` | `Action.run : Option<ProgramRun>`, `Action.command : Option<RunCommand>` | open: `runAction(transport, run, command, parameters)`, a transport or a run, a command with a run, no parameters on a run (paths through `Option`, `present` and `absent`) |
| `page.spec` | `Page.bases : List<ApiBase>` | decided: one base per use |
| `semantics.spec` | `Role` Log | |

Checked at the pin 81573681: `spec check .model` reports 0 errors and 89 open obligations, of which `runAction`, `runProgram` and `OutputLine`'s `identity(seq)` are this unit's; the Program form's checks share the predicates `present` and `absent` that Body's form checks already count. In a scratch unit beside `.model`, a valid program run, grant, listener and base check, and one probe per rule fails by name (`check-failed`): an ungranted listener, an environment name not granted, a grant of environment names without `process`, arguments without `process`, `keep = 0`, a run name with a space, a base on a listener the run lacks, an upper-case listener, and a scope's message `network`. An environment value that is no text, such as a Resource, is `invalid-value`: the type admits a declared text alone, so no value of another type, a secret's included, reaches `env`, `args` or `stdin`. `spec sim` of a `RunState`: a stop before the start and a start while it starts, runs or stops are refused, a start after the end clears the window, and a failure without a message breaks the invariant.

## Layout computation: the features entaxis-spec needs

Org decision `adr-0040` of 2026-12-17 (replacing `adr-0017`) makes layout computation the Rust library `ui-layout` in writers/layout, read into cir/1 and called from spec units as built-ins; specs get no user functions (`adr-0039`). The feature list below records what a spec-only port would have needed; the library needs from spec only the export of a non-std library's functions as built-ins and the numbers design. The requests they read are the phase 1 IR: the style keys `eui_known_style` admits are the fields of `ui::Layout` and `ui::Size`, except `writing`, of which only horizontal-tb passes; `Variant` is `ui::Variants`, which holds an ancestor and upper bounds but not yet the lower bound `min_width` or the per-branch layout overrides of `Responsive`. Their other records are computation: the resolved box `Layout`, `Child`, `Frame`, `Finding`, `Result`, `Measurement`, `Demand`, `Shares`, `Axis`, `Placement`, `Placed`, the `Fit` and `Graph` records. They carry signed decimals.

| Feature | spec 0.1 today |
|---|---|
| **F** user-defined pure functions with typed parameters and a typed result | built-in calls only; any other call is a predicate obligation |
| **R** record values in expressions: construct, return, compare | values are literals, lists and instance names |
| **L** list functions: `map`, `filter`, `fold`, `range`, indexing, `slice`, `last`, `sum`, `flatten`, `find`, `sort_by`, field projection | `length`, `count`, `first`, `contains`, `append`, `remove`, `unique` |
| **Q** quantifiers `all` and `any` | none |
| **I** bounded iteration: a step repeated a bounded number of times (`fold` over `range`) | none |
| **C** conditional expressions with non-Boolean values, and local bindings (`let`) | `implies` on Booleans; no bindings |
| **N** signed decimals with division, and `min`, `max`, `abs`, `floor`, `ceil`, `round`, `sqrt`; division needs a declared precision (253⅓ in the §6 worked fixture) | Natural and Decimal, never negative, with `+`, `-`, `*` |
| **O** optional values in expressions: `default`, null results, `present` and `absent` evaluated | `present` and `absent` are obligations |
| **M** map lookup by a computed key, `has`, `keys`, `merge`; field access by a computed axis (`box[axis]`), or an axis enum in its place | `put`, `remove`; no lookup |
| **T** text conversion: number to text, `parse_number`, `lower` | `+`, `split`, `trim`, `startsWith`, `endsWith` |
| **S** systems with parameters, measures, objectives (minimize or maximize subject to a constraint over a varied design space), exploration and properties | machines with transitions and `require` |
| **E** tests of functions: examples (arguments and the expected result) and scenarios with expectations | scenarios fire machine events only |

Every function below needs **F** and every fixture needs **E**; the tables name the rest. The fixtures are in `fixtures/layout/`: `entaxis-layout-cases.spec` (cases), `entaxis-layout-edges.spec` (edges), `entaxis-placement-cases.spec` (placement).

### entaxis-ui-layout (3 files, 26 functions)

| Function | Needs | Fixture |
|---|---|---|
| `eui_variant` | R L Q M O | placement: `placement_chapter_case`, `placement_bad_case`; its own examples |
| `eui_variant_valid` | C M O N | placement: `placement_bad_case`; the examples of `eui_variant` |
| `eui_matches_offer` | M O | placement: `placement_chapter_case`; the examples of `eui_variant` |
| `eui_demand` | R M O | cases: `eui_layout_cases`, `eui_sizes` |
| `eui_clamp` | N O | cases: `eui_sizes`; edges: `layout_repeated_caps` |
| `eui_reserve` | C N O | cases: `eui_sizes` (fraction, fixed) |
| `eui_weight` | C O | cases: `eui_weighted`, `eui_sizes` |
| `eui_redistribute` | R L N I | edges: `layout_repeated_caps`; cases: L02, `eui_sizes` |
| `eui_offset` | C N | edges: `layout_single_offset` |
| `eui_positions` | L N C | edges: `layout_single_offset`; cases: stack, column |
| `eui_deficit` | R C N | cases: L03, `eui_layout_codes` (UI102) |
| `eui_unresolved` | R L Q O | cases: L04 in `eui_layout_evidence`, `eui_layout_codes` (UI101) |
| `eui_linear` | R L I N C O | cases: L01 to L03, `eui_sizes` |
| `eui_intrinsic` | C O | cases: `eui_sizes` (hug column) |
| `eui_shared` | R L N C | cases: stack, cross axes in `eui_sizes` |
| `eui_axis` | R C M N | cases: scroll in `eui_sizes`, `eui_layout_codes` (UI100, UI101) |
| `eui_size_valid` | C N O | cases: `eui_layout_codes` (UI100) |
| `eui_child_valid` | L Q N O | cases: `eui_layout_codes` (UI100) |
| `eui_box_problems` | R L C M N O | cases: `eui_layout_codes` (UI100, UI401, UI012) |
| `eui_measured_height` | L N O | cases: wrap in `eui_sizes` |
| `eui_frame` | R L N C O | cases: rtl in `eui_layout_cases` |
| `eui_clip_problems` | R L N C O | cases: `eui_layout_codes` (UI104) |
| `eui_reject_layout` | R N O | cases: `eui_layout_codes` |
| `eui_place_layout` | R L N C | cases: `eui_layout_codes` (UI105), wrap in `eui_sizes` |
| `eui_layout` | R L C O | cases, edges and placement; none reaches its limit of 1024 children (UI106) |
| `eui_snap` | R N | edges: `layout_edges_at_scale` |

### entaxis-ui-placement (11 functions)

It also needs the projection types of `entaxis-ui-engine` (`UiTree`, `UiInstance`), a phase 1 rule package.

| Function | Needs | Fixture |
|---|---|---|
| `eui_units` | M O T N | placement: `placement_bad_case` (missing token) |
| `eui_axis_request` | R M L C T | placement: all three cases |
| `eui_known_style` | M L Q | placement: `placement_bad_case` (UI401) |
| `eui_to_child` | R M L O | placement: all three cases |
| `eui_choose_layout` | L Q C O | placement: `placement_chapter_case`, `placement_bad_case` (UI103) |
| `eui_group_extent` | C O | placement: `placement_bad_case` (UI101) |
| `eui_to_box` | R M O T | placement: all three cases |
| `eui_bad_group` | R | placement: `placement_bad_case` |
| `eui_place_measured` | R L Q C O | placement: `placement_bad_case` (UI105) |
| `eui_place_chosen` | R L Q M C O | placement: all three cases |
| `eui_place_group` | R L Q C | placement: all three cases |

### entaxis-ui-fitting (9 functions, 1 system)

No fixture under `fixtures/layout/` tests it. Its system scenarios do, with `ui-results.spec` and the website's climb page.

| Function | Needs | Test today |
|---|---|---|
| `eui_fit_grid` | R L | `Fit` scenarios tutorial, different-groups |
| `eui_fit_width` | L N C | `Fit` scenarios, through `eui_fit_point` |
| `eui_fit_rows` | L N | `Fit` scenarios, through `eui_fit_point` |
| `eui_fit_point` | R L Q N C | `Fit` scenario trial |
| `eui_fit_start` | R C | `Fit` scenarios climb, impossible |
| `eui_fit_trial` | C N | `Fit` scenario climb |
| `eui_fit_winner` | L C | `Fit` scenarios tutorial, wider |
| `eui_fit_step` | L R C | `Fit` scenario climb |
| `eui_fit_climb` | R L I C O | `Fit` scenarios climb, tutorial, wider, different-groups, impossible |
| system `Fit` | S R O | its six scenarios and the objective `compact` |

### entaxis-ui-graph (7 functions, 1 system)

No fixture under `fixtures/layout/` tests it. Its system scenarios do.

| Function | Needs | Test today |
|---|---|---|
| `graph_limits` | R L Q N C O | `GraphSearch` scenarios measured-labels, unsupported |
| `graph_grid` | R N C | `GraphSearch` scenario projection |
| `graph_clearance` | N C | `GraphSearch` scenarios resize, one-column |
| `graph_fit` | R N C O | `GraphSearch` scenarios resize, one-column, many-columns |
| `graph_center` | R N C O | `GraphSearch` scenarios resize, geometry |
| `graph_arrow` | R N C O | `GraphSearch` scenario geometry |
| `graph_rank` | N C | `GraphSearch` objective `readable` |
| system `GraphSearch` | S R N O | its seven scenarios, the objective `readable` and the property `safe` |

### Requests to entaxis-spec

By the number of functions that need them: **F** (all 53), **C** (36), **R** (34), **N** (32), **O** (32), **L** (28), **M** (12), **Q** (10), **I** (3), **T** (3), **S** (the 2 systems), and **E** for the three fixtures and the systems' scenarios. Division needs a declared precision, as the §6 worked fixture divides into thirds.
