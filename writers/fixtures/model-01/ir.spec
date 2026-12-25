spec 0.1

# The portable view IR (entaxis-ui.md §5): the typed contract between
# authoring and realization. A definition keeps its bindings, branches and
# repetitions; an Instance records one projection of it. Records refer to
# each other by instance name, as spec 0.1 has no record literals.
#
# Conventions of this package:
# - A rule over the values one instance declares is a `check`: `spec check`
#   holds every instance to it. A `require` is a state invariant of the
#   interaction machines (interaction.spec), evaluated by the executors.
# - A rule spec 0.1 cannot decide is a call of a named predicate: an open
#   obligation, with a comment naming the missing language feature.
# - A field optional in 0.6.x is `Option<T>`. A check that reads through it
#   (`semantics.control`) is an open obligation, because a path through
#   `Option<T>` does not resolve in spec 0.1 (`unknown-field`).

package ui

# A module: the schema it is written in, the capability names its
# components need, the modules it imports, its components, routes and themes.
type Module {
    schema : Text = "entaxis:ui/1"
    features : Set<Text> = []
    imports : List<Module> = []
    components : List<Component> = []
    routes : List<Route> = []
    themes : List<Theme> = []

    check schema == "entaxis:ui/1"
    check unique(components)
    check unique(routes)
    check unique(themes)
    # One symbol per component and one name per route.
    check unique(components.symbol)
    check unique(routes.name)
}

# What a component or a slot holds: a block of elements, or inline text
# runs (§4: a string in a label slot becomes a text run).
type ResultKind = Block | Inline

# How often a slot may be filled.
type Cardinality = One | Optional | Many

# A typed parameter of a component or an action; `valueType` names a host
# type (`ChapterCard`). `default` is the text a call that gives no argument
# binds a Text parameter of a component to, written in its `.jsx` file as
# `name: Text = "text"`; it is empty for a parameter every call gives
# (records/console-design.md D80). A Value parameter, a value of any kind,
# takes a default too, which binds it to that text (D141): a Badge's tone,
# which its mapping maps whatever its kind. A parameter of type `Option<T>`
# takes no argument from a call that gives none and is then absent; an
# attribute bound to it alone is left out (D105).
type Parameter {
    name : Text
    valueType : Text
    default : Text = ""

    check name != ""
    check valueType != ""
    check default == "" or valueType == "Text" or valueType == "Value"
}

# A slot a component declares (§4, Named slots).
type SlotDecl {
    name : Text
    content : ResultKind = Block
    cardinality : Cardinality = One

    check name != ""
}

# A component: its symbol, parameters, slots, result kind and body. The body
# is the locally addressed root of the definition.
type Component {
    symbol : Text
    parameters : List<Parameter> = []
    slots : List<SlotDecl> = []
    result : ResultKind = Block
    body : Body

    check symbol != ""
    check unique(parameters)
    check unique(slots)
    # Parameter and slot names are distinct.
    check unique(parameters.name)
    check unique(slots.name)
    check all p in parameters : not contains(slots.name, p.name)
    # Open: local IDs are unique in the definition and every node is reached
    # once from the body (identity, §5). Needs recursion over the nodes a
    # body reaches, and paths through `Option`.
    check rootedTree(body)
}

# The forms of a body (§5: Body = Element | Call | TextRuns | Choose | Repeat
# | SlotRef, and Query, a live data source, and Program, the scope of a run
# in the page, records/run-host-design.md §2). spec 0.1 has no union of record
# types (`unsupported-union`), and an instance of a refining type does not
# fit a field of the refined type, so a Body is tagged by its form and holds
# the record of that form.
type BodyForm = Element | Call | TextRuns | Choose | Repeat | SlotRef | Query | Program

type Body {
    form : BodyForm
    element : Option<Element>
    call : Option<Call>
    runs : Option<TextRuns>
    choose : Option<Choose>
    repeat : Option<Repeat>
    slot : Option<SlotRef>
    query : Option<Query>
    program : Option<ProgramScope>

    # Open: the record the form names is present and no other. Needs
    # `present` and `absent` evaluated at check time.
    check form == Element implies present(element) and absent(call) and absent(runs) and absent(choose) and absent(repeat) and absent(slot) and absent(query) and absent(program)
    check form == Call implies present(call) and absent(element) and absent(runs) and absent(choose) and absent(repeat) and absent(slot) and absent(query) and absent(program)
    check form == TextRuns implies present(runs) and absent(element) and absent(call) and absent(choose) and absent(repeat) and absent(slot) and absent(query) and absent(program)
    check form == Choose implies present(choose) and absent(element) and absent(call) and absent(runs) and absent(repeat) and absent(slot) and absent(query) and absent(program)
    check form == Repeat implies present(repeat) and absent(element) and absent(call) and absent(runs) and absent(choose) and absent(slot) and absent(query) and absent(program)
    check form == SlotRef implies present(slot) and absent(element) and absent(call) and absent(runs) and absent(choose) and absent(repeat) and absent(query) and absent(program)
    check form == Query implies present(query) and absent(element) and absent(call) and absent(runs) and absent(choose) and absent(repeat) and absent(slot) and absent(program)
    check form == Program implies present(program) and absent(element) and absent(call) and absent(runs) and absent(choose) and absent(repeat) and absent(slot) and absent(query)
}

