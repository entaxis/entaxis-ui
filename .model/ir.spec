spec 0.3

// The portable view IR (entaxis-ui.md §5): the typed contract between
// authoring and realization. A definition keeps its bindings, branches and
// repetitions; an Instance records one projection of it. Records refer to
// each other by instance name, as spec 0.1 has no record literals.
//
// Conventions of this package:
// - A rule over the values one instance declares is a `check`: `spec check`
//   holds every instance to it. A `require` is a state invariant of the
//   interaction machines (interaction.spec), evaluated by the executors.
// - A rule spec 0.1 cannot decide is a call of a named predicate: an open
//   obligation, with a comment naming the missing language feature.
// - A field optional in 0.6.x is `Option<T>`. A check that reads through it
//   (`semantics.control`) is an open obligation, because a path through
//   `Option<T>` does not resolve in spec 0.1 (`unknown-field`).
package ui;

// A module: the schema it is written in, the capability names its
// components need, the modules it imports, its components, routes and themes.
// One symbol per component and one name per route.
#[seq(56)]
#[rules([
self.schema == "entaxis:ui/1",
spec01::unique(self.components),
spec01::unique(self.routes),
spec01::unique(self.themes),
spec01::unique(map(self.components, |item| item.symbol)),
spec01::unique(map(self.routes, |item| item.name))
])]
struct Module {
    #[default("entaxis:ui/1")]
    schema: String;
    #[default([])]
    features: Set<String>;
    #[default([])]
    imports: List<Module>;
    #[default([])]
    components: List<Component>;
    #[default([])]
    routes: List<Route>;
    #[default([])]
    themes: List<Theme>;
}

// What a component or a slot holds: a block of elements, or inline text
// runs (§4: a string in a label slot becomes a text run).
#[seq(57)]
enum ResultKind { Block, Inline }

// How often a slot may be filled.
#[seq(58)]
enum Cardinality { One, Optional, Many }

// A typed parameter of a component or an action; `valueType` names a host
// type (`ChapterCard`). `default` is the text a call that gives no argument
// binds a Text parameter of a component to, written in its `.jsx` file as
// `name: Text = "text"`; it is empty for a parameter every call gives
// (records/console-design.md D80). A Value parameter, a value of any kind,
// takes a default too, which binds it to that text (D141): a Badge's tone,
// which its mapping maps whatever its kind. A parameter of type `Option<T>`
// takes no argument from a call that gives none and is then absent; an
// attribute bound to it alone is left out (D105).
#[seq(59)]
#[rules([
self.name != "",
self.valueType != "",
self.default == "" || self.valueType == "Text" || self.valueType == "Value"
])]
struct Parameter {
    name: String;
    valueType: String;
    #[default("")]
    default: String;
}

// A slot a component declares (§4, Named slots).
#[seq(60)]
#[rules([
self.name != ""
])]
struct SlotDecl {
    name: String;
    #[default(ResultKind.Block)]
    content: ResultKind;
    #[default(Cardinality.One)]
    cardinality: Cardinality;
}

// A component: its symbol, parameters, slots, result kind and body. The body
// is the locally addressed root of the definition.
// Parameter and slot names are distinct.
// Open: local IDs are unique in the definition and every node is reached
// once from the body (identity, §5). Needs recursion over the nodes a
// body reaches, and paths through `Option`.
#[undeclared]
fn rootedTree(body: Body) -> Bool;

#[seq(61)]
#[rules([
self.symbol != "",
spec01::unique(self.parameters),
spec01::unique(self.slots),
spec01::unique(map(self.parameters, |item| item.name)),
spec01::unique(map(self.slots, |item| item.name)),
all(self.parameters, |p| !spec01::contains(map(self.slots, |item| item.name), p.name)),
rootedTree(self.body)
])]
struct Component {
    symbol: String;
    #[default([])]
    parameters: List<Parameter>;
    #[default([])]
    slots: List<SlotDecl>;
    #[default(ResultKind.Block)]
    result: ResultKind;
    body: Body;
}

// The forms of a body (§5: Body = Element | Call | TextRuns | Choose | Repeat
// | SlotRef, and Query, a live data source, and Program, the scope of a run
// in the page, records/run-host-design.md §2). spec 0.1 has no union of record
// types (`unsupported-union`), and an instance of a refining type does not
// fit a field of the refined type, so a Body is tagged by its form and holds
// the record of that form.
#[seq(62)]
enum BodyForm { Element, Call, TextRuns, Choose, Repeat, SlotRef, Query, Program }

// Open: the record the form names is present and no other. Needs
// `present` and `absent` evaluated at check time.
#[seq(63)]
#[rules([
!(self.form == BodyForm.Element) || spec01::present(self.element) && spec01::absent(self.call) && spec01::absent(self.runs) && spec01::absent(self.choose) && spec01::absent(self.repeat) && spec01::absent(self.slot) && spec01::absent(self.query) && spec01::absent(self.program),
!(self.form == BodyForm.Call) || spec01::present(self.call) && spec01::absent(self.element) && spec01::absent(self.runs) && spec01::absent(self.choose) && spec01::absent(self.repeat) && spec01::absent(self.slot) && spec01::absent(self.query) && spec01::absent(self.program),
!(self.form == BodyForm.TextRuns) || spec01::present(self.runs) && spec01::absent(self.element) && spec01::absent(self.call) && spec01::absent(self.choose) && spec01::absent(self.repeat) && spec01::absent(self.slot) && spec01::absent(self.query) && spec01::absent(self.program),
!(self.form == BodyForm.Choose) || spec01::present(self.choose) && spec01::absent(self.element) && spec01::absent(self.call) && spec01::absent(self.runs) && spec01::absent(self.repeat) && spec01::absent(self.slot) && spec01::absent(self.query) && spec01::absent(self.program),
!(self.form == BodyForm.Repeat) || spec01::present(self.repeat) && spec01::absent(self.element) && spec01::absent(self.call) && spec01::absent(self.runs) && spec01::absent(self.choose) && spec01::absent(self.slot) && spec01::absent(self.query) && spec01::absent(self.program),
!(self.form == BodyForm.SlotRef) || spec01::present(self.slot) && spec01::absent(self.element) && spec01::absent(self.call) && spec01::absent(self.runs) && spec01::absent(self.choose) && spec01::absent(self.repeat) && spec01::absent(self.query) && spec01::absent(self.program),
!(self.form == BodyForm.Query) || spec01::present(self.query) && spec01::absent(self.element) && spec01::absent(self.call) && spec01::absent(self.runs) && spec01::absent(self.choose) && spec01::absent(self.repeat) && spec01::absent(self.slot) && spec01::absent(self.program),
!(self.form == BodyForm.Program) || spec01::present(self.program) && spec01::absent(self.element) && spec01::absent(self.call) && spec01::absent(self.runs) && spec01::absent(self.choose) && spec01::absent(self.repeat) && spec01::absent(self.slot) && spec01::absent(self.query)
])]
struct Body {
    form: BodyForm;
    element: Element?;
    call: Call?;
    runs: TextRuns?;
    choose: Choose?;
    repeat: Repeat?;
    slot: SlotRef?;
    query: Query?;
    program: ProgramScope?;
}

