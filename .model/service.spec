spec 0.3

// The service view and the values of the service API: what a generic
// console reads from a service model at build time, and what it decodes
// from the API at run time (records/console-design.md §2.1, §2.2). A writer
// derives the Service from the checked model and the route table of its
// request (spec-plugin/3, spec docs/routes.md §8.4) and binds it to an entry
// argument of its type; no unit holds one, so nothing drifts from the model
// or the table. Nothing is inferred from names, and no path from a type.
package ui;

// The kind of a field's or an input's value: the control it takes and how
// the value is encoded (docs/contracts.md §1 of the spec repository):
// Decimal as the member named by its canonical numeral, Duration in
// milliseconds, Optional (an `Option`) as its value when it is given and
// as no value when it is absent, which `args` leaves out (contracts.md §2),
// List as the list of its items, Map as the list of its entries, each the
// list of its key and value, keys distinct (contracts.md §1). Int is
// spec-model/2's whole number from -2^63 to 2^63 - 1, an `int` without
// `natural` (contracts.md §1, spec-model/2; records/console-design.md D145),
// which a service view of spec-model/1 never gives. Other is any type a
// console does not edit (Set, a record).
#[seq(109)]
enum ValueKind { Text, Natural, Int, Decimal, Duration, Bool, Member, Optional, List, Map, Other }

// A field of a service type other than its machine field and signatures:
// its name, the canonical text of its type, its kind, and whether it is a
// scope or a derived field.
// Open: the name identifies a field among the fields of a list (ir.spec,
// RepeatKey). Needs a rule over each list that holds the records; a rule
// over all instances of the type is another rule.
#[seq(110)]
#[rules([
self.name != "",
self.typeText != "",
identity(self.name)
])]
struct ServiceField {
    name: String;
    typeText: String;
    kind: ValueKind;
    #[default(false)]
    scope: Bool;
    #[default(false)]
    derived: Bool;
}

// A parameter of an event, or a part of one: its name, its label, the
// canonical text of its type, its kind, for a closed set or an inline enum
// its members, and its parts, the inputs of the values it holds: an
// Optional's value is its part `value` (records/console-design.md D77), each
// item of a List its part `item` (D78), each entry of a Map its parts `key`
// and `value` (D79). A parameter's name is its key in `args` and its label
// is its name; a part's label is the label of the input that holds it: a
// screen names the part by a message of its own (`{label} value`,
// records/console-design.md D83), so the service view holds no word of a
// page. A part is never an Optional: an absent value has no tagged value
// inside another (contracts.md §1, absent is no kind). An input of another
// kind is refused when the console is built. `closedSet` is the name of a
// Member input's closed set when the service is built from spec-model/2,
// whose member value names it (`member{type, name}`), and empty otherwise.
// Open: the name identifies an input among the inputs of a list. Needs a
// rule over each list that holds the records; a rule over all instances
// of the type is another rule.
#[seq(111)]
#[rules([
self.name != "",
self.label != "",
self.typeText != "",
self.kind != ValueKind.Other,
!(self.kind == ValueKind.Member) || spec01::nonempty(self.members),
!(self.kind != ValueKind.Member) || spec01::empty(self.members),
spec01::unique(self.members),
!(self.closedSet != "") || self.kind == ValueKind.Member,
!(self.kind == ValueKind.Optional || self.kind == ValueKind.List) || spec01::length(self.parts) == spec01::natural(1),
all(self.parts, |p| !(self.kind == ValueKind.Optional) || p.name == "value"),
all(self.parts, |p| !(self.kind == ValueKind.List) || p.name == "item"),
!(self.kind == ValueKind.Map) || spec01::length(self.parts) == spec01::natural(2),
all(self.parts, |p| !(self.kind == ValueKind.Map) || (p.name == "key" || p.name == "value")),
!(self.kind != ValueKind.Optional && self.kind != ValueKind.List && self.kind != ValueKind.Map) || spec01::empty(self.parts),
all(self.parts, |p| p.kind != ValueKind.Optional),
spec01::unique(self.parts),
spec01::unique(map(self.parts, |item| item.name)),
identity(self.name)
])]
struct ServiceInput {
    name: String;
    label: String;
    typeText: String;
    kind: ValueKind;
    #[default([])]
    members: List<String>;
    #[default("")]
    closedSet: String;
    #[default([])]
    parts: List<ServiceInput>;
}

