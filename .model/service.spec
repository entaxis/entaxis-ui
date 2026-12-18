spec 0.1

# The service view and the values of the service API: what a generic
# console reads from a service model at build time, and what it decodes
# from the API at run time (records/console-design.md §2.1, §2.2). A writer
# derives the Service from the checked model and the route table of its
# request (spec-plugin/3, spec docs/routes.md §8.4) and binds it to an entry
# argument of its type; no unit holds one, so nothing drifts from the model
# or the table. Nothing is inferred from names, and no path from a type.

package ui

# The kind of a field's or an input's value: the control it takes and how
# the value is encoded (docs/contracts.md §1 of the spec repository):
# Decimal as the member named by its canonical numeral, Duration in
# milliseconds, Optional (an `Option`) as its value when it is given and
# as no value when it is absent, which `args` leaves out (contracts.md §2),
# List as the list of its items, Map as the list of its entries, each the
# list of its key and value, keys distinct (contracts.md §1). Int is
# spec-model/2's whole number from -2^63 to 2^63 - 1, an `int` without
# `natural` (contracts.md §1, spec-model/2; records/console-design.md D145),
# which a service view of spec-model/1 never gives. Other is any type a
# console does not edit (Set, a record).
type ValueKind = Text | Natural | Int | Decimal | Duration | Bool | Member | Optional | List | Map | Other

# A field of a service type other than its machine field and signatures:
# its name, the canonical text of its type, its kind, and whether it is a
# scope or a derived field.
type ServiceField {
    name : Text
    typeText : Text
    kind : ValueKind
    scope : Bool = false
    derived : Bool = false

    check name != ""
    check typeText != ""
    # Open: the name identifies a field among the fields of a list (ir.spec,
    # RepeatKey). Needs a rule over each list that holds the records; a rule
    # over all instances of the type is another rule.
    check identity(name)
}

# A parameter of an event, or a part of one: its name, its label, the
# canonical text of its type, its kind, for a closed set or an inline enum
# its members, and its parts, the inputs of the values it holds: an
# Optional's value is its part `value` (records/console-design.md D77), each
# item of a List its part `item` (D78), each entry of a Map its parts `key`
# and `value` (D79). A parameter's name is its key in `args` and its label
# is its name; a part's label is the label of the input that holds it: a
# screen names the part by a message of its own (`{label} value`,
# records/console-design.md D83), so the service view holds no word of a
# page. A part is never an Optional: an absent value has no tagged value
# inside another (contracts.md §1, absent is no kind). An input of another
# kind is refused when the console is built. `closedSet` is the name of a
# Member input's closed set when the service is built from spec-model/2,
# whose member value names it (`member{type, name}`), and empty otherwise.
type ServiceInput {
    name : Text
    label : Text
    typeText : Text
    kind : ValueKind
    members : List<Text> = []
    closedSet : Text = ""
    parts : List<ServiceInput> = []

    check name != ""
    check label != ""
    check typeText != ""
    check kind != Other
    check kind == Member implies nonempty(members)
    check kind != Member implies empty(members)
    check unique(members)
    check closedSet != "" implies kind == Member
    check kind == Optional or kind == List implies length(parts) == 1
    check all p in parts : kind == Optional implies p.name == "value"
    check all p in parts : kind == List implies p.name == "item"
    check kind == Map implies length(parts) == 2
    check all p in parts : kind == Map implies p.name == "key" or p.name == "value"
    check kind != Optional and kind != List and kind != Map implies empty(parts)
    check all p in parts : p.kind != Optional
    check unique(parts)
    check unique(parts.name)
    # Open: the name identifies an input among the inputs of a list. Needs a
    # rule over each list that holds the records; a rule over all instances
    # of the type is another rule.
    check identity(name)
}