// The primitives an element can be (§6 Primitives, the JSX elements and the
// 0.6.x node kinds), and the blocks of a document (records/console-design.md
// D51 to D58): an ordered or unordered list of list items, a quote, a table
// of an optional caption and rows of header cells and cells; a bar
// list, the bars of label and value pairs in the order given, each as long
// as its value's share of the largest value (D107); a ring of its parts,
// each an arc as long as its value's share of the sum of the values, which
// stands in the middle (D181); a line of the points of a figure's past, which
// lies behind the figure's texts (D219); how long something took or when it
// was (D221); a description list of groups, each a
// name and its value: a description term and its description details (D111);
// and the graph of a state machine (D121).
#[seq(64)]
enum ElementKind { Column, Row, Grid, Stack, Scroll, Text, Heading, Link, Button, Image, Group, Host, OrderedList, UnorderedList, ListItem, Quote, Table, TableRow, HeaderCell, Cell, Caption, BarList, Bar, Ring, RingPart, Line, Time, DescriptionList, DescriptionGroup, DescriptionTerm, DescriptionDetails, Graph }

// An element: its local ID, kind, content, destination, layout request,
// appearance, semantics, event bindings and ordered children. `anchor` binds
// the page-unique ID a caller supplies (a kit component's `id` parameter);
// the resolved Instance takes it, else the local ID. `fragment` is a second
// ID, written as it is: a link from outside the site finds the element by
// it, such as one that an earlier page of the same address gave. It is
// known when the page is built and unique in the page like every ID
// (records/console-design.md D218). `text` holds the runs
// of a Text, Heading, Link, Host, ListItem, Quote, HeaderCell, Cell,
// Caption, DescriptionTerm or DescriptionDetails; a Cell, a ListItem and a
// DescriptionDetails hold runs or children, such as a badge, a form or a
// list (records/console-design.md D143, D215);
// `capability` names the leaf the application supplies for a Host;
// `enabled` binds the availability of a Button, and `available` whether a
// Disclosure's action is available, a Bool known when the page is built
// or from the data: in a row of actions a closed disclosure shows only
// while it is available, and the first available one is the row's primary
// action; one that holds an Available note is available too, and an
// absent or false `available` leaves the notes to say it
// (records/console-design.md D116, D173). `as` names the FormScope a
// form binds for its content (JSX `as="form"`). `field` is the key of a
// control's value in its form's draft (JSX `name`; 0.6.x FormControl.key);
// `required` binds whether a TextField, a NaturalField or a Choice needs a
// value, which it does when absent (the 0.6.x kit TextField is required); a
// DecimalField and a DurationField always need one, written as contracts §1
// reads a decimal or a duration, and take no `required`
// (records/console-design.md D76), nor does an IntegerField, which always
// needs a whole number (D145). An OptionalField's children are the
// control of its value, shown while the person gives one: the control
// whose `field` is `value` in them gives it, and an absent one gives the
// draft no value under the OptionalField's key (records/console-design.md
// D77). A ListField's children are the control of one item, repeated once
// per item the person adds and gone with each one removed: the control whose
// `field` is `item` in each gives that item, in their order (D78). A
// MapField's children are the controls of one entry, repeated as a
// ListField's: the controls whose `field` is `key` and `value` in each give
// that entry, and two entries of one key are refused by name (D79);
// `value` is the value an Option gives its Choice, else its resolved ID
// (0.6.x Choice), the measured value of a meter, a Text of role Meter, and
// the value of a Bar or of a RingPart, each a number written as digits with
// an optional point and digits (D105, D107, D181). `language` names the
// language of a code block, a Text of role Code (records/console-design.md
// D57; 0.6.x CodeBlock `language`). `closedSet` names the closed set or enum the
// members of a Choice belong to, which a member of spec-model/2 names
// beside its own name (spec contracts §1, spec-model/2: `member{type,
// name}`); a Choice without one gives spec-model/1's member, its name
// alone (records/console-design.md D150); one bound to data, such as a
// parameter's enum, is filled when the page runs (D151). `facet` names what
// a Filter chooses rows by, and on a Text that its text is its row's value
// of that facet, one of several when a row has several (D187). `min` and `max`
// bound a meter's range, `low` and `high` its low and high part, and
// `optimum` is its best value, each such a number; an absent one takes the
// browser's default (HTML meter, D105).
// `points` binds the points a Line draws, a list of `Point`
// (records/console-design.md D219). A Line has no children and no label:
// its text is the message `past` of its semantics, filled with the first,
// last, lowest and highest value.
// `since`, `until` and `asOf` bind times of a Time (records/console-design.md
// D221), each milliseconds since 1970 in UTC: how long something took, from
// `since` to `until`, or without an `until` how long it has run, which counts
// on. `asOf` is the time of the answer that holds `since`, by the clock of its
// service; without one the clock of the page counts. `at` binds a time instead,
// which the Time shows by the clock of its reader. A Time has no children, no
// role and no label: its text is what it shows.
// `number` binds the figure a Cell shows, a number or a text that holds one,
// with its `unit` and, when `digits` is given, that many digits after its
// point; `duration` binds a duration instead, in milliseconds, which has its
// own units; `total` says what the figures of the Cell's column in the rows
// that show come to, in one of the last rows of its Table. A figure the data
// does not have shows the message `unknown`, and so does a total of a column
// without one. Below a total stands the message `missing`, filled with how many
// figures are missing, and below the largest one `largest`, as it is no sum. A
// Cell shows one figure, or its runs or children. `sorts` lets the reader of a
// Table sort its rows by the column of a HeaderCell
// (records/console-design.md D222).
// `diagram` is what a Graph draws and marks: a state machine's graph and
// its current node, enabled and taken transitions (graph.spec Diagram,
// records/console-design.md D121). `markers` binds the live list of
// `ui::Marker` (editor.spec) a CodeEditor or a CodeView draws over its
// text, a field of a Query's answer, `lines` the live list of
// `ui::CodeLine` a CodeView shows and a CodeEditor highlights, and `file`
// the file they show, whose markers alone they draw; `tabIndents` a Bool
// known when the page is built: whether the Tab key inserts indentation in
// a CodeEditor, where it moves the focus without it; `initial` the live
// text a TextField's or a CodeEditor's draft takes from the data until the
// person edits it (records/console-design.md D129, D131, D134 to D136).
// `rows` is how many rows a TextField with several lines shows at most, a
// Natural of at least 1; without it a TextField has one line and takes no
// line break (records/terminal-design.md §4).
// `source` is the picture of an Image: a `std::core::Resource` of placement
// Product that the build ships (spec docs/resources.md), whose bytes a
// writer's request carries; ui-web writes an SVG into the page and any other
// image beside it, its bytes as a data URL in a single file, and names it by
// the semantics' label, its text alternative, unless it is decorative
// (records/console-design.md D161). No image comes from an external URL.
// Text, headings, quotes, header cells, captions, bars and the terms of a
// description list hold runs, not children; a data cell, a list item and
// the details of a term hold runs or children, not both (D143, D215);
// images, host leaves and graphs have no children (§4).
// Open: a line, and only a line, draws points (D219). Needs `present`
// evaluated at check time.
// Open: a Time, and only a Time, has times, `since` or `at` and not both
// (D221). Needs `present` evaluated at check time.
// Open: a Cell shows one figure, or its runs or children (D222). Needs
// `present` evaluated at check time.
// Open: a graph, and only a graph, draws a diagram. Needs `present`
// evaluated at check time.
// Open: the rules below read through the optional semantics. Needs paths
// through `Option` in checks. Each predicate stands for the expression
// in its comment.
// kind == Link implies semantics.role == Link
// kind == Button implies semantics.role == Button
// Decorative imagery is explicitly marked, on an image (§7):
// semantics.decorative implies kind == Image
// An image shows the picture of its source, and only an image has one
// (records/console-design.md D161): kind == Image implies
// present(source), and present(source) implies kind == Image. Needs
// `present` evaluated at check time.
// Each control is declared on one kind of primitive, also in an
// unselected branch (controls.spec control_kind):
// semantics.control == Form or semantics.control == Tabs
//   or semantics.control == Tab or semantics.control == Dialog
//   or semantics.control == Disclosure or semantics.control == Menu
//   or semantics.control == Summary
//   or semantics.control == Filtered or semantics.control == Filter
//   or semantics.control == Collection or semantics.control == Choice
//   or semantics.control == OptionalField
//   or semantics.control == ListField
//   or semantics.control == MapField
//   implies kind == Column
// semantics.control == TextField or semantics.control == NaturalField
//   or semantics.control == IntegerField
//   or semantics.control == DecimalField
//   or semantics.control == DurationField
//   or semantics.control == CodeEditor
//   or semantics.control == Checkbox
//   or semantics.control == SubmitButton
//   or semantics.control == ActionButton
//   or semantics.control == AccessNotice or semantics.control == Option
//   or semantics.control == FilterCount
//   implies kind == Text
// A form key belongs to a control that holds a value, `required` to one
// that may lack one, and a value to an option (0.6.x form_controls):
// present(field) implies semantics.control == TextField
//   or semantics.control == NaturalField
//   or semantics.control == IntegerField
//   or semantics.control == DecimalField
//   or semantics.control == DurationField
//   or semantics.control == CodeEditor
//   or semantics.control == Checkbox or semantics.control == Choice
//   or semantics.control == OptionalField
//   or semantics.control == ListField
//   or semantics.control == MapField
// present(required) implies semantics.control == TextField
//   or semantics.control == NaturalField or semantics.control == Choice
// present(value) implies semantics.control == Option
//   or semantics.role == Meter or kind == Bar or kind == RingPart
// A meter's range, parts and best value belong to a meter, which has
// its value and its label (records/console-design.md D105):
// present(min) or present(max) or present(low) or present(high)
//   or present(optimum) implies semantics.role == Meter, and
// semantics.role == Meter implies kind == Text and present(value)
//   and present(semantics.label).
// A language belongs to a code block and names it safely in a class:
// present(language) implies semantics.role == Code, and the language
// is ^[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}$. Also needs `present` evaluated
// at check time and the text of a bound run, known only at run time.
// A form scope belongs to a form, which submits exclusively (§8):
// present(as) implies semantics.control == Form, and each event binding
// of event Submit has concurrency Exclusive. Also needs `present`
// evaluated at check time: both parts hold where `as` is present.
// An element binds only the events its kind raises (Core ES463, corpus
// row 25):
// Submit on a form (semantics.control == Form), Press on a Button or an
// ActionButton, Change on a TextField, a NaturalField, an IntegerField, a
// DecimalField, a DurationField, a CodeEditor, a Checkbox or a Choice.
// The markers, the lines and the file belong to a code editor or a code
// view, the Tab key's indentation to a code editor, and a first text
// from the data to a code editor or a text field
// (records/console-design.md D129, D131, D134 to D136):
// present(markers) or present(lines) or present(file)
//   implies semantics.control == CodeEditor
//   or semantics.control == CodeView;
// present(tabIndents) implies semantics.control == CodeEditor;
// present(initial) implies semantics.control == CodeEditor
//   or semantics.control == TextField;
// a CodeView has lines.
// Also needs `present` evaluated at check time.
// Several lines belong to a text field: present(rows) implies
// semantics.control == TextField. Needs `present` evaluated at check time.
// Open: text, a destination, a capability, `enabled`, `available` and a
// form scope appear only on the kinds that take them. Needs `present`
// evaluated at check time. The writer holds `available` to a
// Disclosure.
// A layout container (§6 Primitives) holds no bare text runs (§4).
// Open: a link or button contains no other interactive control (§4).
// Needs recursion over the descendants of an element, and paths through
// `Option` (Body.element).
// Open: an ordered or unordered list holds list items, and a list item
// is a child of a list (records/console-design.md D52). Needs the parent
// of an element, recursion through the calls, slots, choices and
// repetitions between them, and paths through `Option`.
// Open: a table holds at most one caption, its first child, then rows;
// a row holds header cells and cells; a caption and a row are children
// of a table, a cell of a row (records/console-design.md D54); a cell
// holds runs or children, not both, and none of them is a part of a
// table (D143). Needs the parent of an element, recursion through what
// lies between them, paths through `Option`, `present` evaluated at
// check time and indexed access to list items.
// Open: a bar list holds bars, a bar is a child of a bar list and has
// its value, and a bar list has its label (records/console-design.md
// D107). Needs the parent of an element, recursion through what lies
// between them and paths through `Option`.
// Open: a description list holds description groups, a group holds
// description terms and description details, and each of these is a
// child of its parent (records/console-design.md D111). Needs the
// parent of an element, recursion through the calls, slots, choices
// and repetitions between them, and paths through `Option`.
#[undeclared]
fn linkHasLinkRole(kind: ElementKind, semantics: Semantics?) -> Bool;