// A signature field of a service type: its inputs in declaration order, the
// members of the closed set it refuses with, the states of its type's
// machine a transition on it starts from, refused or not, in the machine's
// order (`from`, records/console-design.md D116; none without a machine),
// and the path of the route that fires it: the first route of the
// service's route table that fires it (spec docs/routes.md §4, §8.4), a
// `fire T.e` route before a `fire T` route, written relative without its
// leading `/` (`api/todotasks/{id}/{event}`, `todos/{id}/done`); its `{id}`
// takes the instance and the `{event}` of a `fire T` route the event's name
// (records/console-design.md D160). Its results are no inputs.
// One input per name.
// Open: the name identifies an event among the events of a list. Needs a
// rule over each list that holds the records; a rule over all instances
// of the type is another rule.
#[seq(112)]
#[rules([
self.name != "",
self.firePath != "",
!spec01::startsWith(self.firePath, "/"),
spec01::unique(self.inputs),
spec01::unique(self.refusals),
spec01::unique(self.from),
spec01::unique(map(self.inputs, |item| item.name)),
identity(self.name)
])]
struct ServiceEvent {
    name: String;
    firePath: String;
    #[default([])]
    inputs: List<ServiceInput>;
    #[default([])]
    refusals: List<String>;
    #[default([])]
    from: List<String>;
}

// A transition of a service type's machine, with its declaration index and
// the refusal it names.
// Open: the declaration index identifies a transition among the
// transitions of a list. Needs a rule over each list that holds the
// records; a rule over all instances of the type is another rule.
#[seq(113)]
#[rules([
self.from != "",
self.to != "",
self.event != "",
self.refusal != "",
identity(self.index)
])]
struct ServiceTransition {
    index: Natural;
    from: String;
    to: String;
    event: String;
    refusal: String?;
}

