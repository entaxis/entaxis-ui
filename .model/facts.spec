spec 0.3

// What a page shows of the declarations of the model it is built from
// (records/console-design.md D235): a system with the values its params
// declare, their units and their sources, and a system that refines another
// as a level, with the figures spec judged it by. An argument of form
// Declared gives them to a parameter of the page's entry. No unit declares
// an instance of Quantity, DeclaredParameter, System, LevelStep, PartFigure,
// RolledUp, Abstracted, Fidelity, Increase or Level: the writer gives the
// value from the writer's request, so a page types no value and no unit of
// the model a second time.
// Open: no two items of one list hold one identity, so a repetition keys them
// by it. Needs a rule over the items of a list that holds the record.
package ui;

// One param a page shows of a declared system, and what the page calls it.
// Without a label the page shows the param's own name.
#[seq(151)]
#[rules([
self.parameter != "",
self.label != ""
])]
struct ParameterPick {
    parameter: String;
    label: String?;
}

// One system an argument of form Declared names: `system` as a unit writes
// its name, and `variant` one of the system's variants, whose values stand in
// place of the declared ones. The model says of no variant where its values
// come from, so `source` names it, a source that a package of the model
// declares: the params the variant changes cite it. `parameters` are the
// params the page shows, in its order; none are shown where it names none.
// `key` tells the systems of a list apart and is free for the page to choose.
// It is a text as Argument.record is: spec has no type for a reference to a
// system, so the writer holds each name to the model and refuses any other.
#[seq(152)]
#[rules([
self.key != "",
self.system != "",
self.variant != "",
self.source != "",
!spec01::present(self.source) || spec01::present(self.variant),
spec01::unique(self.parameters),
spec01::unique(map(self.parameters, |item| item.parameter))
])]
struct Declared {
    key: String;
    system: String;
    variant: String?;
    source: String?;
    #[default([])]
    parameters: List<ParameterPick>;
}

// A value of the model as a page reads it. `value` is the value as the model
// holds it, a number in its shortest decimal form, and `unit` the unit its
// param declares, empty without one. `text` is what a reader sees: a number
// with three digits that count, its unit behind it, and in front of a unit
// that takes one the prefix that keeps the number between 1 and 1000
// (`0.0006` and `W` is `0.6 mW`).
#[seq(153)]
#[rules([
self.value != "",
self.text != ""
])]
struct Quantity {
    value: String;
    unit: String;
    text: String;
}

// A param of a system as it is declared. `source` is the key of the source
// that it cites, absent when it cites none, and `changed` says that the
// variant of the argument gives the value.
#[seq(154)]
#[rules([
identity(self.name),
self.name != "",
self.label != ""
])]
struct DeclaredParameter {
    name: String;
    label: String;
    summary: String?;
    value: Quantity;
    source: String?;
    changed: Bool;
}

// A system of the model: its qualified name, the lines written above it, the
// params the page asked for and the names of its scenarios.
#[seq(155)]
#[rules([
identity(self.key),
self.key != "",
self.name != "",
spec01::unique(self.scenarios)
])]
struct System {
    key: String;
    name: String;
    summary: String?;
    variant: String?;
    parameters: List<DeclaredParameter>;
    scenarios: List<String>;
}

// One system on the way from the top of a chain of refinements down to a
// level, the level itself the last. `detail` counts what the system holds
// (Fidelity.detail), and `increase` is what it adds to the one before it,
// with its sign; the first adds nothing and has none.
#[seq(156)]
#[rules([
identity(self.name),
self.name != ""
])]
struct LevelStep {
    name: String;
    level: Natural;
    detail: Natural;
    increase: String?;
}

// The share of one part in a quantity that is rolled up.
#[seq(157)]
#[rules([
identity(self.part),
self.part != ""
])]
struct PartFigure {
    part: String;
    value: Quantity;
}

// How a level gets a quantity from its parts: their sum, the largest of them,
// or its own param.
#[seq(158)]
enum RollUpHow { Sum, Max, Own }

// A quantity a level rolls up, held to the budget of the level above. `parts`
// are the parts that count, and none of a quantity of its own.
#[seq(159)]
#[rules([
identity(self.quantity),
self.quantity != "",
!(self.how == RollUpHow.Own) || self.parts == []
])]
struct RolledUp {
    quantity: String;
    how: RollUpHow;
    value: Quantity;
    budget: Quantity;
    within: Bool;
    parts: List<PartFigure>;
}

// A quantity of the level above that a level derives again from its own
// params and parts: the value it derives, the one declared above, the
// difference as a share of the declared one, and the largest share that the
// level allows. `error` is absent where the declared value is 0 and the
// derived one is not.
#[seq(160)]
#[rules([
identity(self.quantity),
self.quantity != ""
])]
struct Abstracted {
    quantity: String;
    derived: Quantity;
    declared: Quantity;
    error: Quantity?;
    bound: Quantity;
    within: Bool;
}

// How much a system says, counted over the system and all of its parts, each
// system once: `params` are the numeric ones, `cited` those of them that name
// a source, and `citedShare` their share in percent.
#[seq(161)]
#[rules([
self.cited <= self.params
])]
struct Fidelity {
    systems: Natural;
    parts: Natural;
    params: Natural;
    cited: Natural;
    citedShare: Quantity;
    state: Natural;
    operations: Natural;
    flows: Natural;
    scenarios: Natural;
    detail: Natural;
}

// What a level adds to each count of Fidelity over the level it refines, with
// its sign: a level may hold less of one than the level above.
#[seq(162)]
struct Increase {
    systems: String;
    parts: String;
    params: String;
    cited: String;
    state: String;
    operations: String;
    flows: String;
    scenarios: String;
    detail: String;
}

// A system as a level of a chain of refinements, in the words the definition
// of the language has for its record: the number it gives itself, 0 where it
// gives none, the system it refines with the part of it, `refined`
// the system that it is held to, and `kept` the scenarios of that system,
// which run here too. A system that refines nothing is the top of a chain and
// has none of these. The definition's `problems` are left out, since a model
// that has one does not check and gets no page. `key` is the key of its
// system, since a repetition takes its key from the item itself.
#[seq(163)]
#[rules([
identity(self.key),
self.key == self.system.key,
spec01::present(self.refines) == spec01::present(self.refined),
spec01::present(self.refines) == spec01::present(self.increase),
spec01::present(self.refines) || spec01::absent(self.part) && self.rollUp == [] && self.abstracts == [] && self.kept == [],
self.chain != [],
spec01::unique(map(self.chain, |item| item.name)),
spec01::unique(map(self.rollUp, |item| item.quantity)),
spec01::unique(map(self.abstracts, |item| item.quantity)),
spec01::unique(self.kept)
])]
struct Level {
    key: String;
    system: System;
    level: Natural;
    refines: String?;
    part: String?;
    refined: String?;
    chain: List<LevelStep>;
    rollUp: List<RolledUp>;
    abstracts: List<Abstracted>;
    kept: List<String>;
    fidelity: Fidelity;
    increase: Increase?;
}