#[undeclared]
fn buttonHasButtonRole(kind: ElementKind, semantics: Semantics?) -> Bool;

#[undeclared]
fn decorativeIsImage(kind: ElementKind, semantics: Semantics?) -> Bool;

#[undeclared]
fn imageSource(kind: ElementKind, source: std::core::Resource?) -> Bool;

#[undeclared]
fn containerControlOnColumn(kind: ElementKind, semantics: Semantics?) -> Bool;

#[undeclared]
fn fieldControlOnText(kind: ElementKind, semantics: Semantics?) -> Bool;

#[undeclared]
fn keyedControl(semantics: Semantics?, field: TextRuns?) -> Bool;

#[undeclared]
fn requirableControl(semantics: Semantics?, required: Binding?) -> Bool;

#[undeclared]
fn optionValue(semantics: Semantics?, value: TextRuns?) -> Bool;

#[undeclared]
fn meterParts(kind: ElementKind, semantics: Semantics?, value: TextRuns?, min: TextRuns?, max: TextRuns?, low: TextRuns?, high: TextRuns?, optimum: TextRuns?) -> Bool;

#[undeclared]
fn codeLanguage(semantics: Semantics?, language: TextRuns?) -> Bool;

#[undeclared]
fn formScope(semantics: Semantics?, as: String?, events: List<EventBinding>) -> Bool;

#[undeclared]
fn raisedEvents(kind: ElementKind, semantics: Semantics?, events: List<EventBinding>) -> Bool;

#[undeclared]
fn editorAttributes(semantics: Semantics?, markers: Binding?, tabIndents: Binding?, lines: Binding?, file: Binding?, initial: Binding?) -> Bool;

#[undeclared]
fn severalRows(semantics: Semantics?, rows: Binding?) -> Bool;