// A type the service serves, one the targets of its route table name (spec
// docs/routes.md §4): its name, the path of its first `list` route, written
// relative without its leading `/` (`api/todotasks`, spec docs/routes.md
// §8.4, records/console-design.md D160), its machine field, states and
// transitions, its fields and events in declaration order, and the refusal
// members of its events. A type without a machine has no state field and no
// states. `graph` is its machine as a state graph (graph.spec StateGraph,
// records/console-design.md D121): the states as nodes, the initial one
// marked, and one edge per ordered pair of states a transition joins, in
// the order of its first transition, with the labels `event` or `event
// refused R` and the indices of its transitions, as entaxis-studio's data
// holds a machine's graph. `moves` is the graph of its moves alone, the
// transitions that are no refusal (records/console-design.md D126): the
// same nodes, and one edge per ordered pair of states a move joins, with
// the label `event` and the indices of its moves; a refusal changes no
// state, and the console's table of transitions lists it. `model` is the
// model the service is built from, which decides the API a console reads:
// spec-model/1's (spec docs/build.md §5) or spec-model/2's,
// `spec-service/4` (§5.1; records/spec-0.3.md).
// Open: a machine has a state field and states, and no state field
// none. Needs `present` evaluated at check time.
// Fields and events have distinct names, and each transition names
// declared states, an event and a refusal of the type.
// The transitions' indices are in declaration order: each transition
// stands at the position its index names (the index of a list,
// spec-plugin/3; records/console-design.md D164).
// Open: the name identifies a service type among the types of a list.
// Needs a rule over each list that holds the records; a rule over all
// instances of the type is another rule.
#[seq(114)]
#[rules([
self.name != "",
self.listPath != "",
!spec01::startsWith(self.listPath, "/"),
self.stateField != "",
spec01::unique(self.states),
spec01::unique(self.transitions),
spec01::unique(self.fields),
spec01::unique(self.events),
spec01::unique(self.refusals),
!spec01::empty(self.states) || spec01::empty(self.transitions),
spec01::present(self.stateField) == spec01::nonempty(self.states),
spec01::present(self.graph) == spec01::nonempty(self.states),
spec01::present(self.moves) == spec01::nonempty(self.states),
spec01::unique(map(self.fields, |item| item.name)),
spec01::unique(map(self.events, |item| item.name)),
all(self.fields, |f| !spec01::contains(map(self.events, |item| item.name), f.name)),
all(self.transitions, |t| spec01::contains(self.states, t.from) && spec01::contains(self.states, t.to) && spec01::contains(map(self.events, |item| item.name), t.event)),
all(self.transitions, |t| spec01::contains(self.refusals, t.refusal)),
all(self.transitions, |t| t.index < spec01::count(self.transitions) && self.transitions[t.index] == t),
identity(self.name)
])]
struct ServiceType {
    name: String;
    listPath: String;
    #[default(ValueModel.SpecModel1)]
    model: ValueModel;
    stateField: String?;
    #[default([])]
    states: List<String>;
    #[default([])]
    transitions: List<ServiceTransition>;
    graph: StateGraph?;
    moves: StateGraph?;
    #[default([])]
    fields: List<ServiceField>;
    #[default([])]
    events: List<ServiceEvent>;
    #[default([])]
    refusals: List<String>;
}

// The service types of a model.
// One type per name and per list path.
#[seq(115)]
#[rules([
spec01::unique(self.types),
spec01::unique(map(self.types, |item| item.name)),
spec01::unique(map(self.types, |item| item.listPath))
])]
struct Service {
    #[default([])]
    types: List<ServiceType>;
}

// One field value of an instance, as the API lists it: the field and its
// value, a value of any type in the tagged form of docs/contracts.md §1
// (the built-in type Value, spec batch 2b), shown as a value of its kind
// shows: a text as it is, any other kind as its canonical text. A binding
// reads its `kind` and the `items` of a list (records/console-design.md
// D117).
// Open: the field identifies an entry among the values of an instance.
// Needs a rule over each list that holds the records; a rule over all
// instances of the type is another rule.
#[seq(116)]
#[rules([
self.field != "",
identity(self.field)
])]
struct ValueEntry {
    field: String;
    value: Any;
}

// A derived field of an instance whose evaluation stopped with a named run
// error (adr-0044, run.md rev 5): the field and the run error's own code,
// such as `number-overflow`. The field has no value then, and is not among
// the instance's values.
// Open: the field identifies an entry among the run errors of an
// instance. Needs a rule over each list that holds the records; a rule
// over all instances of the type is another rule.
#[seq(117)]
#[rules([
self.field != "",
self.runError != "",
identity(self.field)
])]
struct RunErrorEntry {
    field: String;
    runError: String;
}

// An instance as the API lists it (run.md rev 5, `{name, type, state,
// values, runErrors}`): its name, its state (empty for a type without a
// machine, as a trace's `from`), its field values in the API's order and
// the derived fields in error, each of which the API gives as an object
// keyed by field; `runErrors` is absent when no field is in error. The
// runtime decodes an answer by these fields (records/console-design.md D42)
// and refuses a member they do not name unless the use names it unread
// (D109), as the console's list does `type`, which no field can name.
// Open: the name identifies an instance among the instances of a list.
// Needs a rule over each list that holds the records; a rule over all
// instances of the type is another rule.
#[seq(118)]
#[rules([
self.name != "",
spec01::unique(self.values),
spec01::unique(self.runErrors),
identity(self.name)
])]
struct ServiceInstance {
    name: String;
    #[default("")]
    state: String;
    #[default([])]
    values: List<ValueEntry>;
    #[default([])]
    runErrors: List<RunErrorEntry>;
}

