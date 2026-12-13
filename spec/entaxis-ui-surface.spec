/// Ordered expressions and host capabilities of an interactive page or shell.
package entaxis-ui-surface;

/// A persistent panel and its transient presentation share the same content.
enum PanelMode { docked, closed, opened }

/// A target reports changes to available space separately from user actions.
enum PanelEvent { dock, compact, activate, escape, leave }

/// Logical focus destination after a presentation change.
enum PanelFocus { keep, trigger, panel }

/// Moving focus is a target effect. A dismissal after leaving never steals it back.
struct PanelChange {
    mode: PanelMode,
    focus: PanelFocus,
}

/// The target supplies a named set of controls and application bindings.
struct Profile {
    controls: List<String>,
    bindings: Map<String, List<Int>>,
}

/// A literal or a typed reference to earlier expressions in this component.
struct Term {
    op: String,
    symbol: String,
    args: List<Int>,
    keys: List<String>,
    value: Any,
}

/// A named result or tuple from the application's client.
struct Local {
    names: List<String>,
    source: Int,
}

/// Named component with an ordered graph, local bindings and one root.
struct Component {
    name: String,
    bindings: List<Local>,
    terms: List<Term>,
    root: Int,
}

/// A page and its scoped components share one namespace.
struct Surface {
    area: String,
    id: String,
    main: String,
    name: String,
    views: List<Component>,
}

/// An independent test oracle for an application-specific field component.
struct FieldExamples {
    initial: String,
    change: String,
    canonical: String,
    invalid: String?,
    conflict: String?,
}

/// A field component binds a display hint, a checked input language and optional normalization.
/// Each application owns the format and any cross-record uniqueness rule.
struct InputRule {
    component: String?,
    required: Bool?,
    max: Int,
    limit: Int?,
    mode: String?,
    pattern: String?,
    remove: String?,
    prefix: String?,
    example: String?,
    help: String?,
    message: String,
    duplicate: String?,
    samples: FieldExamples?,
}

/// Controls that share the same record-update contract.
struct InputPolicy {
    partial: Bool,
    fields: Map<String, InputRule>,
}

/// A reference to a control or component. The component namespace is local to the surface.
/// References include conditional branches, independent of the currently displayed record.
struct ComponentUse {
    scope: String,
    name: String,
    source: String,
    page: String,
    command: String,
    field: String,
}

/// A required command member may be an editable scalar, a binding, or an input the form cannot
/// infer. A binding is a declaration, not proof of a runtime value.
struct FormRequirements {
    known: Bool,
    controls: List<String>,
    bindings: List<String>,
    unresolved: List<String>,
}

/// Resizing inside one layout preserves the current choice.
fn panel_change(mode: PanelMode, event: PanelEvent) -> PanelChange {
    if event == "dock" {
        {mode: "docked", focus: "keep"}
    } else if mode == "docked" {
        {mode: if event == "compact" { "closed" } else { "docked" }, focus: "keep"}
    } else if event == "activate" && mode == "closed" {
        {mode: "opened", focus: "panel"}
    } else if mode == "opened" && event != "compact" {
        {mode: "closed", focus: if event == "leave" { "keep" } else { "trigger" }}
    } else {
        {mode: mode, focus: "keep"}
    }
}

examples panel_change {
    case("docked", "compact") => {mode: "closed", focus: "keep"};
    case("closed", "activate") => {mode: "opened", focus: "panel"};
    case("opened", "compact") => {mode: "opened", focus: "keep"};
    case("opened", "activate") => {mode: "closed", focus: "trigger"};
    case("opened", "escape") => {mode: "closed", focus: "trigger"};
    case("opened", "leave") => {mode: "closed", focus: "keep"};
    case("opened", "dock") => {mode: "docked", focus: "keep"};
    case("docked", "escape") => {mode: "docked", focus: "keep"};
    case("closed", "escape") => {mode: "closed", focus: "keep"};
}

/// Project the finite policy once for targets that operate without an interpreter.
fn panel_transitions() -> Map<String, Map<String, PanelChange>> {
    let modes: List<PanelMode> = decl("type:entaxis-ui-surface/PanelMode").enum;
    let events: List<PanelEvent> = decl("type:entaxis-ui-surface/PanelEvent").enum;
    from_entries(map(modes, |m| [m, from_entries(map(events, |e| [e, panel_change(m, e)]))]))
}

