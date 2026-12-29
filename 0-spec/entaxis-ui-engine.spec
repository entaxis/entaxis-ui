systems 2

/// Portable feature checking, composition and bounded projection. No target dependencies.
package entaxis-ui-engine;
use entaxis-ui;

/// A source location is kept outside the value hashed for a definition.
struct UiSpan {
    line: Int,
    column: Int,
    start: Int,
    end: Int,
}

/// Diagnostic observations are structural. No bound text or credentials belong here.
struct UiFinding {
    code: String,
    severity: String,
    phase: String,
    component: String,
    path: String,
    target: String,
    observed: String,
    correction: String,
    span: UiSpan?,
}

/// Capabilities are versioned separately from the language schema.
struct UiProfile {
    target: String,
    kinds: List<String>,
    actions: List<String>,
    observations: List<String>,
}

/// The program retains expressions and all reachable arms, even after projection.
struct UiProgram {
    definition: entaxis-ui::UiDefinition,
    profile: UiProfile,
    digest: String,
    findings: List<UiFinding>,
}

/// Each target advertises only the features it can realize and observe.
fn eui_profile(target: String) -> UiProfile {
    let base = ["Column", "Link", "Text"];
    let visual = ["name", "content", "route", "geometry", "accessibility"];
    let live = ["web-interactive/1", "swiftui/1"];
    if target == "headless/1" {
        {
            target: target,
            kinds: base + [
                "Row",
                "Stack",
                "Slot",
                "Choose",
                "Repeat",
                "Button",
                "Image",
                "Scroll",
                "Heading",
                "Group",
                "Run",
            ],
            actions: ["borrow", "refresh"],
            observations: ["name", "content", "route", "action", "layout-request"],
        }
    } else if target == "web-static/1" {
        {target: target, kinds: base, actions: [], observations: visual}
    } else if contains(live, target) {
        {
            target: target,
            kinds: base + ["Button"],
            actions: ["borrow", "refresh"],
            observations: visual + ["action"],
        }
    } else {
        {target: target, kinds: [], actions: [], observations: []}
    }
}

/// Corrections are stable by code and are safe to show in a build log.
fn eui_correction(code: String) -> String {
    default(
        {
            UI001: "Check the child kind, required slot and cardinality. Wrap layout text in \
                Text.",
            UI002: "Supply one distinct local ID and reference each child once.",
            UI003: "Use a bounded, acyclic definition with a reachable root.",
            UI004: "Use a declared field of the permitted snapshot.",
            UI005: "Reduce depth, collection size or text size.",
            UI012: "Choose a unique, stable string or integer key.",
            UI201: "Supply a localized accessible name.",
            UI202: "Register the destination in the application.",
            UI203: "Use a registered mode and reference a token of the same kind.",
            UI204: "Break the reference cycle by declaring a concrete token.",
            UI205: "Supply rendered contrast evidence for the actual backdrop.",
            UI206: "Increase the foreground and background contrast.",
            UI301: "Bind a declared operation with its typed argument.",
            UI401: "Select a profile that provides this capability.",
            UI501: "Reload the source, locate one binding and reapply the edit.",
        }[code],
        "Check the definition.",
    )
}

/// A diagnostic without a source map can be enriched later by the editor.
fn eui_issue(d: entaxis-ui::UiDefinition, path: String, target: String, phase: String, code: String,
    observed: String) -> UiFinding {
    {
        code: code,
        severity: "error",
        phase: phase,
        component: d.symbol,
        path: path,
        target: target,
        observed: observed,
        correction: eui_correction(code),
    }
}

/// A field path in the host expression language. This portable subset admits no calls.
fn eui_field(path: String) -> Bool {
    len(path) <= 128 && matches_regex(
        path,
        "^[a-zA-Z_][a-zA-Z0-9_]*([.][a-zA-Z_][a-zA-Z0-9_]*)*$",
    )
}