#[undeclared]
fn noNestedControl(kind: ElementKind, children: List<Body>) -> Bool;

#[undeclared]
fn listItems(kind: ElementKind, children: List<Body>) -> Bool;

#[undeclared]
fn tableParts(kind: ElementKind, children: List<Body>) -> Bool;

#[undeclared]
fn barParts(kind: ElementKind, children: List<Body>, value: TextRuns?, semantics: Semantics?) -> Bool;

#[undeclared]
fn descriptionGroups(kind: ElementKind, children: List<Body>) -> Bool;

#[seq(65)]
#[rules([
self.id != "",
self.as != "",
spec01::unique(self.children),
spec01::unique(self.events),
!(self.kind == ElementKind.Text || self.kind == ElementKind.Heading || self.kind == ElementKind.Image || self.kind == ElementKind.Host || self.kind == ElementKind.Quote || self.kind == ElementKind.HeaderCell || self.kind == ElementKind.Caption || self.kind == ElementKind.Bar || self.kind == ElementKind.RingPart || self.kind == ElementKind.Line || self.kind == ElementKind.Time || self.kind == ElementKind.DescriptionTerm || self.kind == ElementKind.Graph) || spec01::empty(self.children),
spec01::present(self.diagram) == (self.kind == ElementKind.Graph),
spec01::present(self.points) == (self.kind == ElementKind.Line),
(spec01::present(self.since) || spec01::present(self.at)) == (self.kind == ElementKind.Time),
!spec01::present(self.at) || spec01::absent(self.since),
!(spec01::present(self.until) || spec01::present(self.asOf)) || spec01::present(self.since),
!(spec01::present(self.number) || spec01::present(self.duration) || spec01::present(self.total)) || self.kind == ElementKind.Cell && spec01::empty(self.children) && spec01::absent(self.text),
!spec01::present(self.duration) || spec01::absent(self.number),
!spec01::present(self.total) || spec01::absent(self.number) && spec01::absent(self.duration),
!(spec01::present(self.unit) || spec01::present(self.digits)) || (spec01::present(self.number) || spec01::present(self.total)),
!self.sorts || self.kind == ElementKind.HeaderCell,
linkHasLinkRole(self.kind, self.semantics),
buttonHasButtonRole(self.kind, self.semantics),
decorativeIsImage(self.kind, self.semantics),
imageSource(self.kind, self.source),
containerControlOnColumn(self.kind, self.semantics),
fieldControlOnText(self.kind, self.semantics),
keyedControl(self.semantics, self.field),
requirableControl(self.semantics, self.required),
optionValue(self.semantics, self.value),
meterParts(self.kind, self.semantics, self.value, self.min, self.max, self.low, self.high, self.optimum),
codeLanguage(self.semantics, self.language),
formScope(self.semantics, self.as, self.events),
raisedEvents(self.kind, self.semantics, self.events),
editorAttributes(self.semantics, self.markers, self.tabIndents, self.lines, self.file, self.initial),
severalRows(self.semantics, self.rows),
!spec01::present(self.text) || (self.kind == ElementKind.Text || self.kind == ElementKind.Heading || self.kind == ElementKind.Link || self.kind == ElementKind.Host || self.kind == ElementKind.ListItem || self.kind == ElementKind.Quote || self.kind == ElementKind.HeaderCell || self.kind == ElementKind.Cell || self.kind == ElementKind.Caption || self.kind == ElementKind.Bar || self.kind == ElementKind.RingPart || self.kind == ElementKind.DescriptionTerm || self.kind == ElementKind.DescriptionDetails),
!spec01::present(self.destination) || (self.kind == ElementKind.Link || self.kind == ElementKind.Host),
!spec01::present(self.capability) || self.kind == ElementKind.Host,
!spec01::present(self.language) || self.kind == ElementKind.Text,
!spec01::present(self.closedSet) || self.kind == ElementKind.Column,
!spec01::present(self.markers) || self.kind == ElementKind.Text,
!spec01::present(self.tabIndents) || self.kind == ElementKind.Text,
!spec01::present(self.lines) || self.kind == ElementKind.Text,
!spec01::present(self.file) || self.kind == ElementKind.Text,
!spec01::present(self.initial) || self.kind == ElementKind.Text,
!spec01::present(self.rows) || self.kind == ElementKind.Text,
!spec01::present(self.enabled) || self.kind == ElementKind.Button,
!spec01::present(self.available) || self.kind == ElementKind.Column,
!spec01::present(self.as) || self.kind == ElementKind.Column,
!(self.kind == ElementKind.Column || self.kind == ElementKind.Row || self.kind == ElementKind.Grid || self.kind == ElementKind.Stack || self.kind == ElementKind.Scroll) || all(self.children, |c| c.form != BodyForm.TextRuns),
noNestedControl(self.kind, self.children),
listItems(self.kind, self.children),
tableParts(self.kind, self.children),
barParts(self.kind, self.children, self.value, self.semantics),
descriptionGroups(self.kind, self.children)
])]
struct Element {
    id: String;
    kind: ElementKind;
    anchor: Binding?;
    fragment: TextRuns?;
    text: TextRuns?;
    destination: Destination?;
    capability: String?;
    enabled: Binding?;
    available: Binding?;
    as: String?;
    field: TextRuns?;
    required: Binding?;
    value: TextRuns?;
    language: TextRuns?;
    closedSet: TextRuns?;
    facet: TextRuns?;
    min: TextRuns?;
    max: TextRuns?;
    low: TextRuns?;
    high: TextRuns?;
    optimum: TextRuns?;
    diagram: Diagram?;
    points: Binding?;
    since: Binding?;
    until: Binding?;
    asOf: Binding?;
    at: Binding?;
    number: Binding?;
    duration: Binding?;
    total: Total?;
    unit: TextRuns?;
    digits: Binding?;
    #[default(false)]
    sorts: Bool;
    markers: Binding?;
    tabIndents: Binding?;
    lines: Binding?;
    file: Binding?;
    initial: Binding?;
    rows: Binding?;
    source: std::core::Resource?;
    layout: Layout?;
    appearance: Appearance?;
    semantics: Semantics?;
    #[default([])]
    events: List<EventBinding>;
    #[default([])]
    children: List<Body>;
}

// A registered application route (§2: the chapter route resolves a chapter
// ID through the application's route table).
#[seq(66)]
#[rules([
self.name != "",
self.parameter != ""
])]
struct Route {
    name: String;
    #[default("id")]
    parameter: String;
}

// Where a link goes: a registered route with its argument binding, a local
// page link, or an external address outside the site
// (records/console-design.md D56); a link and an address are literal or
// bound.
// Open: a route with its argument, an href or an external address, one
// of them. Needs `present` and `absent` evaluated at check time.
// Open: an href is a document of the site, named from the site's root
// directory as Page.file is, an anchor of the page, or both,
// ^(([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html)?(#[a-zA-Z0-9_.-]*)?$
// (page.spec supported_node; records/console-design.md D58), or a file
// the build ships beside them, named so, ^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+([.][a-zA-Z0-9_-]+)+$
// and no `.html` document, which is the path of a std::core::Resource of
// placement Product (D108); and an external address an absolute http or
// https URL, a local server's among them, whose host [::1] is the one
// IPv6 address it names (D108),
// ^https?://([A-Za-z0-9-]+([.][A-Za-z0-9-]+)*|\[::1\])(:[0-9]{1,5})?([/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\[\]-]*)?$.
// Needs paths through `Option` (the address is an Option of TextRuns)
// and the text of a bound run, known only at run time.
#[undeclared]
fn localPageLink(href: TextRuns?) -> Bool;