# The primitives an element can be (§6 Primitives, the JSX elements and the
# 0.6.x node kinds), and the blocks of a document (records/console-design.md
# D51 to D58): an ordered or unordered list of list items, a quote, a table
# of an optional caption and rows of header cells and cells; a bar
# list, the bars of label and value pairs in the order given, each as long
# as its value's share of the largest value (D107); a ring of its parts,
# each an arc as long as its value's share of the sum of the values, which
# stands in the middle (D181); a line of the points of a figure's past, which
# lies behind the figure's texts (D219); how long something took or when it
# was (D221); a description list of groups, each a
# name and its value: a description term and its description details (D111);
# and the graph of a state machine (D121).
type ElementKind = Column | Row | Grid | Stack | Scroll | Text | Heading | Link | Button | Image | Group | Host | OrderedList | UnorderedList | ListItem | Quote | Table | TableRow | HeaderCell | Cell | Caption | BarList | Bar | Ring | RingPart | Strip | Line | Time | DescriptionList | DescriptionGroup | DescriptionTerm | DescriptionDetails | Graph | Stage

# An element: its local ID, kind, content, destination, layout request,
# appearance, semantics, event bindings and ordered children. `anchor` binds
# the page-unique ID a caller supplies (a kit component's `id` parameter);
# the resolved Instance takes it, else the local ID. `text` holds the runs
# of a Text, Heading, Link, Host, ListItem, Quote, HeaderCell, Cell,
# Caption, DescriptionTerm or DescriptionDetails; a Cell, a ListItem and a
# DescriptionDetails hold runs or children, such as a badge, a form or a
# list (records/console-design.md D143, D215);
# `capability` names the leaf the application supplies for a Host;
# `enabled` binds the availability of a Button, and `available` whether a
# Disclosure's action is available, a Bool known when the page is built
# or from the data: in a row of actions a closed disclosure shows only
# while it is available, and the first available one is the row's primary
# action; one that holds an Available note is available too, and an
# absent or false `available` leaves the notes to say it
# (records/console-design.md D116, D173). `opened` says whether a
# Disclosure is open at first, a Bool known when the page is built (D241),
# and `pressed` whether what an ActionButton chose holds now, known then or
# from the data (D245).
# `as` names the FormScope a
# form binds for its content (JSX `as="form"`). `field` is the key of a
# control's value in its form's draft (JSX `name`; 0.6.x FormControl.key);
# `required` binds whether a TextField, a NaturalField or a Choice needs a
# value, which it does when absent (the 0.6.x kit TextField is required); a
# DecimalField and a DurationField always need one, written as contracts §1
# reads a decimal or a duration, and take no `required`
# (records/console-design.md D76), nor does an IntegerField, which always
# needs a whole number (D145). An OptionalField's children are the
# control of its value, shown while the person gives one: the control
# whose `field` is `value` in them gives it, and an absent one gives the
# draft no value under the OptionalField's key (records/console-design.md
# D77). A ListField's children are the control of one item, repeated once
# per item the person adds and gone with each one removed: the control whose
# `field` is `item` in each gives that item, in their order (D78). A
# MapField's children are the controls of one entry, repeated as a
# ListField's: the controls whose `field` is `key` and `value` in each give
# that entry, and two entries of one key are refused by name (D79);
# `value` is the value an Option gives its Choice, else its resolved ID
# (0.6.x Choice), the measured value of a meter, a Text of role Meter, and
# the value of a Bar or of a RingPart, each a number written as digits with
# an optional point and digits (D105, D107, D181). `language` names the
# language of a code block, a Text of role Code (records/console-design.md
# D57; 0.6.x CodeBlock `language`). `closedSet` names the closed set or enum the
# members of a Choice belong to, which a member of spec-model/2 names
# beside its own name (spec contracts §1, spec-model/2: `member{type,
# name}`); a Choice without one gives spec-model/1's member, its name
# alone (records/console-design.md D150); one bound to data, such as a
# parameter's enum, is filled when the page runs (D151). `facet` names what
# a Filter chooses rows by, and on a Text that its text is its row's value
# of that facet, one of several when a row has several (D187). `min` and `max`
# bound a meter's range, `low` and `high` its low and high part, and
# `optimum` is its best value, each such a number; an absent one takes the
# browser's default (HTML meter, D105).
# `points` binds the points a Line draws, a list of `Point`
# (records/console-design.md D219). A Line has no children and no label:
# its text is the message `past` of its semantics, filled with the first,
# last, lowest and highest value.
# `since`, `until` and `asOf` bind times of a Time (records/console-design.md
# D221), each milliseconds since 1970 in UTC: how long something took, from
# `since` to `until`, or without an `until` how long it has run, which counts
# on. `asOf` is the time of the answer that holds `since`, by the clock of its
# service; without one the clock of the page counts. `at` binds a time instead,
# which the Time shows by the clock of its reader. A Time has no children, no
# role and no label: its text is what it shows.
# `number` binds the figure a Cell shows, a number or a text that holds one,
# with its `unit` and, when `digits` is given, that many digits after its
# point; `duration` binds a duration instead, in milliseconds, which has its
# own units; `total` says what the figures of the Cell's column in the rows
# that show come to, in one of the last rows of its Table. A figure the data
# does not have shows the message `unknown`, and so does a total of a column
# without one. Below a total stands the message `missing`, filled with how many
# figures are missing, and below the largest one `largest`, as it is no sum. A
# Cell shows one figure, or its runs or children. `sorts` lets the reader of a
# Table sort its rows by the column of a HeaderCell
# (records/console-design.md D222).
# `diagram` is what a Graph draws and marks: a state machine's graph and
# its current node, enabled and taken transitions (graph.spec Diagram,
# records/console-design.md D121). `drawing` is what a Stage shows
# (stage.spec Drawing). `markers` binds the live list of
# `ui::Marker` (editor.spec) a CodeEditor or a CodeView draws over its
# text, a field of a Query's answer, `lines` the live list of
# `ui::CodeLine` a CodeView shows and a CodeEditor highlights, and `file`
# the file they show, whose markers alone they draw; `tabIndents` a Bool
# known when the page is built: whether the Tab key inserts indentation in
# a CodeEditor, where it moves the focus without it; `initial` the live
# text a TextField's or a CodeEditor's draft takes from the data until the
# person edits it, or the value of the Option a Choice takes until the
# person chooses (records/console-design.md D129, D131, D134 to D136).
# `source` is the picture of an Image: a `std::core::Resource` of placement
# Product that the build ships (spec docs/resources.md), whose bytes a
# writer's request carries; ui-web writes an SVG into the page and any other
# image beside it, its bytes as a data URL in a single file, and names it by
# the semantics' label, its text alternative, unless it is decorative
# (records/console-design.md D161). No image comes from an external URL.
type Element {
    id : Text
    kind : ElementKind
    anchor : Option<Binding>
    fragment : Option<TextRuns>
    text : Option<TextRuns>
    destination : Option<Destination>
    capability : Option<Text>
    enabled : Option<Binding>
    available : Option<Binding>
    opened : Option<Binding>
    pressed : Option<Binding>
    as : Option<Text>
    field : Option<TextRuns>
    required : Option<Binding>
    value : Option<TextRuns>
    language : Option<TextRuns>
    closedSet : Option<TextRuns>
    facet : Option<TextRuns>
    min : Option<TextRuns>
    max : Option<TextRuns>
    low : Option<TextRuns>
    high : Option<TextRuns>
    optimum : Option<TextRuns>
    diagram : Option<Diagram>
    drawing : Option<Drawing>
    points : Option<Binding>
    since : Option<Binding>
    until : Option<Binding>
    asOf : Option<Binding>
    at : Option<Binding>
    number : Option<Binding>
    duration : Option<Binding>
    total : Option<Total>
    unit : Option<TextRuns>
    digits : Option<Binding>
    sorts : Bool = false
    markers : Option<Binding>
    tabIndents : Option<Binding>
    lines : Option<Binding>
    file : Option<Binding>
    initial : Option<Binding>
    rows : Option<Binding>
    source : Option<Resource>
    layout : Option<Layout>
    appearance : Option<Appearance>
    semantics : Option<Semantics>
    events : List<EventBinding> = []
    children : List<Body> = []

    check id != ""
    check as != ""
    check unique(children)
    check unique(events)
    # Text, headings, quotes, header cells, captions, bars and the terms of a
    # description list hold runs, not children; a data cell, a list item and
    # the details of a term hold runs or children, not both (D143, D215);
    # images, host leaves and graphs have no children (§4).
    check kind == Text or kind == Heading or kind == Image or kind == Host or kind == Quote or kind == HeaderCell or kind == Caption or kind == Bar or kind == RingPart or kind == Line or kind == Time or kind == DescriptionTerm or kind == Graph or kind == Stage implies empty(children)
    # Open: a graph, and only a graph, draws a diagram. Needs `present`
    # evaluated at check time.
    check present(diagram) == (kind == Graph)
    # Open: a stage, and only a stage, has a drawing. Needs `present`
    # evaluated at check time.
    check present(drawing) == (kind == Stage)
    # Open: a line, and only a line, draws points (D219). Needs `present`
    # evaluated at check time.
    check present(points) == (kind == Line)
    # Open: a Time, and only a Time, has times, `since` or `at` and not both
    # (D221). Needs `present` evaluated at check time.
    check (present(since) or present(at)) == (kind == Time)
    check present(at) implies absent(since)
    check present(until) or present(asOf) implies present(since)
    # Open: a Cell shows one figure, or its runs or children (D222). Needs
    # `present` evaluated at check time.
    check present(number) or present(duration) or present(total) implies kind == Cell and empty(children) and absent(text)
    check present(duration) implies absent(number)
    check present(total) implies absent(number) and absent(duration)
    check present(unit) or present(digits) implies present(number) or present(total)
    check sorts implies kind == HeaderCell
    # Open: the rules below read through the optional semantics. Needs paths
    # through `Option` in checks. Each predicate stands for the expression
    # in its comment.
    # kind == Link implies semantics.role == Link
    check linkHasLinkRole(kind, semantics)
    # kind == Button implies semantics.role == Button
    check buttonHasButtonRole(kind, semantics)
    # Decorative imagery is explicitly marked, on an image (§7):
    # semantics.decorative implies kind == Image
    check decorativeIsImage(kind, semantics)
    # An image shows the picture of its source, and only an image has one
    # (records/console-design.md D161): kind == Image implies
    # present(source), and present(source) implies kind == Image. Needs
    # `present` evaluated at check time.
    check imageSource(kind, source)
    # Each control is declared on one kind of primitive, also in an
    # unselected branch (controls.spec control_kind):
    # semantics.control == Form or semantics.control == Tabs
    #   or semantics.control == Tab or semantics.control == Dialog
    #   or semantics.control == Disclosure or semantics.control == Menu
    #   or semantics.control == Summary
    #   or semantics.control == Filtered or semantics.control == Filter
    #   or semantics.control == Collection or semantics.control == Choice
    #   or semantics.control == OptionalField
    #   or semantics.control == ListField
    #   or semantics.control == MapField
    #   implies kind == Column
    check containerControlOnColumn(kind, semantics)
    # semantics.control == TextField or semantics.control == NaturalField
    #   or semantics.control == IntegerField
    #   or semantics.control == DecimalField
    #   or semantics.control == DurationField
    #   or semantics.control == CodeEditor
    #   or semantics.control == Checkbox
    #   or semantics.control == SubmitButton
    #   or semantics.control == ActionButton
    #   or semantics.control == AccessNotice or semantics.control == Option
    #   or semantics.control == FilterCount
    #   or semantics.control == CopyButton
    #   implies kind == Text
    check fieldControlOnText(kind, semantics)
    # A form key belongs to a control that holds a value, `required` to one
    # that may lack one, and a value to an option (0.6.x form_controls):
    # present(field) implies semantics.control == TextField
    #   or semantics.control == NaturalField
    #   or semantics.control == IntegerField
    #   or semantics.control == DecimalField
    #   or semantics.control == DurationField
    #   or semantics.control == CodeEditor
    #   or semantics.control == Checkbox or semantics.control == Choice
    #   or semantics.control == OptionalField
    #   or semantics.control == ListField
    #   or semantics.control == MapField
    check keyedControl(semantics, field)
    # present(required) implies semantics.control == TextField
    #   or semantics.control == NaturalField or semantics.control == Choice
    check requirableControl(semantics, required)
    # present(value) implies semantics.control == Option
    #   or semantics.control == CopyButton
    #   or semantics.role == Meter or kind == Bar or kind == RingPart
    check optionValue(semantics, value)
    # A meter's range, parts and best value belong to a meter, which has
    # its value and its label (records/console-design.md D105):
    # present(min) or present(max) or present(low) or present(high)
    #   or present(optimum) implies semantics.role == Meter, and
    # semantics.role == Meter implies kind == Text and present(value)
    #   and present(semantics.label).
    check meterParts(kind, semantics, value, min, max, low, high, optimum)
    # A language belongs to a code block and names it safely in a class:
    # present(language) implies semantics.role == Code, and the language
    # is ^[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}$. Also needs `present` evaluated
    # at check time and the text of a bound run, known only at run time.
    check codeLanguage(semantics, language)
    # A form scope belongs to a form, which submits exclusively (§8):
    # present(as) implies semantics.control == Form, and each event binding
    # of event Submit has concurrency Exclusive. Also needs `present`
    # evaluated at check time: both parts hold where `as` is present.
    check formScope(semantics, as, events)
    # An element binds only the events its kind raises (Core ES463, corpus
    # row 25):
    # Submit on a form (semantics.control == Form), Press on a Button or an
    # ActionButton, Change on a TextField, a NaturalField, an IntegerField, a
    # DecimalField, a DurationField, a CodeEditor, a Checkbox or a Choice, or on
    # a form, which raises it as the person changes one of its entries and binds
    # it in place of Submit.
    check raisedEvents(kind, semantics, events)
    # The markers, the lines and the file belong to a code editor or a code
    # view, the Tab key's indentation to a code editor, and a first text
    # from the data to a code editor, a text field or a choice
    # (records/console-design.md D129, D131, D134 to D136):
    # present(markers) or present(lines) or present(file)
    #   implies semantics.control == CodeEditor
    #   or semantics.control == CodeView;
    # present(tabIndents) implies semantics.control == CodeEditor;
    # present(initial) implies semantics.control == CodeEditor
    #   or semantics.control == TextField or semantics.control == Choice;
    # a CodeView has lines.
    # Also needs `present` evaluated at check time.
    check editorAttributes(semantics, markers, tabIndents, lines, file, initial)
    # Open: text, a destination, a capability, `enabled`, `available` and a
    # form scope appear only on the kinds that take them. Needs `present`
    # evaluated at check time. The writer holds `available` to a
    # Disclosure.
    check present(text) implies kind == Text or kind == Heading or kind == Link or kind == Host or kind == ListItem or kind == Quote or kind == HeaderCell or kind == Cell or kind == Caption or kind == Bar or kind == RingPart or kind == DescriptionTerm or kind == DescriptionDetails
    check present(destination) implies kind == Link or kind == Host
    check present(capability) implies kind == Host
    check present(language) implies kind == Text
    check present(closedSet) implies kind == Column
    check present(markers) implies kind == Text
    check present(tabIndents) implies kind == Text
    check present(lines) implies kind == Text
    check present(file) implies kind == Text
    check present(initial) implies kind == Text or kind == Column
    check present(enabled) implies kind == Button
    check present(available) implies kind == Column
    check present(opened) implies kind == Column
    check present(pressed) implies kind == Text
    check present(as) implies kind == Column
    # A layout container (§6 Primitives) holds no bare text runs (§4).
    check kind == Column or kind == Row or kind == Grid or kind == Stack or kind == Scroll implies all c in children : c.form != TextRuns
    # Open: a link or button contains no other interactive control (§4).
    # Needs recursion over the descendants of an element, and paths through
    # `Option` (Body.element).
    check noNestedControl(kind, children)
    # Open: an ordered or unordered list holds list items, and a list item
    # is a child of a list (records/console-design.md D52). Needs the parent
    # of an element, recursion through the calls, slots, choices and
    # repetitions between them, and paths through `Option`.
    check listItems(kind, children)
    # Open: a table holds at most one caption, its first child, then rows;
    # a row holds header cells and cells; a caption and a row are children
    # of a table, a cell of a row (records/console-design.md D54); a cell
    # holds runs or children, not both, and none of them is a part of a
    # table (D143). Needs the parent of an element, recursion through what
    # lies between them, paths through `Option`, `present` evaluated at
    # check time and indexed access to list items.
    check tableParts(kind, children)
    # Open: a bar list holds bars, a bar is a child of a bar list and has
    # its value, and a bar list has its label (records/console-design.md
    # D107). Needs the parent of an element, recursion through what lies
    # between them and paths through `Option`.
    check barParts(kind, children, value, semantics)
    # Open: a description list holds description groups, a group holds
    # description terms and description details, and each of these is a
    # child of its parent (records/console-design.md D111). Needs the
    # parent of an element, recursion through the calls, slots, choices
    # and repetitions between them, and paths through `Option`.
    check descriptionGroups(kind, children)
}