# A signature field of a service type: its inputs in declaration order, the
# members of the closed set it refuses with, the states of its type's
# machine a transition on it starts from, refused or not, in the machine's
# order (`from`, records/console-design.md D116; none without a machine),
# and the path of the route that fires it: the first route of the
# service's route table that fires it (spec docs/routes.md §4, §8.4), a
# `fire T.e` route before a `fire T` route, written relative without its
# leading `/` (`api/todotasks/{id}/{event}`, `todos/{id}/done`); its `{id}`
# takes the instance and the `{event}` of a `fire T` route the event's name
# (records/console-design.md D160). Its results are no inputs.
type ServiceEvent {
    name : Text
    firePath : Text
    inputs : List<ServiceInput> = []
    refusals : List<Text> = []
    from : List<Text> = []

    check name != ""
    check firePath != ""
    check not startsWith(firePath, "/")
    check unique(inputs)
    check unique(refusals)
    check unique(from)
    # One input per name.
    check unique(inputs.name)
    # Open: the name identifies an event among the events of a list. Needs a
    # rule over each list that holds the records; a rule over all instances
    # of the type is another rule.
    check identity(name)
}

# A transition of a service type's machine, with its declaration index and
# the refusal it names.
type ServiceTransition {
    index : Natural
    from : Text
    to : Text
    event : Text
    refusal : Option<Text>

    check from != ""
    check to != ""
    check event != ""
    check refusal != ""
    # Open: the declaration index identifies a transition among the
    # transitions of a list. Needs a rule over each list that holds the
    # records; a rule over all instances of the type is another rule.
    check identity(index)
}

# A type the service serves, one the targets of its route table name (spec
# docs/routes.md §4): its name, the path of its first `list` route, written
# relative without its leading `/` (`api/todotasks`, spec docs/routes.md
# §8.4, records/console-design.md D160), its machine field, states and
# transitions, its fields and events in declaration order, and the refusal
# members of its events. A type without a machine has no state field and no
# states. `graph` is its machine as a state graph (graph.spec StateGraph,
# records/console-design.md D121): the states as nodes, the initial one
# marked, and one edge per ordered pair of states a transition joins, in
# the order of its first transition, with the labels `event` or `event
# refused R` and the indices of its transitions, as entaxis-studio's data
# holds a machine's graph. `moves` is the graph of its moves alone, the
# transitions that are no refusal (records/console-design.md D126): the
# same nodes, and one edge per ordered pair of states a move joins, with
# the label `event` and the indices of its moves; a refusal changes no
# state, and the console's table of transitions lists it. `model` is the
# model the service is built from, which decides the API a console reads:
# spec-model/1's (spec docs/build.md §5) or spec-model/2's,
# `spec-service/4` (§5.1; records/spec-0.3.md).
type ServiceType {
    name : Text
    listPath : Text
    model : ValueModel = SpecModel1
    stateField : Option<Text>
    states : List<Text> = []
    transitions : List<ServiceTransition> = []
    graph : Option<StateGraph>
    moves : Option<StateGraph>
    fields : List<ServiceField> = []
    events : List<ServiceEvent> = []
    refusals : List<Text> = []

    check name != ""
    check listPath != ""
    check not startsWith(listPath, "/")
    check stateField != ""
    check unique(states)
    check unique(transitions)
    check unique(fields)
    check unique(events)
    check unique(refusals)
    check empty(states) implies empty(transitions)
    # Open: a machine has a state field and states, and no state field
    # none. Needs `present` evaluated at check time.
    check present(stateField) == nonempty(states)
    check present(graph) == nonempty(states)
    check present(moves) == nonempty(states)
    # Fields and events have distinct names, and each transition names
    # declared states, an event and a refusal of the type.
    check unique(fields.name)
    check unique(events.name)
    check all f in fields : not contains(events.name, f.name)
    check all t in transitions : contains(states, t.from) and contains(states, t.to) and contains(events.name, t.event)
    check all t in transitions : contains(refusals, t.refusal)
    # Open: the transitions' indices are in declaration order, each
    # transition at the position its index names. spec-plugin/3 decides it
    # with the index of a list, `all t in transitions : t.index <
    # count(transitions) and transitions[t.index] == t` (records/console-design.md
    # D164), but spec-model/2's `embed` at w16-sysn bec9bb4 refuses the index
    # of a list (B2), and the console's build travels over spec-plugin/4 as
    # one model of spec-model/2, so the rule stays open until B2 carries it
    # (records/spec-0.3.md).
    check declaredMembers(transitions)
    # Open: the name identifies a service type among the types of a list.
    # Needs a rule over each list that holds the records; a rule over all
    # instances of the type is another rule.
    check identity(name)
}

