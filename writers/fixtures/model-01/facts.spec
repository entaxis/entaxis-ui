spec 0.1

# What a page shows of the declarations of the model it is built from
# (records/console-design.md D235): a system with the values its params
# declare, their units and their sources, and a system that refines another
# as a level, with the figures spec judged it by. An argument of form
# Declared gives them to a parameter of the page's entry. No unit declares
# an instance of Quantity, DeclaredParameter, System, LevelStep, PartFigure,
# RolledUp, Abstracted, Fidelity, Increase or Level: the writer gives the
# value from the writer's request, so a page types no value and no unit of
# the model a second time.
# Open: no two items of one list hold one identity, so a repetition keys them
# by it. Needs a rule over the items of a list that holds the record.

package ui

# One param a page shows of a declared system, and what the page calls it.
# Without a label the page shows the param's own name.
type ParameterPick {
    parameter : Text
    label : Option<Text>

    check parameter != ""
    check label != ""
}

# One system an argument of form Declared names: `system` as a unit writes
# its name, and `variant` one of the system's variants, whose values stand in
# place of the declared ones. The model says of no variant where its values
# come from, so `source` names it, a source that a package of the model
# declares: the params the variant changes cite it. `parameters` are the
# params the page shows, in its order; none are shown where it names none.
# `key` tells the systems of a list apart and is free for the page to choose.
# It is a text as Argument.record is: spec has no type for a reference to a
# system, so the writer holds each name to the model and refuses any other.
type Declared {
    key : Text
    system : Text
    variant : Option<Text>
    source : Option<Text>
    parameters : List<ParameterPick> = []

    check key != ""
    check system != ""
    check variant != ""
    check source != ""
    check present(source) implies present(variant)
    check unique(parameters)
    check unique(parameters.parameter)
}

# A value of the model as a page reads it. `value` is the value as the model
# holds it, a number in its shortest decimal form, and `unit` the unit its
# param declares, empty without one. `text` is what a reader sees: a number
# with at least three digits that count, its unit behind it, and in front of
# a unit that takes one the prefix that keeps the number between 1 and 1000
# (`0.0006` and `W` is `600 µW`).
type Quantity {
    value : Text
    unit : Text
    text : Text

    check value != ""
    check text != ""
}

# A param of a system as it is declared. `source` is the key of the source
# that it cites, absent when it cites none, and `changed` says that the
# variant of the argument gives the value.
type DeclaredParameter {
    name : Text
    label : Text
    summary : Option<Text>
    value : Quantity
    source : Option<Text>
    changed : Bool

    check identity(name)
    check name != ""
    check label != ""
}

# A system of the model: its qualified name, the lines written above it, the
# params the page asked for and the names of its scenarios.
type System {
    key : Text
    name : Text
    summary : Option<Text>
    variant : Option<Text>
    parameters : List<DeclaredParameter>
    scenarios : List<Text>

    check identity(key)
    check key != ""
    check name != ""
    check unique(scenarios)
}

# One system on the way from the top of a chain of refinements down to a
# level, the level itself the last. `detail` counts what the system holds
# (Fidelity.detail), and `increase` is what it adds to the one before it,
# with its sign; the first adds nothing and has none.
type LevelStep {
    name : Text
    level : Natural
    detail : Natural
    increase : Option<Text>

    check identity(name)
    check name != ""
}

# The share of one part in a quantity that is rolled up.
type PartFigure {
    part : Text
    value : Quantity

    check identity(part)
    check part != ""
}

# How a level gets a quantity from its parts: their sum, the largest of them,
# or its own param.
type RollUpHow = Sum | Max | Own

# A quantity a level rolls up, held to the budget of the level above. `parts`
# are the parts that count, and none of a quantity of its own.
type RolledUp {
    quantity : Text
    how : RollUpHow
    value : Quantity
    budget : Quantity
    within : Bool
    parts : List<PartFigure>

    check identity(quantity)
    check quantity != ""
    check how == Own implies parts == []
}

# A quantity of the level above that a level derives again from its own
# params and parts: the value it derives, the one declared above, the
# difference as a share of the declared one, and the largest share that the
# level allows. `error` is absent where the declared value is 0 and the
# derived one is not.
type Abstracted {
    quantity : Text
    derived : Quantity
    declared : Quantity
    error : Option<Quantity>
    bound : Quantity
    within : Bool

    check identity(quantity)
    check quantity != ""
}

# How much a system says, counted over the system and all of its parts, each
# system once: `params` are the numeric ones, `cited` those of them that name
# a source, and `citedShare` their share in percent.
type Fidelity {
    systems : Natural
    parts : Natural
    params : Natural
    cited : Natural
    citedShare : Quantity
    state : Natural
    operations : Natural
    flows : Natural
    scenarios : Natural
    detail : Natural

    check cited <= params
}

# What a level adds to each count of Fidelity over the level it refines, with
# its sign: a level may hold less of one than the level above.
type Increase {
    systems : Text
    parts : Text
    params : Text
    cited : Text
    state : Text
    operations : Text
    flows : Text
    scenarios : Text
    detail : Text
}

# A system as a level of a chain of refinements, in the words the definition
# of the language has for its record: the number it gives itself, 0 where it
# gives none, the system it refines with the part of it, `refined`
# the system that it is held to, and `kept` the scenarios of that system,
# which run here too. A system that refines nothing is the top of a chain and
# has none of these. The definition's `problems` are left out, since a model
# that has one does not check and gets no page. `key` is the key of its
# system, since a repetition takes its key from the item itself.
type Level {
    key : Text
    system : System
    level : Natural
    refines : Option<Text>
    part : Option<Text>
    refined : Option<Text>
    chain : List<LevelStep>
    rollUp : List<RolledUp>
    abstracts : List<Abstracted>
    kept : List<Text>
    fidelity : Fidelity
    increase : Option<Increase>

    check identity(key)
    check key == system.key
    check present(refines) == present(refined)
    check present(refines) == present(increase)
    check present(refines) or absent(part) and rollUp == [] and abstracts == [] and kept == []
    check chain != []
    check unique(chain.name)
    check unique(rollUp.quantity)
    check unique(abstracts.quantity)
    check unique(kept)
}