/// Restrict names that can be resolved by a target.
fn surface_symbol(name: String) -> Bool {
    matches_regex(name, "^[a-zA-Z_][a-zA-Z_0-9]*$")
        && !contains(["__proto__", "constructor", "prototype"], name)
}

/// Validate the operand count and named capabilities before evaluation.
fn surface_arity(term: Term, profile: Profile) -> Bool {
    let n = len(term.args);
    let op = term.op;
    if op == "control" {
        contains(profile.controls, term.symbol) && len(term.keys) <= n
            && len(set(term.keys)) == len(term.keys)
    } else if op == "binding" {
        contains(default(profile.bindings[term.symbol], []), n)
    } else if op == "record" {
        let fields = filter(term.keys, |k| k != "");
        len(term.keys) == n && len(set(fields)) == len(fields)
    } else if op == "list" {
        true
    } else if op == "field" {
        n == 1 && surface_symbol(term.symbol)
    } else if op == "slot" {
        n == 1 && (term.symbol == "" || surface_symbol(term.symbol))
    } else {
        default(
            {
                literal: 0,
                missing: 0,
                reference: 0,
                not: 1,
                if: 3,
                different: 2,
                or: 2,
                fallback: 2,
            }[op],
            -1,
        )
            == n
    }
}

/// Each visible root belongs to exactly one scope.
fn surface_view(view: Component, profile: Profile) -> Bool {
    let size = len(view.terms);
    let names = flatten(map(view.bindings, |b| b.names));
    let slots = pluck(filter(view.terms, |t| t.op == "slot" && t.symbol != ""), "symbol");
    surface_symbol(view.name) && size > 0 && size <= 4096 && view.root == size - 1
        && view.terms[view.root].op == "control"
        && len(set(names)) == len(names)
        && all(names, |k| surface_symbol(k))
        && all(
            range(len(view.bindings)),
            |i| {
                let source = view.bindings[i].source;
                source >= 0 && source < view.root
                    && (i == 0 || view.bindings[i - 1].source < source)
            },
        )
        && all(
            range(size),
            |i| {
                let term = view.terms[i];
                if term.op == "literal" && term.keys == [] {
                    term.args == []
                } else {
                    surface_term(term, i, profile, view.bindings, slots)
                }
            },
        )
        && all(set(slots), |s| !contains(names, s) && surface_captured(view, s))
}

/// A row parameter may only escape through the function that binds it.
fn surface_captured(view: Component, name: String) -> Bool {
    let free = fold(
        view.terms,
        [],
        |seen, term| {
            let bound = term.op == "slot" && term.symbol == name;
            let used = term.op == "reference" && term.symbol == name;
            append(seen, used || !bound && any(term.args, |i| seen[i]))
        },
    );
    !free[view.root] && !any(view.bindings, |b| free[b.source])
}

/// Expressions can only depend on earlier entries in their scope.
fn surface_term(term: Term, i: Int, profile: Profile, locals: List<Local>,
    slots: List<String>) -> Bool {
    surface_arity(term, profile) && all(term.args, |x| x >= 0 && x < i)
        && (term.op != "reference" || contains(slots, term.symbol)
            || any(locals, |b| b.source < i && contains(b.names, term.symbol)))
        && !any(term.keys, |k| contains(["__proto__", "constructor", "prototype"], k))
}

/// Local component edges must form a directed acyclic graph.
fn surface_closed(views: List<Component>, controls: List<String>) -> Bool {
    let graph = map(
        views,
        |v| {name: v.name, needs: set(pluck(filter(v.terms, |t| t.op == "control"), "symbol"))},
    );
    let reached = fold(
        range(len(views)),
        controls,
        |seen, i| seen + pluck(
            filter(graph, |v| !contains(seen, v.name) && all(v.needs, |k| contains(seen, k))),
            "name",
        ),
    );
    all(views, |v| contains(reached, v.name))
}

/// Check every component of a page against the target.
fn surface_valid(surface: Surface, profile: Profile) -> Bool {
    let names = pluck(surface.views, "name");
    let controls = profile.controls + names;
    let known = {controls: controls, bindings: profile.bindings};
    surface_symbol(surface.area) && surface_symbol(surface.name)
        && matches_regex(surface.id, "^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$")
        && contains(names, surface.main)
        && len(names) <= 128
        && len(set(controls)) == len(controls)
        && all(surface.views, |v| surface_view(v, known))
        && surface_closed(surface.views, profile.controls)
}