// A run error on `spec-service/4` and of `spec sim --v2 --step` (spec
// docs/build.md §5.1, An instance; schemas/4/sim-error.schema.json): its
// code (`number-overflow`), its message and the node of what stopped.
#[seq(119)]
#[rules([
self.code != "",
self.node != ""
])]
struct RunError {
    code: String;
    #[default("")]
    message: String;
    node: String?;
}

// A let of an instance on `spec-service/4` whose evaluation stopped: the
// let and its run error. The let's value is unknown then. The API gives
// them as an object keyed by the let.
// Open: the let identifies an entry among the run errors of an instance.
// Needs a rule over each list that holds the records; a rule over all
// instances of the type is another rule.
#[seq(120)]
#[rules([
self.field != "",
identity(self.field)
])]
struct LetRunError {
    field: String;
    runError: RunError;
}

// An operation an instance admits now on `spec-service/4` (spec
// docs/build.md §5.1, An instance): none of its requires gives false at the
// instance's state with no facts and no step. `unknown` when one gives
// unknown before any gives false; `runError` when one stopped. An operation
// whose requires give false is not listed. Outcomes and the lifecycle take
// no part, so a listed operation may still answer `no-outcome`.
// Open: the name identifies an operation among the commands or queries
// of an instance. Needs a rule over each list that holds the records; a
// rule over all instances of the type is another rule.
#[seq(121)]
#[rules([
self.name != "",
identity(self.name)
])]
struct Availability {
    name: String;
    #[default(false)]
    unknown: Bool;
    runError: RunError?;
}

// An instance as `spec-service/4` lists it (spec docs/build.md §5.1, An
// instance; the state of `spec sim --v2 --step`): its name, its lifecycle
// state (empty without one), its params, state fields and lets, each by
// name a value of spec-model/2 (a let unknown when the service gives JSON
// null), the lets in error, and the commands and queries it admits now. A
// served record gives its `fields` only. The API gives the values and the
// run errors as objects keyed by name. The runtime decodes it by these
// fields with the values of spec-model/2 (the use's `values`), and the
// console's list names `type` unread.
// Open: the name identifies an instance among the instances of a list.
// Needs a rule over each list that holds the records; a rule over all
// instances of the type is another rule.
#[seq(122)]
#[rules([
self.name != "",
spec01::unique(self.params),
spec01::unique(self.state),
spec01::unique(self.lets),
spec01::unique(self.fields),
spec01::unique(self.runErrors),
spec01::unique(self.commands),
spec01::unique(self.queries),
identity(self.name)
])]
struct ServiceInstance4 {
    name: String;
    #[default("")]
    lifecycle: String;
    #[default([])]
    params: List<ValueEntry>;
    #[default([])]
    state: List<ValueEntry>;
    #[default([])]
    lets: List<ValueEntry>;
    #[default([])]
    fields: List<ValueEntry>;
    #[default([])]
    runErrors: List<LetRunError>;
    #[default([])]
    commands: List<Availability>;
    #[default([])]
    queries: List<Availability>;
}

// The outcome of a step (docs/contracts.md §3, firing rule 4, and the
// initial line): `moved`, `refused`, `unknown`, `ambiguous`, `initial`.
#[seq(123)]
enum StepOutcome { Moved, Refused, Unknown, Ambiguous, Initial }