# A registered application route (§2: the chapter route resolves a chapter
# ID through the application's route table).
type Route {
    name : Text
    parameter : Text = "id"

    check name != ""
    check parameter != ""
}

# Where a link goes: a registered route with its argument binding, a local
# page link, or an external address outside the site
# (records/console-design.md D56); a link and an address are literal or
# bound.
type Destination {
    route : Option<Route>
    argument : Option<Binding>
    href : Option<TextRuns>
    external : Option<TextRuns>

    # Open: a route with its argument, an href or an external address, one
    # of them. Needs `present` and `absent` evaluated at check time.
    check present(route) == present(argument)
    check present(route) implies absent(href) and absent(external)
    check present(href) implies absent(external)
    check present(route) or present(href) or present(external)
    # Open: an href is a document of the site, named from the site's root
    # directory as Page.file is, an anchor of the page, or both,
    # ^(([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html)?(#[a-zA-Z0-9_.-]*)?$
    # (page.spec supported_node; records/console-design.md D58), or a file
    # the build ships beside them, named so, ^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+([.][a-zA-Z0-9_-]+)+$
    # and no `.html` document, which is the path of a std::core::Resource of
    # placement Product (D108); and an external address an absolute http or
    # https URL, a local server's among them, whose host [::1] is the one
    # IPv6 address it names (D108),
    # ^https?://([A-Za-z0-9-]+([.][A-Za-z0-9-]+)*|\[::1\])(:[0-9]{1,5})?([/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\[\]-]*)?$.
    # Needs paths through `Option` (the address is an Option of TextRuns)
    # and the text of a bound run, known only at run time.
    check localPageLink(href)
    check externalLink(external)
}