#[undeclared]
fn externalLink(external: TextRuns?) -> Bool;

#[seq(67)]
#[rules([
spec01::present(self.route) == spec01::present(self.argument),
!spec01::present(self.route) || spec01::absent(self.href) && spec01::absent(self.external),
!spec01::present(self.href) || spec01::absent(self.external),
spec01::present(self.route) || spec01::present(self.href) || spec01::present(self.external),
localPageLink(self.href),
externalLink(self.external)
])]
struct Destination {
    route: Route?;
    argument: Binding?;
    href: TextRuns?;
    external: TextRuns?;
}

// A typed argument of a call, an action or a message: the parameter it fills
// and its value, a literal text (`id="console"`), a binding
// (`label={type.name}`) or, for a call, a message filled when the page is
// built (`label={itemLabel(label: label)}`, records/console-design.md D83).
// Literal and bound values are distinct forms, so a literal needs no
// escaping and its span is the quoted text (records/jsx-corpus.md, decision
// 4). Tagged as Body is.
//
// An argument of a page gives an entry's parameter the model's records too
// (records/page-values-design.md §2.2, records/console-design.md D170):
// Record gives a parameter of a record type the one instance `record`
// names, and Instances gives a parameter of type `List<T>` every instance of
// exactly the record type `T`, in the model's order; it names nothing.
// `record` is a text, the instance's name as a unit writes it: spec 0.1 has
// no type for a reference to an instance of any type, so the writer holds
// the name to an instance of the parameter's type and refuses any other by
// name. No JSX form writes these two: a page is library source
// (`page.spec`), and a call, an action and a message take the other three.
// `filter` leaves records out of Instances (records/console-design.md D185):
// a binding with a Boolean result that reads one record under the name
// `record`, `record.status == Open`. The parameter takes the records it is
// true for. `order` puts them in order (D189): its first key decides, the
// next one among the records that are equal by it, and the model's order
// among the rest.
// Declared gives a parameter of type `ui::System` or `ui::Level` one system
// of the model as it is declared, and a parameter of a list of them every
// system that `declared` names, in its order (facts.spec,
// records/console-design.md D235). No other form names one.
#[seq(68)]
enum ArgumentForm { Literal, Binding, Message, Record, Instances, Declared }

// Open: the value the form names is present and no other. Needs
// `present` and `absent` evaluated at check time.
#[seq(69)]
#[rules([
self.parameter != "",
!(self.form == ArgumentForm.Literal) || spec01::present(self.literal) && spec01::absent(self.value) && spec01::absent(self.message) && spec01::absent(self.record) && spec01::absent(self.filter),
!(self.form == ArgumentForm.Binding) || spec01::present(self.value) && spec01::absent(self.literal) && spec01::absent(self.message) && spec01::absent(self.record) && spec01::absent(self.filter),
!(self.form == ArgumentForm.Message) || spec01::present(self.message) && spec01::absent(self.literal) && spec01::absent(self.value) && spec01::absent(self.record) && spec01::absent(self.filter),
!(self.form == ArgumentForm.Record) || spec01::present(self.record) && spec01::absent(self.literal) && spec01::absent(self.value) && spec01::absent(self.message) && spec01::absent(self.filter),
!(self.form == ArgumentForm.Instances) || spec01::absent(self.literal) && spec01::absent(self.value) && spec01::absent(self.message) && spec01::absent(self.record),
!(self.form == ArgumentForm.Record) || self.record != "",
!(self.form != ArgumentForm.Instances) || self.order == [],
!(self.form == ArgumentForm.Declared) || self.declared != [] && spec01::absent(self.literal) && spec01::absent(self.value) && spec01::absent(self.message) && spec01::absent(self.record) && spec01::absent(self.filter),
!(self.form != ArgumentForm.Declared) || self.declared == [],
spec01::unique(self.declared),
spec01::unique(map(self.declared, |item| item.key))
])]
struct Argument {
    parameter: String;
    form: ArgumentForm;
    literal: String?;
    value: Binding?;
    message: Message?;
    record: String?;
    filter: Binding?;
    #[default([])]
    order: List<OrderKey>;
    #[default([])]
    declared: List<Declared>;
}

// One key the records of an argument are in order by: `by` reads one record
// under the name `record`, as a filter does, and gives a Boolean, a text, a
// natural, a decimal or a duration. False stands before true, a text by its
// characters and a number by its size; `descending` turns that around.
#[seq(70)]
struct OrderKey {
    by: Binding;
    #[default(false)]
    descending: Bool;
}

// The content a call supplies for one slot of the component it calls.
#[seq(71)]
#[rules([
self.slot != "",
spec01::unique(self.content)
])]
struct SlotFill {
    slot: String;
    #[default([])]
    content: List<Body>;
}

// A call of another component, or an application's previously checked
// subtree (JSX Include). `key` identifies the instance among its siblings.
// A call of a component whose body is a form binds that form's scope and
// its submission (records/console-design.md D142): `as` names the
// FormScope the content it gives sees, and `events` the action it submits,
// so a screen binds a form without writing its element (JSX
// `<Form as="run" onSubmit={action(...)}>`).
// Open: a call binds a scope and events only on a component whose body
// is one element, a form (semantics.control == Form) that binds neither
// of its own; it binds Submit once, with its scope, exclusively (§8).
// Needs paths through `Option` (Body.element, Element.semantics) and
// `present` evaluated at check time.
// One argument per parameter of the called component, or none for a
// parameter with a default (D80) or of type `Option<T>`, which a call
// that gives no argument leaves absent (D105), and slot fills that name
// its declared slots, each singleton slot once and every required slot
// filled (§4).
#[undeclared]
fn formCall(component: Component, as: String?, events: List<EventBinding>) -> Bool;

#[seq(72)]
#[rules([
spec01::unique(self.arguments),
spec01::unique(self.slots),
spec01::unique(self.events),
self.as != "",
formCall(self.component, self.as, self.events),
all(self.arguments, |a| spec01::contains(map(self.component.parameters, |item| item.name), a.parameter)),
all(self.component.parameters, |p| spec01::count(map(self.arguments, |item| item.parameter), p.name) == spec01::natural(1) || (p.default != "" || spec01::startsWith(p.valueType, "Option<")) && spec01::count(map(self.arguments, |item| item.parameter), p.name) == spec01::natural(0)),
all(self.slots, |f| spec01::contains(map(self.component.slots, |item| item.name), f.slot)),
all(self.component.slots, |s| !(s.cardinality != Cardinality.Many) || spec01::count(map(self.slots, |item| item.slot), s.name) <= spec01::natural(1)),
all(self.component.slots, |s| !(s.cardinality == Cardinality.One) || spec01::count(map(self.slots, |item| item.slot), s.name) >= spec01::natural(1))
])]
struct Call {
    #[default("")]
    id: String;
    component: Component;
    #[default([])]
    arguments: List<Argument>;
    #[default([])]
    slots: List<SlotFill>;
    key: Binding?;
    as: String?;
    #[default([])]
    events: List<EventBinding>;
}