// The answer to an event: one line of a trace (docs/contracts.md §4). The
// refusal is the member a refusal transition names, on a moved line only;
// `set` maps each updated field to its new value's canonical text, and
// `answer` each result the transition answered to its value's canonical
// text (records/console-design.md D109). A moved event can name the
// transition it took (Spec contracts §4, firing rule 9). Earlier services
// omit the node. The v2 answer below calls its own node `transition`.
// Open: needs `present` evaluated at check time.
#[seq(124)]
#[rules([
self.instance != "",
self.refusal != "",
spec01::unique(self.violations),
!(self.outcome != StepOutcome.Moved) || self.to == self.from,
!(self.outcome == StepOutcome.Initial) || self.step == spec01::natural(0) && self.event == "",
!(self.step == spec01::natural(0)) || self.outcome == StepOutcome.Initial,
!spec01::present(self.refusal) || self.outcome == StepOutcome.Moved,
!spec01::present(self.node) || self.outcome == StepOutcome.Moved,
self.node != ""
])]
struct TraceLine {
    step: Natural;
    instance: String;
    event: String;
    from: String;
    to: String;
    outcome: StepOutcome;
    node: String?;
    refusal: String?;
    #[default({})]
    set: Map<String, String>;
    #[default({})]
    answer: Map<String, String>;
    #[default([])]
    violations: List<String>;
}

// The outcome of a step of a run on spec-model/2, or of the initial line
// (spec docs/contracts.md §4, On spec-model/2; schemas/4/trace-line.schema.json,
// G20): `moved`, `refused`, `unknown`, `answered` (a query's step), `initial`.
// The first outcome whose conditions hold is taken, so no step is ambiguous
// (C10).
#[seq(125)]
enum StepOutcome4 { Moved, Refused, Unknown, Answered, Initial }

// The answer to an operation on spec-service/4: an initial line or the line
// of a step of a trace on spec-model/2 (records/spec-0.3.md); ui::TraceLine
// is the line of spec-model/1, which a service built from it answers. `event` names the operation,
// a command or a query. `transition` is the node id of what the step took,
// on every line of a step and on no initial line: the outcome taken, the
// require that refused or gave unknown, the outcome whose condition gave
// unknown, or the operation when no outcome takes the call. `refusal` is the
// reason on every refused line (`no-outcome` when no outcome takes the call)
// and on an unknown line a require gave, never on a moved or answered line.
// `set` maps each state field the outcome wrote to its new value's canonical
// text, never `unknown`; `answer` maps the answer, a struct's by field, to
// canonical text (records/console-design.md D109). `violations` are the
// invariants that are false, `unknown` those left unknown by computed values
// (failures), `open` those left unknown only by open requirements, reported
// and no failure (N2).
// Open: needs `present` and `absent` evaluated at check time.
#[seq(126)]
#[rules([
self.instance != "",
self.refusal != "",
self.transition != "",
spec01::unique(self.violations),
spec01::unique(self.unknown),
spec01::unique(self.open),
!(self.outcome != StepOutcome4.Moved) || self.to == self.from,
!(self.outcome == StepOutcome4.Initial) || self.step == spec01::natural(0) && self.event == "",
!(self.step == spec01::natural(0)) || self.outcome == StepOutcome4.Initial,
!(self.outcome != StepOutcome4.Initial) || self.event != "",
!(self.outcome == StepOutcome4.Initial) || spec01::absent(self.transition),
!(self.outcome != StepOutcome4.Initial) || spec01::present(self.transition),
!(self.outcome == StepOutcome4.Refused) || spec01::present(self.refusal),
!spec01::present(self.refusal) || (self.outcome == StepOutcome4.Refused || self.outcome == StepOutcome4.Unknown)
])]
struct TraceLine4 {
    step: Natural;
    instance: String;
    event: String;
    transition: String?;
    from: String;
    to: String;
    outcome: StepOutcome4;
    refusal: String?;
    #[default({})]
    set: Map<String, String>;
    #[default({})]
    answer: Map<String, String>;
    #[default([])]
    violations: List<String>;
    #[default([])]
    unknown: List<String>;
    #[default([])]
    open: List<String>;
}