# A typed argument of a call, an action or a message: the parameter it fills
# and its value, a literal text (`id="console"`), a binding
# (`label={type.name}`) or, for a call, a message filled when the page is
# built (`label={itemLabel(label: label)}`, records/console-design.md D83).
# Literal and bound values are distinct forms, so a literal needs no
# escaping and its span is the quoted text (records/jsx-corpus.md, decision
# 4). Tagged as Body is.
#
# An argument of a page gives an entry's parameter the model's records too
# (records/page-values-design.md §2.2, records/console-design.md D170):
# Record gives a parameter of a record type the one instance `record`
# names, and Instances gives a parameter of type `List<T>` every instance of
# exactly the record type `T`, in the model's order; it names nothing.
# `record` is a text, the instance's name as a unit writes it: spec 0.1 has
# no type for a reference to an instance of any type, so the writer holds
# the name to an instance of the parameter's type and refuses any other by
# name. No JSX form writes these two: a page is library source
# (`page.spec`), and a call, an action and a message take the other three.
# `filter` leaves records out of Instances (records/console-design.md D185):
# a binding with a Boolean result that reads one record under the name
# `record`, `record.status == Open`. The parameter takes the records it is
# true for. `order` puts them in order (D189): its first key decides, the
# next one among the records that are equal by it, and the model's order
# among the rest.
# Declared gives a parameter of type `ui::System` or `ui::Level` one system
# of the model as it is declared, and a parameter of a list of them every
# system that `declared` names, in its order (facts.spec,
# records/console-design.md D235). No other form names one.
type ArgumentForm = Literal | Binding | Message | Record | Instances | Declared