// Ordered text content (§4): literals, bindings, localized messages and the
// content of an inline slot, in reading order. A text value that may be
// literal or bound (an href, a variant) is TextRuns too.
#[seq(73)]
#[rules([
spec01::nonempty(self.runs)
])]
struct TextRuns {
    runs: List<Run>;
}

// The forms of a run (§5: Literal | Binding | Message, and SlotRef for the
// inline slot a component's text shows, as `<Text>{children}</Text>` of the
// kit), tagged as Body is.
#[seq(74)]
enum RunForm { Literal, Binding, Message, SlotRef }

// How a run shows inline (records/console-design.md D55): Plain text, or
// Emphasis, Strong, Code, or a Link to the run's destination. It is apart
// from the run's form, which says where its text comes from, so a binding or
// a slot's content may be emphasized. A document's text comes as such runs,
// never as markup: a literal holding `*`, `_`, a backquote, `[`, `<` or `\`
// is text with those characters.
#[seq(75)]
enum InlineForm { Plain, Emphasis, Strong, Code, Link }

// Open: the value the form names is present and no other. Needs
// `present` and `absent` evaluated at check time.
// Open: a link run goes to its destination, and no other run has one.
#[seq(76)]
#[rules([
!(self.form == RunForm.Literal) || spec01::present(self.literal) && spec01::absent(self.binding) && spec01::absent(self.message) && spec01::absent(self.slot),
!(self.form == RunForm.Binding) || spec01::present(self.binding) && spec01::absent(self.literal) && spec01::absent(self.message) && spec01::absent(self.slot),
!(self.form == RunForm.Message) || spec01::present(self.message) && spec01::absent(self.literal) && spec01::absent(self.binding) && spec01::absent(self.slot),
!(self.form == RunForm.SlotRef) || spec01::present(self.slot) && spec01::absent(self.literal) && spec01::absent(self.binding) && spec01::absent(self.message),
(self.inline == InlineForm.Link) == spec01::present(self.destination)
])]
struct Run {
    form: RunForm;
    literal: String?;
    binding: Binding?;
    message: Message?;
    slot: SlotRef?;
    #[default(InlineForm.Plain)]
    inline: InlineForm;
    destination: Destination?;
}

// A localized message with named typed arguments, so translators can reorder
// phrases (§4). `key` names the message's text: a Text in scope, a
// parameter of the component, whose value is its default or a caller's
// argument. The text's placeholders, each a name in braces (`{label}`, an
// identifier), are filled by the arguments of those names when the page is
// built; a text holds no other brace (records/console-design.md D83). An
// argument may be live, such as a field of a row: the message is then a
// text the page shows, an accessible name or a text run, whose placeholder
// the runtime fills for each row, never a value (D146).
#[seq(77)]
#[rules([
self.key != "",
spec01::unique(self.arguments),
spec01::unique(map(self.arguments, |item| item.parameter))
])]
struct Message {
    key: String;
    #[default([])]
    arguments: List<Argument>;
}

// A message the runtime shows when it meets a case that its element or its
// Query names (records/console-design.md D83): `code` names the case (an
// entry a decimal field does not take, `negative`; a key a map's entries
// hold twice, `duplicate`; an answer of an HTTP status, `http`) and `text`
// is the message, known when the page is built, whose placeholders, as a
// Message's text holds them, the runtime fills with the machine values of
// the case: a label, the entry as a JSON text, a position, a status, a code.
// Those stay untranslated; the words around them are the IR's.
#[seq(78)]
#[rules([
self.code != ""
])]
struct MessageText {
    code: String;
    text: TextRuns;
}

// A conditional: only the chosen branch is evaluated, and an absent branch
// contributes no item or gap (§4, Dynamic composition).
#[seq(79)]
struct Choose {
    predicate: Binding;
    thenBody: Body;
    elseBody: Body?;
}

// How a repetition keys its items: by a declared identity of the item, the
// field path `key`, or by the item's position in the list, its index from 0.
// A key never takes a value that can repeat. An identity is the item itself
// in a list its owner declares `unique`, or a field its record type declares
// with `check identity(<field>)` (service.spec), an open obligation: that no
// two items of a list share the field needs a rule over each list that holds
// the records; a rule over all instances of the type is another rule.
// A position is no stable key (§5): a stateful or actionable node keeps
// neither its draft nor its focus when the list moves, so a live list keyed
// by position holds none.
#[seq(80)]
enum RepeatKey { Identity, Index }

// A keyed repetition. A repeated stateful or actionable node needs a stable
// key unique among its siblings (§4).
// Open: a key by identity names its path and a key by position none.
// Needs `present` and `absent` evaluated at check time.
#[seq(81)]
#[rules([
self.item != "",
!(self.keyBy == RepeatKey.Identity) || spec01::present(self.key),
!(self.keyBy == RepeatKey.Index) || spec01::absent(self.key)
])]
struct Repeat {
    collection: Binding;
    item: String;
    #[default(RepeatKey.Identity)]
    keyBy: RepeatKey;
    key: Binding?;
    body: Body;
}

// A place in a component's body where a slot's content appears.
#[seq(82)]
#[rules([
self.name != ""
])]
struct SlotRef {
    name: String;
}

// A live data source: `body` is a template filled from the answers of the
// query use `source`, whose inputs the arguments supply, under the scope
// named `as`, a Loaded<T> with T the use's answer. A binding is live when
// its root is a Query scope, a form scope (Element.as) or the item of a
// live repetition; every other binding is resolved at production.
// `messages` are the texts of the scope's `error` when a read fails
// (records/console-design.md D83): `http` (placeholders `status`, `code`,
// `error`) for an answer of a status other than 2xx with the API's error
// body, `httpText` (`status`, `text`) for one with another body,
// `httpEmpty` (`status`) for one without a body, `network` (`reason`) when
// no answer arrives, `answer` (`detail`) for an answer that breaks its
// declared type and `input` (`detail`) for a request the page cannot build.
// One argument per input of the use, named by its fields.
#[seq(83)]
#[rules([
self.source.query,
self.as != "",
spec01::unique(self.arguments),
spec01::unique(self.messages),
spec01::unique(map(self.messages, |item| item.code)),
all(self.messages, |m| m.code == "http" || m.code == "httpText" || m.code == "httpEmpty" || m.code == "network" || m.code == "answer" || m.code == "input"),
all(self.arguments, |a| spec01::contains(self.source.fields, a.parameter)),
all(self.source.fields, |f| spec01::count(map(self.arguments, |item| item.parameter), f) == spec01::natural(1))
])]
struct Query {
    source: HttpUse;
    #[default([])]
    arguments: List<Argument>;
    as: String;
    body: Body;
    #[default([])]
    messages: List<MessageText>;
}

