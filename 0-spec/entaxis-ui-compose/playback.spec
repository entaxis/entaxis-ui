part entaxis-ui-compose;

/// A finite, public simulation. The adapter receives only selected display values and enabled
/// transitions. It never needs the model, field names, operation names or command arguments.
struct Move {
    id: String,
    value: String,
    to: Int,
}

/// The target retains the tree while advancing between snapshots.
struct Frame {
    values: Map<String, String>,
    moves: List<Move>,
}

/// Keep the source and derived frames together. Refusals have no source. A target that serializes
/// frames must select public values explicitly and keep the source private.
struct Playback {
    code: String,
    screen: Screen?,
    first: Int,
    frames: List<Frame>,
}

/// Unpack the dictionary-coded state fields from Core's graph.
struct ColumnValues {
    name: String,
    values: List<json>,
    of: List<Int>,
}

/// Check every index before indexing a column, state or action.
fn graph_index(value: json, upper: Int) -> Bool {
    type_of(value) == "number" && value >= 0 && value < upper && floor(value) == value
}

/// Every non-initial state needs an edge from the preceding depth. This gives a finite path back to
/// the unique initial state with no separate search or dependence on numbering.
fn reachable_graph(g: json) -> Bool {
    let count = g.states.count;
    let depths = g.states.depth;
    let edges = g.edges;
    let triples = range(idiv(len(edges), 3));
    len(depths) == count && all(depths, |d| graph_index(d, count))
        && depths[g.states.init[0]] == 0
        && len(edges) > 0
        && len(edges) <= 49152
        && len(edges) == 3 * len(triples)
        && all(
            triples,
            |i| graph_index(edges[3 * i], count) && graph_index(edges[3 * i + 1], count)
                && graph_index(edges[3 * i + 2], len(g.actions))
                && (g.actions[edges[3 * i + 2]].do != "(idle)" || edges[3 * i] == edges[3 * i + 1]),
        )
        && len(
            set(
                g.states.init + map(
                    filter(triples, |i| depths[edges[3 * i]] + 1 == depths[edges[3 * i + 1]]),
                    |i| edges[3 * i + 1],
                ),
            ),
        )
            == count
}

/// A closed graph must have a single initial state and explicit successful property checks. Only
/// public examples with small finite domains belong in this profile.
fn complete_graph(g: json) -> Bool {
    let count = g.states.count;
    let fields = g.fields;
    graph_index(count, 1025) && count > 0 && len(g.states.init) == 1
        && graph_index(g.states.init[0], count)
        && g.bounds.truncated == false
        && g.bounds.cut == 0
        && g.bounds.deadlocks == 0
        && g.symmetry == null
        && g.cut == []
        && g.dropped == []
        && len(g.verdicts) > 0
        && all(g.verdicts, |v| v.checked && v.ok && v.verdict == "holds")
        && len(fields) == len(set(pluck(fields, "name")))
        && all(
            fields,
            |f| type_problems(f, "entaxis-ui-compose/ColumnValues") == [] && len(f.of) == count
                && all(f.of, |i| graph_index(i, len(f.values))),
        )
        && reachable_graph(g)
}

/// Only the public path selected by the screen can appear in the simulation. A dialog receives an
/// open bit, never the identity of the selected record.
fn display_value(snapshot: Map<String, json>, site: Site) -> String? {
    let read = site.display;
    let value = jsx_field(snapshot, read.field);
    if type_of(value) != "string" {
        null
    } else if site.control == "Dialog" {
        if value == "" { "closed" } else { "open" }
    } else {
        surface_nonempty_text(
            if has(read, "captions") { default(read.captions[value], "") } else { value },
        )
    }
}

/// A control may claim only an exact action, including all input arguments.
fn match_move(site: Site, action: json, to: Int,
    nodes: Map<String, entaxis-ui::PageNode>) -> Move? {
    let intent = site.intent;
    let input = default(action.input, {});
    let args = default(intent.args, {});
    let id = last(site.path);
    let select = default(intent.selection, "");
    let value = default(input[select], "");
    if intent.does != action.do {
        null
    } else if select == "" && input == args {
        {id: id, value: "", to: to}
    } else if select != "" && contains(pluck(nodes[id].children, "id"), value)
        && put(args, select, value) == input {
        {id: id, value: value, to: to}
    } else {
        null
    }
}

/// An unrepresented operation is a gap. Do not silently drop it from the interactive profile.
fn screen_moves(g: json, nodes: Map<String, entaxis-ui::PageNode>,
    actions: List<Site>) -> List<json> {
    let edges = g.edges;
    let events = map(
        range(idiv(len(edges), 3)),
        |i| {
            let start = 3 * i;
            let action = g.actions[edges[start + 2]];
            let moves = map(actions, |s| match_move(s, action, edges[start + 1], nodes));
            {from: edges[start], idle: action.do == "(idle)", moves: filter(moves, |m| m != null)}
        },
    );
    filter(events, |e| !e.idle)
}