type Argument {
    parameter : Text
    form : ArgumentForm
    literal : Option<Text>
    value : Option<Binding>
    message : Option<Message>
    record : Option<Text>
    filter : Option<Binding>
    order : List<OrderKey> = []
    declared : List<Declared> = []

    check parameter != ""
    # Open: the value the form names is present and no other. Needs
    # `present` and `absent` evaluated at check time.
    check form == Literal implies present(literal) and absent(value) and absent(message) and absent(record) and absent(filter)
    check form == Binding implies present(value) and absent(literal) and absent(message) and absent(record) and absent(filter)
    check form == Message implies present(message) and absent(literal) and absent(value) and absent(record) and absent(filter)
    check form == Record implies present(record) and absent(literal) and absent(value) and absent(message) and absent(filter)
    check form == Instances implies absent(literal) and absent(value) and absent(message) and absent(record)
    check form == Record implies record != ""
    check form != Instances implies order == []
    check form == Declared implies declared != [] and absent(literal) and absent(value) and absent(message) and absent(record) and absent(filter)
    check form != Declared implies declared == []
    check unique(declared)
    check unique(declared.key)
}

# One key the records of an argument are in order by: `by` reads one record
# under the name `record`, as a filter does, and gives a Boolean, a text, a
# natural, a decimal or a duration. False stands before true, a text by its
# characters and a number by its size; `descending` turns that around.
type OrderKey {
    by : Binding
    descending : Bool = false
}

# The content a call supplies for one slot of the component it calls.
type SlotFill {
    slot : Text
    content : List<Body> = []

    check slot != ""
    check unique(content)
}

# A call of another component, or an application's previously checked
# subtree (JSX Include). `key` identifies the instance among its siblings.
# A call of a component whose body is a form binds that form's scope and
# its submission (records/console-design.md D142): `as` names the
# FormScope the content it gives sees, and `events` the action it submits,
# so a screen binds a form without writing its element (JSX
# `<Form as="run" onSubmit={action(...)}>`).
type Call {
    id : Text = ""
    component : Component
    arguments : List<Argument> = []
    slots : List<SlotFill> = []
    key : Option<Binding>
    as : Option<Text>
    events : List<EventBinding> = []

    check unique(arguments)
    check unique(slots)
    check unique(events)
    check as != ""
    # Open: a call binds a scope and events only on a component whose body
    # is one element, a form (semantics.control == Form) that binds neither
    # of its own; it binds Submit once, with its scope, exclusively (§8).
    # Needs paths through `Option` (Body.element, Element.semantics) and
    # `present` evaluated at check time.
    check formCall(component, as, events)
    # One argument per parameter of the called component, or none for a
    # parameter with a default (D80) or of type `Option<T>`, which a call
    # that gives no argument leaves absent (D105), and slot fills that name
    # its declared slots, each singleton slot once and every required slot
    # filled (§4).
    check all a in arguments : contains(component.parameters.name, a.parameter)
    check all p in component.parameters : count(arguments.parameter, p.name) == 1 or ((p.default != "" or startsWith(p.valueType, "Option<")) and count(arguments.parameter, p.name) == 0)
    check all f in slots : contains(component.slots.name, f.slot)
    check all s in component.slots : s.cardinality != Many implies count(slots.slot, s.name) <= 1
    check all s in component.slots : s.cardinality == One implies count(slots.slot, s.name) >= 1
}

