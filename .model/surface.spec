spec 0.1

# The ordered expressions and host capabilities of an interactive page or
# shell (0.6.x entaxis-ui-surface): a page and its scoped components share
# one namespace; a component is an ordered graph of terms with one root.

package ui

# The controls a target supplies and the application bindings it accepts,
# each with the numbers of operands it takes.
type SurfaceProfile {
    controls : List<Text>
    bindings : Map<Text, List<Natural>>

    check unique(controls)
}

# What a term computes (0.6.x surface_arity).
type TermOp = Control | Binding | Record | List | NonemptyText | Field | Slot | Literal | Missing | Reference | Not | If | Different | Or | Fallback

# A literal or a typed reference to earlier terms of the component: `args`
# are indices of earlier terms, `keys` name the operands of a control or a
# record, and `value` is the literal of a Literal term, a value of any kind
# (0.6.x `Any`; the built-in type Value, spec batch 2b).
type Term {
    op : TermOp
    symbol : Text = ""
    args : List<Natural> = []
    keys : List<Text> = []
    value : Option<Value>

    check op == Not or op == NonemptyText or op == Field or op == Slot implies count(args) == 1
    check op == Literal or op == Missing or op == Reference implies empty(args)
    check op == If implies count(args) == 3
    check op == Different or op == Or or op == Fallback implies count(args) == 2
    check op == Record implies count(keys) == count(args)
    check op == Control implies count(keys) <= count(args) and unique(keys)
    check op == NonemptyText implies symbol == "" and empty(keys)
    check op == Field implies symbol != ""
    # No key names an inherited object property (surface_term).
    check not contains(keys, "__proto__") and not contains(keys, "constructor") and not contains(keys, "prototype")
    # Open: operands refer to earlier terms only, a control and a binding
    # are named by the profile with a matching arity, and a reference
    # resolves to a slot or an earlier local (surface_term, surface_arity).
    # Needs the term's index in its view and a field that links a term to
    # its profile.
    check earlierOperands(args)
    check knownToProfile(op, symbol, args)
}

# A named result or tuple from the application's client, bound to an
# earlier term.
type Local {
    names : List<Text>
    source : Natural

    check nonempty(names)
    check unique(names)
}

# A named component with an ordered graph, local bindings and one root, the
# last term (0.6.x surface Component).
type SurfaceView {
    name : Text
    bindings : List<Local> = []
    terms : List<Term>
    root : Natural

    check nonempty(terms)
    check count(terms) <= 4096
    check root + 1 == count(terms)
    # Open: the root is a control, local names are distinct symbols bound in
    # increasing order before the root, and a slot parameter escapes only
    # through the term that binds it (surface_view, surface_captured). Needs
    # indexed access to list items (the root term, the order of bindings)
    # and a rule over the graph of slot parameters.
    check validView(terms, bindings, root)
}

# A page and its scoped components (0.6.x Surface): `area` and `id` locate
# it, `main` is the entry component, `views` the components.
type Surface {
    area : Text
    id : Text
    main : Text
    name : Text
    views : List<SurfaceView>

    check nonempty(views)
    check count(views) <= 128
    check unique(views)
    # Names are symbols (surface_valid, surface_symbol): the area, the name
    # and each view's name; `main` names one of the views.
    check matches(area, "[a-zA-Z_][a-zA-Z_0-9]*") and area != "__proto__" and area != "constructor" and area != "prototype"
    check matches(name, "[a-zA-Z_][a-zA-Z_0-9]*") and name != "__proto__" and name != "constructor" and name != "prototype"
    check all v in views : matches(v.name, "[a-zA-Z_][a-zA-Z_0-9]*") and v.name != "__proto__" and v.name != "constructor" and v.name != "prototype"
    check contains(views.name, main)
    # Open: the views and the profile's controls have distinct names, and
    # local component edges form a directed acyclic graph (surface_valid,
    # surface_closed). Needs the profile of the surface, which no field
    # names, and recursion.
    check validSurface(views)
}