// A host expression retained until the instance has its inputs: the
// expression text, its result type and the snapshot fields it reads. A
// reader without a model gives `resultType` only where the position fixes
// it (a test is Bool, a repetition's collection a List); absent, the writer
// types the expression against the model. The text is spec 0.1's canonical
// text of the forms a screen writes (records/ir-mapping.md, Expressions of
// a binding): a field path, a text, natural or Boolean literal, a member,
// `==` and `!=`, `count(path)`, the number of items of a list or
// entries of a map (records/console-design.md D140), `count(path, value)`, of
// the items that equal the value (D178), `present(path)` and
// `absent(path)`, whether a value is there, which `!=` and `==` beside the
// literal `absent` ask too (D191), and the orderings `<`,
// `<=`, `>` and `>=` (D141), and a decimal and a duration literal as an
// operand of a comparison, in their canonical texts: `1.5`, and `1500ms`
// for the `1.5s` a screen writes (D148).
#[seq(84)]
#[rules([
self.expression != "",
self.resultType != "",
spec01::unique(self.dependencies)
])]
struct Binding {
    expression: String;
    resultType: String?;
    #[default([])]
    dependencies: List<String>;
}

// The kinds of a resolved instance: the element kinds, a host slot and an
// embedded component instance (0.6.x page Card).
#[seq(85)]
enum InstanceKind { Column, Row, Grid, Stack, Scroll, Text, Heading, Link, Button, Image, Group, Host, OrderedList, UnorderedList, ListItem, Quote, Table, TableRow, HeaderCell, Cell, Caption, BarList, Bar, Ring, RingPart, Line, Time, DescriptionList, DescriptionGroup, DescriptionTerm, DescriptionDetails, Graph, Slot, Card }

// One resolved text run: the definition node it came from, its presentation
// variant, its text, how it shows inline and, for a link, its resolved local
// address or its external address (Run.inline, Run.destination).
// Open: a link run has one address, local or external, and no other run
// has one. Needs `present` and `absent` evaluated at check time.
// A local address is a document of the site, an anchor of the page, or
// both, ^(([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html)?(#[a-zA-Z0-9_.-]*)?$,
// or a file beside them (Destination), written without groups:
// page-safe segments joined by `/`, the last a `.html` document or a
// file name of page-safe parts joined by `.`.
// An external address is an absolute http or https URL (Destination):
// a host of dot-separated labels of letters, digits and `-` or [::1], an
// optional port of one to five digits, then an optional path, query or
// fragment.
#[seq(86)]
#[rules([
self.node != "",
spec01::length(self.text) <= spec01::natural(16384),
(self.inline == InlineForm.Link) == (spec01::present(self.href) || spec01::present(self.external)),
!spec01::present(self.href) || spec01::absent(self.external),
self.href == "" || spec01::matches(self.href, "#[a-zA-Z0-9_.-]*") || (spec01::matches(self.href, "[a-zA-Z0-9_/-]+[.]html") || spec01::matches(self.href, "[a-zA-Z0-9_/-]+[.]html#[a-zA-Z0-9_.-]*") || spec01::matches(self.href, "[a-zA-Z0-9_/-]+[.][a-zA-Z0-9_.-]+") && !spec01::contains(self.href, "..") && !spec01::endsWith(self.href, ".")) && !spec01::startsWith(self.href, "/") && !spec01::contains(self.href, "//") && !spec01::contains(self.href, "/."),
spec01::matches(self.external, "https?://[A-Za-z0-9.-]+") || spec01::matches(self.external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}") || spec01::matches(self.external, "https?://[A-Za-z0-9.-]+[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") || spec01::matches(self.external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") || spec01::matches(self.external, "https?://\\[::1\\]") || spec01::matches(self.external, "https?://\\[::1\\]:[0-9]{1,5}") || spec01::matches(self.external, "https?://\\[::1\\][/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") || spec01::matches(self.external, "https?://\\[::1\\]:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*"),
all(spec01::split(spec01::replace(spec01::afterFirst(self.external, "://"), "[:/?#].*", ""), "."), |l| spec01::matches(l, "[A-Za-z0-9-]+") || spec01::startsWith(spec01::afterFirst(self.external, "://"), "[::1]"))
])]
struct ResolvedRun {
    node: String;
    #[default("")]
    variant: String;
    text: String;
    #[default(InlineForm.Plain)]
    inline: InlineForm;
    href: String?;
    external: String?;
}

// A point of a figure's past (records/console-design.md D219): when, and the
// value it had then. `at` is a number, a duration, or a text that holds one, a
// date or a time with its zone (RFC 3339), the points of one line of one of
// these; `value` is a number or a duration, or a text that holds one, also one
// below 0. A point without a value is a gap: nothing was measured, which is
// not 0. A Line binds a list of them (Element.points), in any order, and a
// type of the same fields fits, its other fields unread.
#[seq(148)]
struct Point {
    at: Any;
    value: Any?;
}

// A point of a resolved line, its time and its value as they are written; the
// points of an instance are in the order of their time.
#[seq(149)]
#[rules([
self.at != "",
self.value != ""
])]
struct ResolvedPoint {
    at: String;
    value: String?;
}

// What a total says of the figures of its column in the rows that show: their
// sum, or the largest of them (Element.total).
#[seq(150)]
enum Total { Sum, Largest }

// Route intent, independent of the web address.
#[seq(87)]
#[rules([
self.id != ""
])]
struct RouteIntent {
    route: Route;
    id: String;
}

// An action of a resolved instance: the event that takes it, its name and the
// values of its arguments, by parameter. `stroke` names the one key that
// takes it on a target with keys: a printable character, or `up`, `escape`
// or `ctrl-r` (records/terminal-design.md §4).
#[seq(147)]
#[rules([
self.action != "",
self.stroke != ""
])]
struct ResolvedAction {
    #[default(UiEvent.Press)]
    event: UiEvent;
    action: String;
    #[default({})]
    arguments: Map<String, Any>;
    stroke: String?;
}

// A resolved instance (§5 Instance): the result of one projection for one
// input and state revision. `path` is the instance path, `id` the local ID
// unique in its page, `name` the accessible name, `content` the resolved runs
// in reading order, `href` the resolved local address of the destination
// and `external` its external address.
// `field`, `required` and `value` are the resolved form key, requirement and
// option value of Element, `value` also a meter's or a bar's value; `level`
// the resolved level of a heading (Semantics.level); `language` the
// resolved language of a code block (Element.language); `min`, `max`,
// `low`, `high` and `optimum` the resolved numbers of a meter; `points` the
// resolved points of a line; `since`, `until`, `asOf` and `at` the resolved
// times of a Time; `figure` is true for a Cell whose content is a figure or a
// total.
// `actions` are what its events take, `tone` the resolved tone of Appearance,
// `initial` the first text of a field's draft and `rows` how many rows a
// text field with several lines shows at most: a field without `rows` has
// one line and takes no line break.
// A control's role, name and content (controls.spec control_shape).
// A form key, a requirement and an option value on the controls that
// take them (0.6.x form_controls).
// A heading's level is 1 to 6 (HTML h1 to h6).
// Open: needs `present` evaluated at check time.
// Open: an ID is unique in its page and the page is at most sixteen
// levels deep; a form or dialog holds no second one; tabs and options
// are the direct children of one tab set or choice and have distinct
// names (page.spec valid_page, controls.spec control_group). Needs
// recursion over the descendants of an instance.
// The local ID is a page-safe name.
// An href is a site-local document or an anchor of the page (page.spec,
// entaxis-ui.spec eui_valid_chapter), as ResolvedRun.href.
// An external address is an absolute http or https URL, as
// ResolvedRun.external.
// A code block's language is safe in a class.
// Open: a chapter link is available, its path is [chapters, id, open],
// its title run equals its name and its runs are label, title, body,
// secondary (eui_valid_chapter). Needs indexed access to list items and
// paths through `Option` (destination.route).
#[undeclared]
fn validPage(children: List<Instance>) -> Bool;