# Ordered text content (§4): literals, bindings, localized messages and the
# content of an inline slot, in reading order. A text value that may be
# literal or bound (an href, a variant) is TextRuns too.
type TextRuns {
    runs : List<Run>

    check nonempty(runs)
}

# The forms of a run (§5: Literal | Binding | Message, and SlotRef for the
# inline slot a component's text shows, as `<Text>{children}</Text>` of the
# kit), tagged as Body is.
type RunForm = Literal | Binding | Message | SlotRef

# How a run shows inline (records/console-design.md D55): Plain text, or
# Emphasis, Strong, Code, or a Link to the run's destination. It is apart
# from the run's form, which says where its text comes from, so a binding or
# a slot's content may be emphasized. A document's text comes as such runs,
# never as markup: a literal holding `*`, `_`, a backquote, `[`, `<` or `\`
# is text with those characters. Names is for a text from the data, such as
# the title of an item: each piece of it between two backquotes shows as Code
# without them, and the rest is plain.
type InlineForm = Plain | Emphasis | Strong | Code | Link | Names

type Run {
    form : RunForm
    literal : Option<Text>
    binding : Option<Binding>
    message : Option<Message>
    slot : Option<SlotRef>
    inline : InlineForm = Plain
    destination : Option<Destination>

    # Open: the value the form names is present and no other. Needs
    # `present` and `absent` evaluated at check time.
    check form == Literal implies present(literal) and absent(binding) and absent(message) and absent(slot)
    check form == Binding implies present(binding) and absent(literal) and absent(message) and absent(slot)
    check form == Message implies present(message) and absent(literal) and absent(binding) and absent(slot)
    check form == SlotRef implies present(slot) and absent(literal) and absent(binding) and absent(message)
    # Open: a link run goes to its destination, and no other run has one.
    check (inline == Link) == present(destination)
    check inline == Names implies form == Binding
}

# A localized message with named typed arguments, so translators can reorder
# phrases (§4). `key` names the message's text: a Text in scope, a
# parameter of the component, whose value is its default or a caller's
# argument. The text's placeholders, each a name in braces (`{label}`, an
# identifier), are filled by the arguments of those names when the page is
# built; a text holds no other brace (records/console-design.md D83). An
# argument may be live, such as a field of a row: the message is then a
# text the page shows, an accessible name or a text run, whose placeholder
# the runtime fills for each row, never a value (D146).
type Message {
    key : Text
    arguments : List<Argument> = []

    check key != ""
    check unique(arguments)
    check unique(arguments.parameter)
}

# A message the runtime shows when it meets a case that its element or its
# Query names (records/console-design.md D83): `code` names the case (an
# entry a decimal field does not take, `negative`; a key a map's entries
# hold twice, `duplicate`; an answer of an HTTP status, `http`) and `text`
# is the message, known when the page is built, whose placeholders, as a
# Message's text holds them, the runtime fills with the machine values of
# the case: a label, the entry as a JSON text, a position, a status, a code.
# Those stay untranslated; the words around them are the IR's.
type MessageText {
    code : Text
    text : TextRuns

    check code != ""
}

# A conditional: only the chosen branch is evaluated, and an absent branch
# contributes no item or gap (§4, Dynamic composition).
type Choose {
    predicate : Binding
    thenBody : Body
    elseBody : Option<Body>
}

# How a repetition keys its items: by a declared identity of the item, the
# field path `key`, or by the item's position in the list, its index from 0.
# A key never takes a value that can repeat. An identity is the item itself
# in a list its owner declares `unique`, or a field its record type declares
# with `check identity(<field>)` (service.spec), an open obligation: that no
# two items of a list share the field needs a rule over each list that holds
# the records; a rule over all instances of the type is another rule.
# A position is no stable key (§5): a stateful or actionable node keeps
# neither its draft nor its focus when the list moves, so a live list keyed
# by position holds none.
type RepeatKey = Identity | Index

# A keyed repetition. A repeated stateful or actionable node needs a stable
# key unique among its siblings (§4).
type Repeat {
    collection : Binding
    item : Text
    keyBy : RepeatKey = Identity
    key : Option<Binding>
    body : Body

    check item != ""
    # Open: a key by identity names its path and a key by position none.
    # Needs `present` and `absent` evaluated at check time.
    check keyBy == Identity implies present(key)
    check keyBy == Index implies absent(key)
}

# A place in a component's body where a slot's content appears.
type SlotRef {
    name : Text

    check name != ""
}

# A live data source: `body` is a template filled from the answers of the
# query use `source`, whose inputs the arguments supply, under the scope
# named `as`, a Loaded<T> with T the use's answer. A binding is live when
# its root is a Query scope, a form scope (Element.as) or the item of a
# live repetition; every other binding is resolved at production.
# `messages` are the texts of the scope's `error` when a read fails
# (records/console-design.md D83): `http` (placeholders `status`, `code`,
# `error`) for an answer of a status other than 2xx with the API's error
# body, `httpText` (`status`, `text`) for one with another body,
# `httpEmpty` (`status`) for one without a body, `network` (`reason`) when
# no answer arrives, `answer` (`detail`) for an answer that breaks its
# declared type and `input` (`detail`) for a request the page cannot build.
type Query {
    source : HttpUse
    arguments : List<Argument> = []
    as : Text
    body : Body
    messages : List<MessageText> = []

    check source.query
    check as != ""
    check unique(arguments)
    check unique(messages)
    check unique(messages.code)
    check all m in messages : m.code == "http" or m.code == "httpText" or m.code == "httpEmpty" or m.code == "network" or m.code == "answer" or m.code == "input"
    # One argument per input of the use, named by its fields.
    check all a in arguments : contains(source.fields, a.parameter)
    check all f in source.fields : count(arguments.parameter, f) == 1
}