/// Work only with statically named fields. Lists, toggles, and custom editors need their own rules.
/// A required boolean can be false and a list may be empty.
fn requirement_control(f: Any) -> Bool {
    let choice = default(f.choice, {});
    !contains([false, "false"], default(f.visible, true)) && default(f.binds, "") == ""
        && contains(
            ["text", "number", "duration", "date", "secret", "search", "choice"],
            default(f.as, "text"),
        )
        && default(choice.multiple, false) == false
}

/// Plain fields, groups, tabs and tab groups share their enclosing command unless a section
/// declares its own. Nested forms are projected separately by the importer.
fn input_sections(form: Any) -> List<Any> {
    let command = default(form.does, "");
    let sections = [form] + default(form.tabs, []);
    flatten(
        map(
            sections,
            |s| {
                let own = default(s.does, command);
                let children = [s] + default(s.groups, []);
                filter(children, |g| default(g.does, own) == command)
            },
        ),
    )
}

/// Classify each mandatory input once. Missing metadata stays distinct from a command known to have
/// no mandatory inputs.
fn form_requirements(form: Any, inputs: Map<String, List<String>>) -> FormRequirements {
    let command = default(form.does, "");
    let known = command != "" && has(inputs, command);
    let mandatory = if known { inputs[command] } else { [] };
    let fields = flatten(
        map(
            input_sections(form),
            |s| if type_of(default(s.fields, null)) == "list" {
                map(s.fields, |f| if type_of(f) == "string" { {field: f} } else { f })
            } else {
                []
            },
        ),
    );
    let controls = filter(
        mandatory,
        |k| any(fields, |f| default(f.field, "") == k && requirement_control(f)),
    );
    let bindings = filter(
        mandatory,
        |k| !contains(controls, k) && any(
            fields,
            |f| default(f.field, "") == k && default(f.binds, "") != "",
        ),
    );
    {
        known: known,
        controls: controls,
        bindings: bindings,
        unresolved: filter(mandatory, |k| !contains(controls, k) && !contains(bindings, k)),
    }
}

examples form_requirements {
    case(
        {
            does: "save",
            fields: [{field: "id", binds: "params.id"}, {field: "on", as: "toggle"}],
            tabs: [{fields: [{field: "count", as: "number"}]}],
        },
        {save: ["id", "count", "on", "parts"]},
    ) => {known: true, controls: ["count"], bindings: ["id"], unresolved: ["on", "parts"]};
    case({does: "missing"}, {}) => {known: false, controls: [], bindings: [], unresolved: []};
    case({does: "edit"}, {edit: []}) => {known: true, controls: [], bindings: [], unresolved: []};
}

/// Preserve authored constraints and every non-field attribute. Do not copy service declarations or
/// example data to the target.
fn require_section(section: Any, command: String, inputs: Map<String, List<String>>) -> Any {
    let own = default(section.does, command);
    if own == "" || !has(inputs, own) || type_of(default(section.fields, null)) != "list" {
        section
    } else {
        put(
            section,
            "fields",
            map(
                section.fields,
                |f| {
                    let item = if type_of(f) == "string" { {field: f} } else { f };
                    if contains(inputs[own], default(item.field, "")) && requirement_control(item) {
                        put(item, "required", true)
                    } else {
                        f
                    }
                },
            ),
        )
    }
}

/// Apply a section's input contract to its own controls and groups.
fn require_groups(section: Any, command: String, inputs: Map<String, List<String>>) -> Any {
    let own = default(section.does, command);
    let result = require_section(section, own, inputs);
    if type_of(default(section.groups, null)) == "list" {
        put(result, "groups", map(section.groups, |g| require_section(g, own, inputs)))
    } else {
        result
    }
}

/// Project the owner's mandatory command inputs before compiling a form.
fn form_with_requirements(form: Any, inputs: Map<String, List<String>>) -> Any {
    let command = default(form.does, "");
    let result = require_groups(form, command, inputs);
    if type_of(default(form.tabs, null)) == "list" {
        put(result, "tabs", map(form.tabs, |t| require_groups(t, command, inputs)))
    } else {
        result
    }
}