/// The binding fields present on one node are the snapshot dependencies of that node.
fn eui_dependencies(n: entaxis-ui::UiNode) -> List<String> {
    filter(
        [
            n.label,
            n.text,
            n.argument,
            n.enabled,
            n.test,
            if n.kind == "Repeat" { n.source } else { null },
            n.key,
        ],
        |x| x != null,
    )
}

/// Descendants in document order, bounded even when given a cycle.
fn eui_below(d: entaxis-ui::UiDefinition, root: String) -> List<String> {
    fold(
        range(min(32, len(d.nodes))),
        [root],
        |ids, i| set(
            ids + flatten(
                map(filter(d.nodes, |n| contains(ids, n.id)), |n| default(n.children, [])),
            ),
        ),
    )
}

/// A definition is a rooted tree. Component calls are expanded with qualified IDs first.
fn eui_topology(d: entaxis-ui::UiDefinition) -> String {
    let ids = pluck(d.nodes, "id");
    let refs = [d.root] + flatten(map(d.nodes, |n| default(n.children, [])));
    if len(ids) == 0 || len(ids) > 256 {
        "UI005"
    } else if len(ids) != len(set(ids)) || any(ids, |id| !eui_field(id))
        || sorted(ids) != sorted(refs) {
        "UI002"
    } else if len(eui_below(d, d.root)) != len(ids) {
        "UI003"
    } else {
        ""
    }
}

/// Reject properties with no meaning at their declared site.
fn eui_props(d: entaxis-ui::UiDefinition, n: entaxis-ui::UiNode) -> Bool {
    let k = n.kind;
    (n.source == null || contains(["Run", "Repeat"], k)) && (n.key == null || k == "Repeat")
        && (n.route == null || k == "Link")
        && (n.argument == null || contains(["Link", "Button", "Image"], k))
        && (n.test == null || k == "Choose")
        && (n.slot == null || k == "Slot")
        && (k != "Slot" || any(
            d.nodes,
            |parent| parent.kind == "Group" && contains(default(parent.children, []), n.id),
        ))
        && (n.role == null || n.role == lower(k)
            || k == "Text" && contains(["title", "label", "secondary", "body", "status"], n.role))
        && (!contains(["Repeat", "Choose", "Slot"], k)
            || n.layout == null && n.label == null && n.role == null)
}

/// A slot has one name at its parent. A sequence of actions stays ordered.
fn eui_shape(d: entaxis-ui::UiDefinition, n: entaxis-ui::UiNode) -> String {
    let kids = map(default(n.children, []), |id| eui_node(d, id));
    let slots = filter(kids, |c| c.kind == "Slot");
    let k = n.kind;
    if !eui_props(d, n) {
        "property or slot owner"
    } else if len(set(pluck(slots, "slot"))) != len(slots) {
        "duplicate slot"
    } else if k == "Slot"
        && (!contains(["header", "body", "actions"], n.slot) || len(kids) == 0
            || n.slot != "actions" && len(kids) != 1) {
        "slot"
    } else if k == "Group" && (len(slots) != len(kids) || !contains(pluck(slots, "slot"), "body")) {
        "missing body"
    } else if k == "Choose" && (n.test == null || len(kids) < 1 || len(kids) > 2) {
        "branches"
    } else if k == "Repeat" && (n.key == null || n.source == null || len(kids) != 1) {
        "collection"
    } else {
        eui_text_shape(n, kids)
    }
}

/// Runs, unlike layout children, may contain inline literal text.
fn eui_text_shape(n: entaxis-ui::UiNode, kids: List<entaxis-ui::UiNode>) -> String {
    let k = n.kind;
    if contains(["Image", "Run"], k) && len(kids) > 0 {
        "leaf"
    } else if contains(["Text", "Heading"], k)
        && (any(kids, |c| c.kind != "Run") || (n.text == null) == (len(kids) == 0)) {
        "text runs"
    } else if !contains(["Text", "Heading"], k) && any(kids, |c| c.kind == "Run") {
        "bare run"
    } else if k == "Run" && (n.text == null) == (n.source == null) {
        "literal or binding"
    } else if n.text != null && !contains(["Text", "Heading", "Run"], k) {
        "bare text"
    } else {
        ""
    }
}

