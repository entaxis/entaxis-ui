spec 0.1

# The service view and the values of the service API: what a generic
# console reads from a service model at build time, and what it decodes
# from the API at run time (records/console-design.md §2.1, §2.2). A writer
# derives the Service from the checked model and binds it to an entry
# argument of its type; no unit holds one, so nothing drifts from the model.
# Nothing is inferred from names.

package ui

# The kind of a field's or an input's value: the control it takes and how
# the value is encoded. Other is any type a console does not edit (Decimal,
# Duration, List, Map, Option, a record).
type ValueKind = Text | Natural | Bool | Member | Other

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
    # Open: the name identifies a field among the fields of a list
    # (ir.spec, RepeatKey). Needs a rule over several instances.
    check identity(name)
}

# A parameter of an event: its name, the canonical text of its type, its
# kind and, for a closed set or an inline enum, its members. An input of
# another kind is refused when the console is built.
type ServiceInput {
    name : Text
    typeText : Text
    kind : ValueKind
    members : List<Text> = []

    check name != ""
    check typeText != ""
    check kind != Other
    check kind == Member implies nonempty(members)
    check kind != Member implies empty(members)
    check unique(members)
    # Open: the name identifies an input among the inputs of a list. Needs
    # a rule over several instances.
    check identity(name)
}

# A signature field of a service type: its inputs in declaration order and
# the members of the closed set it refuses with. Its results are no inputs.
type ServiceEvent {
    name : Text
    inputs : List<ServiceInput> = []
    refusals : List<Text> = []

    check name != ""
    check unique(inputs)
    check unique(refusals)
    # Open: one input per name. Needs a projection of a field over list
    # items.
    check distinctInputs(inputs)
    # Open: the name identifies an event among the events of a list. Needs
    # a rule over several instances.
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
    # transitions of a list. Needs a rule over several instances.
    check identity(index)
}

# A record type that declares a collection: its name, the collection of its
# API paths (`api/<collection>`), its machine field, states and
# transitions, its fields and events in declaration order, and the refusal
# members of its events. A type without a machine has no state field and no
# states.
type ServiceType {
    name : Text
    collection : Text
    stateField : Option<Text>
    states : List<Text> = []
    transitions : List<ServiceTransition> = []
    fields : List<ServiceField> = []
    events : List<ServiceEvent> = []
    refusals : List<Text> = []

    check name != ""
    check collection != ""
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
    # Open: the collection is one path segment ^[a-zA-Z0-9._~-]+$. Needs a
    # built-in that matches a text pattern.
    check collectionSegment(collection)
    # Open: fields and events have distinct names, and each transition names
    # declared states, an event and a refusal of the type, with indices in
    # declaration order. Needs a projection of a field over list items,
    # quantifiers and indexed access.
    check declaredMembers(states, transitions, fields, events, refusals)
    # Open: the name identifies a service type among the types of a list.
    # Needs a rule over several instances.
    check identity(name)
}

# The service types of a model.
type Service {
    types : List<ServiceType> = []

    check unique(types)
    # Open: one type per name and per collection. Needs a projection of a
    # field over list items.
    check distinctTypes(types)
}

# One field value of an instance, as the API lists it. Open: the value,
# decoded from the tagged form of docs/contracts.md §1 and shown as its
# canonical text, has no type: spec 0.1 has no type for an arbitrary value.
type ValueEntry {
    field : Text

    check field != ""
    # Open: the field identifies an entry among the values of an instance.
    # Needs a rule over several instances.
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
    # instance. Needs a rule over several instances.
    check identity(field)
}

# An instance as the API lists it (run.md rev 5, `{name, type, state,
# values, runErrors}`): its name, its state (empty for a type without a
# machine, as a trace's `from`), its field values in the API's order and
# the derived fields in error, each of which the API gives as an object
# keyed by field; `runErrors` is absent when no field is in error. The
# runtime decodes an answer by these fields and ignores the members they do
# not name, such as `type` (records/console-design.md D42).
type ServiceInstance {
    name : Text
    state : Text = ""
    values : List<ValueEntry> = []
    runErrors : List<RunErrorEntry> = []

    check name != ""
    check unique(values)
    check unique(runErrors)
    # Open: the name identifies an instance among the instances of a list.
    # Needs a rule over several instances.
    check identity(name)
}

# The outcome of a step (docs/contracts.md §3, firing rule 4, and the
# initial line): `moved`, `refused`, `unknown`, `ambiguous`, `initial`.
type StepOutcome = Moved | Refused | Unknown | Ambiguous | Initial

# The answer to an event: one line of a trace (docs/contracts.md §4). The
# refusal is the member a refusal transition names, on a moved line only;
# `set` maps each updated field to its new value's canonical text.
type TraceLine {
    step : Natural
    instance : Text
    event : Text
    from : Text
    to : Text
    outcome : StepOutcome
    refusal : Option<Text>
    set : Map<Text, Text> = []
    violations : List<Text> = []

    check instance != ""
    check refusal != ""
    check unique(violations)
    check outcome != Moved implies to == from
    check outcome == Initial implies step == 0 and event == ""
    check step == 0 implies outcome == Initial
    # A refusal is on a moved line only. With `refusal != ""` above, this is
    # `present(refusal) implies outcome == Moved` in a form the checker and
    # the ui-web decoder evaluate (records/console-design.md D42).
    check refusal != "" implies outcome == Moved
}