/// A snapshot must select a real option and every key must have a single destination.
fn screen_frame(index: Int, fields: List<ColumnValues>, reads: List<Site>, edges: List<json>,
    nodes: Map<String, entaxis-ui::PageNode>) -> Frame? {
    let snapshot = from_entries(map(fields, |f| [f.name, f.values[f.of[index]]]));
    let values = from_entries(map(reads, |s| [last(s.path), display_value(snapshot, s)]));
    let moves = flatten(pluck(filter(edges, |e| e.from == index), "moves"));
    let keys = map(moves, |m| [m.id, m.value]);
    if len(moves) == 0 || len(keys) != len(set(keys))
        || any(
            reads,
            |s| {
                let id = last(s.path);
                values[id] == null
                    || s.control == "Choice"
                        && !contains(pluck(nodes[id].children, "id"), values[id])
            },
        ) {
        null
    } else {
        {values: values, moves: moves}
    }
}

/// Exactly one active modal can receive gestures. A closed subtree cannot own enabled actions.
fn available_moves(frame: Frame, sites: List<Site>) -> Bool {
    let dialogs = filter(sites, |s| s.control == "Dialog");
    let active = filter(dialogs, |s| frame.values[s.key] == "open");
    let selection = if len(active) == 0 { "" } else { active[0].key };
    let allowed = filter(
        sites,
        |s| {
            let owner = find(dialogs, |d| contains(slice(s.path, 1, len(s.path)), d.key));
            default(owner.key, "") == selection
        },
    );
    len(active) <= 1 && all(frame.moves, |m| contains(pluck(allowed, "key"), m.id))
}

/// No event binding may be dead and no state may expose a partially evaluated value.
fn screen_frames(screen: Screen, g: json) -> Playback {
    let reads = filter(screen.sites, |s| has(s, "display"));
    let actions = filter(screen.sites, |s| has(s, "intent"));
    let nodes = from_entries(map(page_walk(screen.tree).nodes, |n| [n.id, n]));
    let edges = screen_moves(g, nodes, actions);
    let active = set(pluck(flatten(pluck(edges, "moves")), "id"));
    if any(edges, |e| len(e.moves) == 0) || len(active) != len(actions) {
        {code: "unbound-action", first: 0, frames: []}
    } else {
        let frames = map(
            range(g.states.count),
            |i| screen_frame(i, g.fields, reads, edges, nodes),
        );
        if contains(frames, null) || !all(frames, |frame| available_moves(frame, screen.sites)) {
            {code: "invalid-frame", first: 0, frames: []}
        } else {
            {code: "", screen: screen, first: g.states.init[0], frames: frames}
        }
    }
}

/// A modal must have a read and a dismissal. Every submit button needs a form and vice versa.
fn complete_controls(screen: Screen) -> Bool {
    let forms = filter(screen.sites, |s| s.control == "Form");
    let submit = filter(screen.sites, |s| s.control == "SubmitButton");
    all(
        screen.sites,
        |s| if contains(["Choice", "Dialog"], s.control) {
            has(s, "intent") && has(s, "display")
        } else if s.control == "Form" {
            has(s, "intent") && any(
                submit,
                |button| contains(slice(button.path, 1, len(button.path)), s.key),
            )
        } else if s.control == "SubmitButton" {
            any(forms, |f| contains(slice(s.path, 1, len(s.path)), f.key))
        } else {
            s.control != "ActionButton" || has(s, "intent")
        },
    )
}

/// This profile has no host calls, computed operands or nested action descriptors. The ordinary
/// surface entry point remains available to applications that need those capabilities.
fn finite_screen(view: BoundView, system: String) -> Screen {
    let controls = [
        "Column",
        "Row",
        "Grid",
        "Text",
        "Collection",
        "Dialog",
        "Form",
        "Choice",
        "Option",
        "ActionButton",
        "SubmitButton",
        "AccessNotice",
    ];
    let ops = default(decl("system:" + system).operations, []);
    let target = {profile: {controls: controls, bindings: {}}, operations: pluck(ops, "name")};
    let bindings = values(default(view.nodes, {}));
    if len(default(view.locals, [])) != 0 || any(
        bindings,
        |b| keys(b) != ["props"] || any(keys(b.props), |k| !contains(["intent", "display"], k)),
    ) {
        {code: "unsupported-binding", path: view.name, sites: []}
    } else {
        let screen = ui_screen(view, target);
        if screen.code != "" {
            screen
        } else if !complete_controls(screen) {
            {code: "incomplete-controls", path: view.name, sites: []}
        } else {
            put(screen, "system", system)
        }
    }
}

/// A successful verdict about some other property cannot stand in for the owner's checks.
fn screen_properties(system: String, verdicts: List<json>) -> Bool {
    let properties = default(decl("system:" + system).properties, []);
    len(properties) == len(verdicts) && all(
        properties,
        |p| count(verdicts, |v| v.property == p.name && v.formula == p.formula) == 1,
    )
}

/// The graph must come from the selected owner. Refuse truncation and reduced projections.
fn screen_playback(screen: Screen, file: json) -> Playback {
    if screen.code != "" || file.format != "entaxis:systems-mcgraph/1" || !file.ok
        || !has(screen, "system")
        || file.system != screen.system
        || len(file.graphs) != 1
        || !complete_graph(file.graphs[0])
        || !screen_properties(screen.system, file.graphs[0].verdicts) {
        {code: "invalid-graph", first: 0, frames: []}
    } else {
        screen_frames(screen, file.graphs[0])
    }
}