/// Emitting profiles support the chapter and offer styles. Other combinations need a measured
/// placement.
fn eui_target_layout(n: entaxis-ui::UiNode, target: String) -> Bool {
    let style = default(n.layout, {});
    target == "headless/1" || len(keys(style)) == 0
        || n.kind == "Column" && all(
            entries(style),
            |e| e.key == "width" && e.value == "fill" || e.key == "gap" && e.value == "space.sm"
                || e.key == "padding" && e.value == "space.lg",
        )
}

/// Reject unsupported features before any branch is chosen.
fn eui_contract(d: entaxis-ui::UiDefinition, n: entaxis-ui::UiNode, p: UiProfile) -> String {
    let control = contains(["Link", "Button"], n.kind);
    if !contains(p.kinds, n.kind) || !eui_target_layout(n, p.target) {
        "UI401"
    } else if default(n.decorative, false) && n.kind != "Image" {
        "UI201"
    } else if n.kind == "Image" && n.argument == null {
        "UI202"
    } else if n.kind != "Button" && n.enabled != null {
        "UI301"
    } else if n.kind == "Repeat" && n.key == null {
        "UI012"
    } else if eui_shape(d, n) != "" {
        "UI001"
    } else if control && any(
        d.nodes,
        |x| x.id != n.id && contains(["Link", "Button"], x.kind)
            && contains(eui_below(d, n.id), x.id),
    ) {
        "UI001"
    } else if (control || n.kind == "Image" && !default(n.decorative, false))
        && trim(default(n.label, "")) == "" {
        "UI201"
    } else if n.kind == "Link" && (n.route != "chapter" || n.argument == null) {
        "UI202"
    } else if n.kind == "Button"
        && (!contains(p.actions, n.action) || n.argument == null || n.enabled == null) {
        "UI301"
    } else if n.kind != "Button" && n.action != null {
        "UI301"
    } else if any(eui_dependencies(n), |b| !eui_field(b)) {
        "UI004"
    } else {
        ""
    }
}

/// Validate structure before dereferencing children. Include every branch in the profile check.
fn eui_check(d: entaxis-ui::UiDefinition, p: UiProfile) -> List<UiFinding> {
    let error = if d.schema != "entaxis:ui/1" || !eui_field(d.symbol) || len(p.kinds) == 0 {
        "UI401"
    } else {
        eui_topology(d)
    };
    if error != "" {
        [eui_issue(d, d.root, p.target, "check", error, "schema or node table")]
    } else {
        map(
            filter(map(d.nodes, |n| {node: n, code: eui_contract(d, n, p)}), |r| r.code != ""),
            |r| eui_issue(
                d,
                r.node.id,
                p.target,
                "check",
                r.code,
                if r.code == "UI001" { eui_shape(d, r.node) } else { r.node.kind },
            ),
        )
    }
}

/// Canonical node table order is by symbol. Child and inline order remain significant.
fn eui_digest(d: entaxis-ui::UiDefinition) -> String {
    sha256(
        to_json(
            merge(
                d,
                {
                    nodes: sort_by(
                        map(
                            d.nodes,
                            |n| merge(
                                n,
                                {
                                    children: default(n.children, []),
                                    layout: default(n.layout, {}),
                                    role: default(n.role, lower(n.kind)),
                                    decorative: default(n.decorative, false),
                                },
                            ),
                        ),
                        |n| n.id,
                    ),
                },
            ),
        ),
    )
}

/// A build must refuse a program with findings.
fn eui_compile(d: entaxis-ui::UiDefinition, target: String) -> UiProgram {
    let profile = eui_profile(target);
    if len(type_problems(d, entaxis-ui::UiDefinition)) > 0 {
        let safe = {symbol: "invalid", schema: "", root: "", nodes: []};
        {
            definition: safe,
            profile: profile,
            digest: "",
            findings: [eui_issue(safe, "", target, "check", "UI004", "definition type")],
        }
    } else {
        {definition: d, profile: profile, digest: eui_digest(d), findings: eui_check(d, profile)}
    }
}