# A host expression retained until the instance has its inputs: the
# expression text, its result type and the snapshot fields it reads. A
# reader without a model gives `resultType` only where the position fixes
# it (a test is Bool, a repetition's collection a List); absent, the writer
# types the expression against the model. The text is spec 0.1's canonical
# text of the forms a screen writes (records/ir-mapping.md, Expressions of
# a binding): a field path, a text, natural or Boolean literal, a member,
# `==` and `!=`, `count(path)`, the number of items of a list or
# entries of a map (records/console-design.md D140), `count(path, value)`, of
# the items that equal the value (D178), `present(path)` and
# `absent(path)`, whether a value is there, which `!=` and `==` beside the
# literal `absent` ask too (D191), and the orderings `<`,
# `<=`, `>` and `>=` (D141), and a decimal and a duration literal as an
# operand of a comparison, in their canonical texts: `1.5`, and `1500ms`
# for the `1.5s` a screen writes (D148).
type Binding {
    expression : Text
    resultType : Option<Text>
    dependencies : List<Text> = []

    check expression != ""
    check resultType != ""
    check unique(dependencies)
}

# The kinds of a resolved instance: the element kinds, a host slot and an
# embedded component instance (0.6.x page Card).
type InstanceKind = Column | Row | Grid | Stack | Scroll | Text | Heading | Link | Button | Image | Group | Host | OrderedList | UnorderedList | ListItem | Quote | Table | TableRow | HeaderCell | Cell | Caption | BarList | Bar | Ring | RingPart | Strip | Line | Time | DescriptionList | DescriptionGroup | DescriptionTerm | DescriptionDetails | Graph | Stage | Slot | Card

# One resolved text run: the definition node it came from, its presentation
# variant, its text, how it shows inline and, for a link, its resolved local
# address or its external address (Run.inline, Run.destination).
type ResolvedRun {
    node : Text
    variant : Text = ""
    text : Text
    inline : InlineForm = Plain
    href : Option<Text>
    external : Option<Text>

    check node != ""
    check length(text) <= 16384
    # Open: a link run has one address, local or external, and no other run
    # has one. Needs `present` and `absent` evaluated at check time.
    check (inline == Link) == (present(href) or present(external))
    # A run of the form Names is resolved to runs of Plain and Code.
    check inline != Names
    check present(href) implies absent(external)
    # A local address is a document of the site, an anchor of the page, or
    # both, ^(([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html)?(#[a-zA-Z0-9_.-]*)?$,
    # or a file beside them (Destination), written without groups:
    # page-safe segments joined by `/`, the last a `.html` document or a
    # file name of page-safe parts joined by `.`.
    check href == "" or matches(href, "#[a-zA-Z0-9_.-]*") or (matches(href, "[a-zA-Z0-9_/-]+[.]html") or matches(href, "[a-zA-Z0-9_/-]+[.]html#[a-zA-Z0-9_.-]*") or matches(href, "[a-zA-Z0-9_/-]+[.][a-zA-Z0-9_.-]+") and not contains(href, "..") and not endsWith(href, ".")) and not startsWith(href, "/") and not contains(href, "//") and not contains(href, "/.")
    # An external address is an absolute http or https URL (Destination):
    # a host of dot-separated labels of letters, digits and `-` or [::1], an
    # optional port of one to five digits, then an optional path, query or
    # fragment.
    check matches(external, "https?://[A-Za-z0-9.-]+") or matches(external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}") or matches(external, "https?://[A-Za-z0-9.-]+[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") or matches(external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") or matches(external, "https?://\\[::1\\]") or matches(external, "https?://\\[::1\\]:[0-9]{1,5}") or matches(external, "https?://\\[::1\\][/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") or matches(external, "https?://\\[::1\\]:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*")
    check all l in split(replace(afterFirst(external, "://"), "[:/?#].*", ""), ".") : matches(l, "[A-Za-z0-9-]+") or startsWith(afterFirst(external, "://"), "[::1]")
}

# A point of a figure's past (records/console-design.md D219): when, and the
# value it had then. `at` is a number, a duration, or a text that holds one, a
# date or a time with its zone (RFC 3339), the points of one line of one of
# these; `value` is a number or a duration, or a text that holds one, also one
# below 0. A point without a value is a gap: nothing was measured, which is
# not 0. A Line binds a list of them (Element.points), in any order, and a
# type of the same fields fits, its other fields unread.
type Point {
    at : Value
    value : Option<Value>
}

# What a total says of the figures of its column in the rows that show: their
# sum, or the largest of them (Element.total).
type Total = Sum | Largest

# A point of a resolved line, its time and its value as they are written; the
# points of an instance are in the order of their time.
type ResolvedPoint {
    at : Text
    value : Option<Text>

    check at != ""
    check value != ""
}

# Route intent, independent of the web address.
type RouteIntent {
    route : Route
    id : Text

    check id != ""
}