# The service types of a model.
type Service {
    types : List<ServiceType> = []

    check unique(types)
    # One type per name and per list path.
    check unique(types.name)
    check unique(types.listPath)
}

# One field value of an instance, as the API lists it: the field and its
# value, a value of any type in the tagged form of docs/contracts.md §1
# (the built-in type Value, spec batch 2b), shown as a value of its kind
# shows: a text as it is, any other kind as its canonical text. A binding
# reads its `kind` and the `items` of a list (records/console-design.md
# D117).
type ValueEntry {
    field : Text
    value : Value

    check field != ""
    # Open: the field identifies an entry among the values of an instance.
    # Needs a rule over each list that holds the records; a rule over all
    # instances of the type is another rule.
    check identity(field)
}

# A derived field of an instance whose evaluation stopped with a named run
# error (adr-0044, run.md rev 5): the field and the run error's own code,
# such as `number-overflow`. The field has no value then, and is not among
# the instance's values.
type RunErrorEntry {
    field : Text
    runError : Text

    check field != ""
    check runError != ""
    # Open: the field identifies an entry among the run errors of an
    # instance. Needs a rule over each list that holds the records; a rule
    # over all instances of the type is another rule.
    check identity(field)
}

# An instance as the API lists it (run.md rev 5, `{name, type, state,
# values, runErrors}`): its name, its state (empty for a type without a
# machine, as a trace's `from`), its field values in the API's order and
# the derived fields in error, each of which the API gives as an object
# keyed by field; `runErrors` is absent when no field is in error. The
# runtime decodes an answer by these fields (records/console-design.md D42)
# and refuses a member they do not name unless the use names it unread
# (D109), as the console's list does `type`, which no field can name.
type ServiceInstance {
    name : Text
    state : Text = ""
    values : List<ValueEntry> = []
    runErrors : List<RunErrorEntry> = []

    check name != ""
    check unique(values)
    check unique(runErrors)
    # Open: the name identifies an instance among the instances of a list.
    # Needs a rule over each list that holds the records; a rule over all
    # instances of the type is another rule.
    check identity(name)
}

# A run error on `spec-service/4` and of `spec sim --v2 --step` (spec
# docs/build.md §5.1, An instance; schemas/4/sim-error.schema.json): its
# code (`number-overflow`), its message and the node of what stopped.
type RunError {
    code : Text
    message : Text = ""
    node : Option<Text>

    check code != ""
    check node != ""
}

# A let of an instance on `spec-service/4` whose evaluation stopped: the
# let and its run error. The let's value is unknown then. The API gives
# them as an object keyed by the let.
type LetRunError {
    field : Text
    runError : RunError

    check field != ""
    # Open: the let identifies an entry among the run errors of an instance.
    # Needs a rule over each list that holds the records; a rule over all
    # instances of the type is another rule.
    check identity(field)
}

# An operation an instance admits now on `spec-service/4` (spec
# docs/build.md §5.1, An instance): none of its requires gives false at the
# instance's state with no facts and no step. `unknown` when one gives
# unknown before any gives false; `runError` when one stopped. An operation
# whose requires give false is not listed. Outcomes and the lifecycle take
# no part, so a listed operation may still answer `no-outcome`.
type Availability {
    name : Text
    unknown : Bool = false
    runError : Option<RunError>

    check name != ""
    # Open: the name identifies an operation among the commands or queries
    # of an instance. Needs a rule over each list that holds the records; a
    # rule over all instances of the type is another rule.
    check identity(name)
}

