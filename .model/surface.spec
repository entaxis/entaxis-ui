spec 0.3

// The ordered expressions and host capabilities of an interactive page or
// shell (0.6.x entaxis-ui-surface): a page and its scoped components share
// one namespace; a component is an ordered graph of terms with one root.
package ui;

// The controls a target supplies and the application bindings it accepts,
// each with the numbers of operands it takes.
#[seq(127)]
#[rules([
spec01::unique(self.controls)
])]
struct SurfaceProfile {
    controls: List<String>;
    bindings: Map<String, List<Natural>>;
}

// What a term computes (0.6.x surface_arity).
#[seq(128)]
enum TermOp { Control, Binding, Record, List, NonemptyText, Field, Slot, Literal, Missing, Reference, Not, If, Different, Or, Fallback }

// A literal or a typed reference to earlier terms of the component: `args`
// are indices of earlier terms, `keys` name the operands of a control or a
// record, and `value` is the literal of a Literal term, a value of any kind
// (0.6.x `Any`; the built-in type Value, spec batch 2b).
// No key names an inherited object property (surface_term).
// Open: operands refer to earlier terms only, a control and a binding
// are named by the profile with a matching arity, and a reference
// resolves to a slot or an earlier local (surface_term, surface_arity).
// Needs the term's index in its view and a field that links a term to
// its profile.
#[undeclared]
fn earlierOperands(args: List<Natural>) -> Bool;

#[undeclared]
fn knownToProfile(op: TermOp, symbol: String, args: List<Natural>) -> Bool;

#[seq(129)]
#[rules([
!(self.op == TermOp.Not || self.op == TermOp.NonemptyText || self.op == TermOp.Field || self.op == TermOp.Slot) || spec01::count(self.args) == spec01::natural(1),
!(self.op == TermOp.Literal || self.op == TermOp.Missing || self.op == TermOp.Reference) || spec01::empty(self.args),
!(self.op == TermOp.If) || spec01::count(self.args) == spec01::natural(3),
!(self.op == TermOp.Different || self.op == TermOp.Or || self.op == TermOp.Fallback) || spec01::count(self.args) == spec01::natural(2),
!(self.op == TermOp.Record) || spec01::count(self.keys) == spec01::count(self.args),
!(self.op == TermOp.Control) || spec01::count(self.keys) <= spec01::count(self.args) && spec01::unique(self.keys),
!(self.op == TermOp.NonemptyText) || self.symbol == "" && spec01::empty(self.keys),
!(self.op == TermOp.Field) || self.symbol != "",
!spec01::contains(self.keys, "__proto__") && !spec01::contains(self.keys, "constructor") && !spec01::contains(self.keys, "prototype"),
earlierOperands(self.args),
knownToProfile(self.op, self.symbol, self.args)
])]
struct Term {
    op: TermOp;
    #[default("")]
    symbol: String;
    #[default([])]
    args: List<Natural>;
    #[default([])]
    keys: List<String>;
    value: Any?;
}

// A named result or tuple from the application's client, bound to an
// earlier term.
#[seq(130)]
#[rules([
spec01::nonempty(self.names),
spec01::unique(self.names)
])]
struct Local {
    names: List<String>;
    source: Natural;
}

// A named component with an ordered graph, local bindings and one root, the
// last term (0.6.x surface Component).
// Open: the root is a control, local names are distinct symbols bound in
// increasing order before the root, and a slot parameter escapes only
// through the term that binds it (surface_view, surface_captured). Needs
// indexed access to list items (the root term, the order of bindings)
// and a rule over the graph of slot parameters.
#[undeclared]
fn validView(terms: List<Term>, bindings: List<Local>, root: Natural) -> Bool;

#[seq(131)]
#[rules([
spec01::nonempty(self.terms),
spec01::count(self.terms) <= spec01::natural(4096),
self.root + spec01::natural(1) == spec01::count(self.terms),
validView(self.terms, self.bindings, self.root)
])]
struct SurfaceView {
    name: String;
    #[default([])]
    bindings: List<Local>;
    terms: List<Term>;
    root: Natural;
}

// A page and its scoped components (0.6.x Surface): `area` and `id` locate
// it, `main` is the entry component, `views` the components.
// Names are symbols (surface_valid, surface_symbol): the area, the name
// and each view's name; `main` names one of the views.
// Open: the views and the profile's controls have distinct names, and
// local component edges form a directed acyclic graph (surface_valid,
// surface_closed). Needs the profile of the surface, which no field
// names, and recursion.
#[undeclared]
fn validSurface(views: List<SurfaceView>) -> Bool;

#[seq(132)]
#[rules([
spec01::nonempty(self.views),
spec01::count(self.views) <= spec01::natural(128),
spec01::unique(self.views),
spec01::matches(self.area, "[a-zA-Z_][a-zA-Z_0-9]*") && self.area != "__proto__" && self.area != "constructor" && self.area != "prototype",
spec01::matches(self.name, "[a-zA-Z_][a-zA-Z_0-9]*") && self.name != "__proto__" && self.name != "constructor" && self.name != "prototype",
all(self.views, |v| spec01::matches(v.name, "[a-zA-Z_][a-zA-Z_0-9]*") && v.name != "__proto__" && v.name != "constructor" && v.name != "prototype"),
spec01::contains(map(self.views, |item| item.name), self.main),
validSurface(self.views)
])]
struct Surface {
    area: String;
    id: String;
    main: String;
    name: String;
    views: List<SurfaceView>;
}