examples form_with_requirements {
    case(
        {
            does: "new",
            fields: [
                "label",
                {field: "title", required: false},
                {field: "stamp", binds: "params.id"},
            ],
        },
        {new: ["title", "stamp"]},
    ) => {
             does: "new",
             fields: [
                 "label",
                 {field: "title", required: true},
                 {field: "stamp", binds: "params.id"},
             ],
         };
    case(
        {does: "edit", fields: [{field: "label", required: true}, "title"]},
        {new: ["title"], edit: []},
    ) => {does: "edit", fields: [{field: "label", required: true}, "title"]};
    case(
        {
            does: "new",
            groups: [{fields: ["title"]}],
            tabs: [{does: "edit", groups: [{fields: ["title", "count"]}]}],
        },
        {new: ["title"], edit: ["count"]},
    ) => {
             does: "new",
             groups: [{fields: [{field: "title", required: true}]}],
             tabs: [
                 {does: "edit", groups: [{fields: ["title", {field: "count", required: true}]}]},
             ],
         };
    case(
        {
            does: "a",
            fields: [
                {field: "x", as: "toggle"},
                {field: "y", visible: false},
                {field: "z", choice: {multiple: true}},
            ],
        },
        {a: ["x", "y", "z"]},
    ) => {
             does: "a",
             fields: [
                 {field: "x", as: "toggle"},
                 {field: "y", visible: false},
                 {field: "z", choice: {multiple: true}},
             ],
         };
}

/// The web projection never needs the test oracle.
fn public_inputs(policies: Map<String, InputPolicy>) -> Any {
    from_entries(
        map(
            entries(policies),
            |p| [
                p.key,
                {
                    partial: p.value.partial,
                    fields: from_entries(
                        map(
                            entries(p.value.fields),
                            |f| [
                                f.key,
                                from_entries(filter(entries(f.value), |e| e.key != "samples")),
                            ],
                        ),
                    ),
                },
            ],
        ),
    )
}

/// Canonical input for single-line fields. Null refuses the draft. Empty means clear.
fn normalized_input(rule: InputRule, raw: String) -> String? {
    let value = trim(raw);
    let pattern = default(rule.pattern, "");
    let remove = default(rule.remove, "");
    if value == "" {
        if default(rule.required, false) { null } else { "" }
    } else if len(value) > rule.max || pattern != "" && !matches_regex(value, pattern) {
        null
    } else {
        default(rule.prefix, "")
            + (if remove != "" { regex_replace(value, remove, "") } else { value })
    }
}

examples normalized_input {
    case({max: 4, message: "Too long"}, "  A  ") => "A";
    case({max: 4, message: "Too long"}, "12345") => null;
    case({max: 4, message: "Required", required: true}, "  ") => null;
    case({max: 4, message: "Optional"}, "  ") => "";
    case(
        {max: 5, message: "Digits", pattern: "^[0-9 -]+$", remove: "[ -]", prefix: "REF-"},
        "1 2-3",
    ) => "REF-123";
}

/// Locate statically bound commands on a control. Computed expressions are never executed here.
fn surface_command(view: Component, term: Term) -> String {
    let i = index_of(term.keys, "does");
    if i < 0 {
        ""
    } else {
        let binding = view.terms[term.args[i]];
        if binding.op == "literal" && type_of(binding.value) == "string" {
            binding.value
        } else {
            ""
        }
    }
}

/// Keep unused declarations alongside references so the inspector can show both.
fn surface_library(units: List<Surface>, profile: Profile,
    policies: Map<String, InputPolicy>) -> Any {
    let pages = map(
        units,
        |unit| {
            let scope = unit.area + "/" + unit.id;
            let names = pluck(unit.views, "name");
            let root = {
                scope: scope,
                name: unit.main,
                source: "Entry",
                page: scope,
                command: "",
                field: "",
            };
            let refs = flatten(
                map(
                    unit.views,
                    |v| flatten(
                        map(
                            filter(v.terms, |t| t.op == "control"),
                            |t| {
                                let command = surface_command(v, t);
                                let bindings = if has(policies, command) {
                                    entries(policies[command].fields)
                                } else {
                                    []
                                };
                                let ref = {
                                    scope: if contains(names, t.symbol) {
                                        scope
                                    } else {
                                        "controls"
                                    },
                                    name: t.symbol,
                                    source: v.name,
                                    page: scope,
                                    command: command,
                                    field: "",
                                };
                                [ref] + map(
                                    filter(bindings, |f| default(f.value.component, "") != ""),
                                    |f| merge(
                                        ref,
                                        {scope: "fields", name: f.value.component, field: f.key},
                                    ),
                                )
                            },
                        ),
                    ),
                ),
            );
            {scope: scope, names: names, refs: [root] + refs}
        },
    );
    {controls: profile.controls, pages: pages, inputs: public_inputs(policies)}
}