# An instance as `spec-service/4` lists it (spec docs/build.md §5.1, An
# instance; the state of `spec sim --v2 --step`): its name, its lifecycle
# state (empty without one), its params, state fields and lets, each by
# name a value of spec-model/2 (a let unknown when the service gives JSON
# null), the lets in error, and the commands and queries it admits now. A
# served record gives its `fields` only. The API gives the values and the
# run errors as objects keyed by name. The runtime decodes it by these
# fields with the values of spec-model/2 (the use's `values`), and the
# console's list names `type` unread.
type ServiceInstance4 {
    name : Text
    lifecycle : Text = ""
    params : List<ValueEntry> = []
    state : List<ValueEntry> = []
    lets : List<ValueEntry> = []
    fields : List<ValueEntry> = []
    runErrors : List<LetRunError> = []
    commands : List<Availability> = []
    queries : List<Availability> = []

    check name != ""
    check unique(params)
    check unique(state)
    check unique(lets)
    check unique(fields)
    check unique(runErrors)
    check unique(commands)
    check unique(queries)
    # Open: the name identifies an instance among the instances of a list.
    # Needs a rule over each list that holds the records; a rule over all
    # instances of the type is another rule.
    check identity(name)
}

# The outcome of a step (docs/contracts.md §3, firing rule 4, and the
# initial line): `moved`, `refused`, `unknown`, `ambiguous`, `initial`.
type StepOutcome = Moved | Refused | Unknown | Ambiguous | Initial

# The answer to an event: one line of a trace (docs/contracts.md §4). The
# refusal is the member a refusal transition names, on a moved line only;
# `set` maps each updated field to its new value's canonical text, and
# `answer` each result the transition answered to its value's canonical
# text (records/console-design.md D109).
type TraceLine {
    step : Natural
    instance : Text
    event : Text
    from : Text
    to : Text
    outcome : StepOutcome
    refusal : Option<Text>
    set : Map<Text, Text> = []
    answer : Map<Text, Text> = []
    violations : List<Text> = []

    check instance != ""
    check refusal != ""
    check unique(violations)
    check outcome != Moved implies to == from
    check outcome == Initial implies step == 0 and event == ""
    check step == 0 implies outcome == Initial
    # Open: needs `present` evaluated at check time.
    check present(refusal) implies outcome == Moved
}

# The outcome of a step of a run on spec-model/2, or of the initial line
# (spec docs/contracts.md §4, On spec-model/2; schemas/4/trace-line.schema.json,
# G20): `moved`, `refused`, `unknown`, `answered` (a query's step), `initial`.
# The first outcome whose conditions hold is taken, so no step is ambiguous
# (C10).
type StepOutcome4 = Moved | Refused | Unknown | Answered | Initial

# The answer to an operation on spec-service/4: an initial line or the line
# of a step of a trace on spec-model/2 (records/spec-0.3.md); ui::TraceLine
# is the line of spec-model/1, which a service built from it answers. `event` names the operation,
# a command or a query. `transition` is the node id of what the step took,
# on every line of a step and on no initial line: the outcome taken, the
# require that refused or gave unknown, the outcome whose condition gave
# unknown, or the operation when no outcome takes the call. `refusal` is the
# reason on every refused line (`no-outcome` when no outcome takes the call)
# and on an unknown line a require gave, never on a moved or answered line.
# `set` maps each state field the outcome wrote to its new value's canonical
# text, never `unknown`; `answer` maps the answer, a struct's by field, to
# canonical text (records/console-design.md D109). `violations` are the
# invariants that are false, `unknown` those left unknown by computed values
# (failures), `open` those left unknown only by open requirements, reported
# and no failure (N2).
type TraceLine4 {
    step : Natural
    instance : Text
    event : Text
    transition : Option<Text>
    from : Text
    to : Text
    outcome : StepOutcome4
    refusal : Option<Text>
    set : Map<Text, Text> = []
    answer : Map<Text, Text> = []
    violations : List<Text> = []
    unknown : List<Text> = []
    open : List<Text> = []

    check instance != ""
    check refusal != ""
    check transition != ""
    check unique(violations)
    check unique(unknown)
    check unique(open)
    check outcome != Moved implies to == from
    check outcome == Initial implies step == 0 and event == ""
    check step == 0 implies outcome == Initial
    check outcome != Initial implies event != ""
    # Open: needs `present` and `absent` evaluated at check time.
    check outcome == Initial implies absent(transition)
    check outcome != Initial implies present(transition)
    check outcome == Refused implies present(refusal)
    check present(refusal) implies outcome == Refused or outcome == Unknown
}