# A resolved instance (§5 Instance): the result of one projection for one
# input and state revision. `path` is the instance path, `id` the local ID
# unique in its page, `name` the accessible name, `content` the resolved runs
# in reading order, `href` the resolved local address of the destination
# and `external` its external address.
# `field`, `required` and `value` are the resolved form key, requirement and
# option value of Element, `value` also a meter's or a bar's value; `level`
# the resolved level of a heading (Semantics.level); `language` the
# resolved language of a code block (Element.language); `min`, `max`,
# `low`, `high` and `optimum` the resolved numbers of a meter; `points` the
# resolved points of a line; `since`, `until`, `asOf` and `at` the resolved
# times of a Time; `figure` is true for a Cell whose content is a figure or a
# total.
type Instance {
    path : List<Text>
    id : Text
    kind : InstanceKind
    role : Option<Role>
    level : Option<Natural>
    language : Option<Text>
    control : Option<Control>
    variant : Text = ""
    layout : Option<Variants>
    text : Option<Text>
    name : Text = ""
    content : List<ResolvedRun> = []
    destination : Option<RouteIntent>
    href : Option<Text>
    external : Option<Text>
    current : Bool = false
    slot : Option<Text>
    card : Option<Instance>
    children : List<Instance> = []
    available : Bool = true
    revision : Natural = 0
    field : Option<Text>
    required : Bool = false
    value : Option<Text>
    min : Option<Text>
    max : Option<Text>
    low : Option<Text>
    high : Option<Text>
    optimum : Option<Text>
    points : List<ResolvedPoint> = []
    since : Option<Natural>
    until : Option<Natural>
    asOf : Option<Natural>
    at : Option<Natural>
    figure : Bool = false

    check id != ""
    check nonempty(path)
    check unique(children)
    check unique(content)
    check kind == Text or kind == Slot or kind == Card or kind == Quote or kind == HeaderCell or kind == Caption or kind == Bar or kind == RingPart or kind == DescriptionTerm implies empty(children)
    check kind == Link implies role == Link
    # A control's role, name and content (controls.spec control_shape).
    check control == Form or control == Tabs or control == Tab or control == OptionalField or control == ListField or control == MapField or control == Disclosure or control == Menu implies role == Group
    check control == Collection implies role == Collection
    check control == Dialog implies role == Dialog
    check control == Choice implies role == Choice
    check control == Option implies role == Option
    check control == TextField or control == NaturalField or control == IntegerField or control == DecimalField or control == DurationField or control == CodeEditor implies role == Field and trim(name) != ""
    check control == Checkbox implies role == Checkbox
    check control == SubmitButton or control == ActionButton or control == CopyButton implies role == Button
    check control == AccessNotice implies role == Status
    check control == CodeView implies role == Code and trim(name) != ""
    check control == Form or control == Tabs or control == Tab or control == Dialog or control == Disclosure or control == Menu or control == Choice or control == OptionalField or control == ListField or control == MapField implies kind == Column and trim(name) != "" and nonempty(children)
    check control == Collection implies kind == Column and trim(name) != ""
    check control == TextField or control == NaturalField or control == IntegerField or control == DecimalField or control == DurationField or control == CodeEditor or control == CodeView or control == Checkbox or control == SubmitButton or control == ActionButton or control == AccessNotice or control == Option implies kind == Text and trim(text) != ""
    # A form key, a requirement and an option value on the controls that
    # take them (0.6.x form_controls).
    check trim(field) != ""
    check required implies control == TextField or control == NaturalField or control == IntegerField or control == DecimalField or control == DurationField or control == Choice
    # A heading's level is 1 to 6 (HTML h1 to h6).
    check level >= 1 and level <= 6
    # Open: needs `present` evaluated at check time.
    check present(field) implies control == TextField or control == NaturalField or control == IntegerField or control == DecimalField or control == DurationField or control == CodeEditor or control == Checkbox or control == Choice or control == OptionalField or control == ListField or control == MapField
    check present(value) implies control == Option or control == CopyButton or role == Meter or kind == Bar or kind == RingPart
    check present(level) implies role == Heading
    check present(href) implies absent(external)
    check present(language) implies role == Code
    # Open: an ID is unique in its page and the page is at most sixteen
    # levels deep; a form or dialog holds no second one; tabs and options
    # are the direct children of one tab set or choice and have distinct
    # names (page.spec valid_page, controls.spec control_group). Needs
    # recursion over the descendants of an instance.
    check validPage(children)
    check controlGroups(control, children)
    # The local ID is a page-safe name.
    check matches(id, "[a-zA-Z0-9_-]+")
    # An href is a site-local document or an anchor of the page (page.spec,
    # entaxis-ui.spec eui_valid_chapter), as ResolvedRun.href.
    check href == "" or matches(href, "#[a-zA-Z0-9_.-]*") or (matches(href, "[a-zA-Z0-9_/-]+[.]html") or matches(href, "[a-zA-Z0-9_/-]+[.]html#[a-zA-Z0-9_.-]*") or matches(href, "[a-zA-Z0-9_/-]+[.][a-zA-Z0-9_.-]+") and not contains(href, "..") and not endsWith(href, ".")) and not startsWith(href, "/") and not contains(href, "//") and not contains(href, "/.")
    # An external address is an absolute http or https URL, as
    # ResolvedRun.external.
    check matches(external, "https?://[A-Za-z0-9.-]+") or matches(external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}") or matches(external, "https?://[A-Za-z0-9.-]+[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") or matches(external, "https?://[A-Za-z0-9.-]+:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") or matches(external, "https?://\\[::1\\]") or matches(external, "https?://\\[::1\\]:[0-9]{1,5}") or matches(external, "https?://\\[::1\\][/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*") or matches(external, "https?://\\[::1\\]:[0-9]{1,5}[/?#][A-Za-z0-9._~:/?#@!$&'()*+,;=%\\[\\]-]*")
    check all l in split(replace(afterFirst(external, "://"), "[:/?#].*", ""), ".") : matches(l, "[A-Za-z0-9-]+") or startsWith(afterFirst(external, "://"), "[::1]")
    # A code block's language is safe in a class.
    check matches(language, "[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}")
    # Open: a chapter link is available, its path is [chapters, id, open],
    # its title run equals its name and its runs are label, title, body,
    # secondary (eui_valid_chapter). Needs indexed access to list items and
    # paths through `Option` (destination.route).
    check validChapter(kind, path, content, name, destination)
}