#[undeclared]
fn controlGroups(control: Control?, children: List<Instance>) -> Bool;

#[undeclared]
fn validChapter(kind: InstanceKind, path: List<String>, content: List<ResolvedRun>, name: String, destination: RouteIntent?) -> Bool;

#[seq(88)]
#[rules([
self.id != "",
spec01::nonempty(self.path),
spec01::unique(self.children),
spec01::unique(self.content),
!(self.kind == InstanceKind.Text || self.kind == InstanceKind.Slot || self.kind == InstanceKind.Card || self.kind == InstanceKind.Quote || self.kind == InstanceKind.HeaderCell || self.kind == InstanceKind.Caption || self.kind == InstanceKind.Bar || self.kind == InstanceKind.RingPart || self.kind == InstanceKind.DescriptionTerm) || spec01::empty(self.children),
!(self.kind == InstanceKind.Link) || self.role == Role.Link,
!(self.control == Control.Form || self.control == Control.Tabs || self.control == Control.Tab || self.control == Control.OptionalField || self.control == Control.ListField || self.control == Control.MapField || self.control == Control.Disclosure || self.control == Control.Menu) || self.role == Role.Group,
!(self.control == Control.Collection) || self.role == Role.Collection,
!(self.control == Control.Dialog) || self.role == Role.Dialog,
!(self.control == Control.Choice) || self.role == Role.Choice,
!(self.control == Control.Option) || self.role == Role.Option,
!(self.control == Control.TextField || self.control == Control.NaturalField || self.control == Control.IntegerField || self.control == Control.DecimalField || self.control == Control.DurationField || self.control == Control.CodeEditor) || self.role == Role.Field && spec01::trim(self.name) != "",
!(self.control == Control.Checkbox) || self.role == Role.Checkbox,
!(self.control == Control.SubmitButton || self.control == Control.ActionButton) || self.role == Role.Button,
!(self.control == Control.AccessNotice) || self.role == Role.Status,
!(self.control == Control.CodeView) || self.role == Role.Code && spec01::trim(self.name) != "",
!(self.control == Control.Form || self.control == Control.Tabs || self.control == Control.Tab || self.control == Control.Dialog || self.control == Control.Disclosure || self.control == Control.Menu || self.control == Control.Choice || self.control == Control.OptionalField || self.control == Control.ListField || self.control == Control.MapField) || self.kind == InstanceKind.Column && spec01::trim(self.name) != "" && spec01::nonempty(self.children),
!(self.control == Control.Collection) || self.kind == InstanceKind.Column && spec01::trim(self.name) != "",
!(self.control == Control.TextField || self.control == Control.NaturalField || self.control == Control.IntegerField || self.control == Control.DecimalField || self.control == Control.DurationField || self.control == Control.CodeEditor || self.control == Control.CodeView || self.control == Control.Checkbox || self.control == Control.SubmitButton || self.control == Control.ActionButton || self.control == Control.AccessNotice || self.control == Control.Option) || self.kind == InstanceKind.Text && spec01::trim(self.text) != "",
spec01::trim(self.field) != "",
!self.required || (self.control == Control.TextField || self.control == Control.NaturalField || self.control == Control.IntegerField || self.control == Control.DecimalField || self.control == Control.DurationField || self.control == Control.Choice),
self.level >= spec01::natural(1) && self.level <= spec01::natural(6),
!spec01::present(self.field) || (self.control == Control.TextField || self.control == Control.NaturalField || self.control == Control.IntegerField || self.control == Control.DecimalField || self.control == Control.DurationField || self.control == Control.CodeEditor || self.control == Control.Checkbox || self.control == Control.Choice || self.control == Control.OptionalField || self.control == Control.ListField || self.control == Control.MapField),
!spec01::present(self.value) || (self.control == Control.Option || self.role == Role.Meter || self.kind == InstanceKind.Bar || self.kind == InstanceKind.RingPart),
!spec01::present(self.level) || self.role == Role.Heading,
!spec01::present(self.href) || spec01::absent(self.external),
!spec01::present(self.language) || self.role == Role.Code,
validPage(self.children),
controlGroups(self.control, self.children),
spec01::matches(self.id, "[a-zA-Z0-9_-]+"),
self.href == "" || spec01::matches(self.href, "#[a-zA-Z0-9_.-]*") || (spec01::matches(self.href, "[a-zA-Z0-9_/-]+[.]html") || spec01::matches(self.href, "[a-zA-Z0-9_/-]+[.]html#[a-zA-Z0-9_.-]*") || spec01::matches(self.href, "[a-zA-Z0-9_/-]+[.][a-zA-Z0-9_.-]+") && !spec01::contains(self.href, "..") && !spec01::endsWith(self.href, ".")) && !spec01::startsWith(self.href, "/") && !spec01::contains(self.href, "//") && !spec01::contains(self.href, "/."),
spec01::matches(self.external, "https?://[A-Za-z0-9.-]+") || spec01::matches(self.external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}") || spec01::matches(self.external, "https?://[A-Za-z0-9.-]+[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") || spec01::matches(self.external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") || spec01::matches(self.external, "https?://\\[::1\\]") || spec01::matches(self.external, "https?://\\[::1\\]:[0-9]{1,5}") || spec01::matches(self.external, "https?://\\[::1\\][/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") || spec01::matches(self.external, "https?://\\[::1\\]:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*"),
all(spec01::split(spec01::replace(spec01::afterFirst(self.external, "://"), "[:/?#].*", ""), "."), |l| spec01::matches(l, "[A-Za-z0-9-]+") || spec01::startsWith(spec01::afterFirst(self.external, "://"), "[::1]")),
spec01::matches(self.language, "[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}"),
validChapter(self.kind, self.path, self.content, self.name, self.destination),
spec01::unique(self.actions),
self.tone == "neutral" || self.tone == "ok" || self.tone == "info" || self.tone == "warn" || self.tone == "error",
!spec01::present(self.initial) || self.role == Role.Field,
!spec01::present(self.rows) || self.control == Control.TextField,
self.rows >= spec01::natural(1)
])]
struct Instance {
    path: List<String>;
    id: String;
    kind: InstanceKind;
    role: Role?;
    level: Natural?;
    language: String?;
    control: Control?;
    #[default("")]
    variant: String;
    layout: Variants?;
    text: String?;
    #[default("")]
    name: String;
    #[default([])]
    content: List<ResolvedRun>;
    destination: RouteIntent?;
    href: String?;
    external: String?;
    #[default(false)]
    current: Bool;
    slot: String?;
    card: Instance?;
    #[default([])]
    children: List<Instance>;
    #[default(true)]
    available: Bool;
    #[default(0)]
    revision: Natural;
    field: String?;
    #[default(false)]
    required: Bool;
    value: String?;
    min: String?;
    max: String?;
    low: String?;
    high: String?;
    optimum: String?;
    #[default([])]
    actions: List<ResolvedAction>;
    tone: String?;
    initial: String?;
    rows: Natural?;
    #[default([])]
    points: List<ResolvedPoint>;
    since: Natural?;
    until: Natural?;
    asOf: Natural?;
    at: Natural?;
    #[default(false)]
    figure: Bool;
}
