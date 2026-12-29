systems 2

/// Resolve a projected sibling group against token values, ancestor offers and target measurements.
package entaxis-ui-placement;
use entaxis-ui-layout, entaxis-ui-engine;

/// A responsive change affects only layout properties. The projected instances survive.
struct Responsive {
    when: entaxis-ui-layout::Variant,
    layout: Map<String, String>,
}

/// Intrinsic measurements of one projected child, keyed by its complete instance path.
struct Preferred {
    width: Number?,
    height: Number?,
    measurements: List<entaxis-ui-layout::Measurement>?,
}

/// Width and height are the allocations given to the group by its parent. Named offers are ancestor
/// inline extents, evaluated before the group's responsive branch.
struct Placement {
    width: Number?,
    height: Number?,
    tokens: Map<String, Number>?,
    offers: Map<String, Number>?,
    variants: List<Responsive>?,
    preferred: Map<String, Preferred>?,
}

/// Source paths identify the parent, children and findings, even when keys repeat a definition.
struct Placed {
    variant: String,
    result: entaxis-ui-layout::Result,
}

/// Only previously resolved, nonnegative token values and numeric literals are lengths. The
/// negative sentinel ensures an unknown token fails size validation.
fn eui_units(text: String?, tokens: Map<String, Number>) -> Number? {
    if text == null { null } else { default(tokens[text], default(parse_number(text), -1)) }
}

/// A numeric literal or length token requests a fixed dimension. Fill and Fraction take an optional
/// weight and a required fraction respectively, from the axis value.
fn eui_axis_request(style: Map<String, String>, axis: String,
    tokens: Map<String, Number>) -> entaxis-ui-layout::Size {
    let v = default(style[axis], "hug");
    let explicit = contains(["hug", "fill", "fraction", "fixed"], v);
    {
        kind: if explicit { v } else { "fixed" },
        value: eui_units(if explicit { style[axis + "_value"] } else { v }, tokens),
        min: eui_units(style[axis + "_min"], tokens),
        max: eui_units(style[axis + "_max"], tokens),
    }
}

/// Reject unsupported layout keys instead of letting an unrecognized constraint disappear.
fn eui_known_style(style: Map<String, String>) -> Bool {
    let axes = [
        "width",
        "height",
        "width_value",
        "height_value",
        "width_min",
        "height_min",
        "width_max",
        "height_max",
    ];
    let group = [
        "kind",
        "gap",
        "padding",
        "border",
        "align",
        "distribution",
        "overflow",
        "scroll_axis",
        "direction",
        "writing",
    ];
    all(keys(style), |k| contains(axes, k) || contains(group, k))
        && all(
            ["width", "height"],
            |k| !has(style, k + "_value") || contains(["fixed", "fill", "fraction"], style[k]),
        )
}

/// Preserve the child's full path as the layout key, never its title or list offset.
fn eui_to_child(x: entaxis-ui-engine::UiInstance, env: Placement,
    actions: List<String>) -> entaxis-ui-layout::Child {
    let t = default(env.tokens, {});
    let pref = default(default(env.preferred, {})[x.path], {});
    {
        id: x.path,
        width: eui_axis_request(x.layout, "width", t),
        height: eui_axis_request(x.layout, "height", t),
        preferred_width: default(pref.width, null),
        preferred_height: default(pref.height, null),
        measurements: default(pref.measurements, []),
        required: contains(actions, x.path),
    }
}

/// Select one matching responsive declaration in source order. The viewport and ancestors have
/// already been offered their widths. A group cannot be its own named ancestor.
fn eui_choose_layout(parent: entaxis-ui-engine::UiInstance,
    env: Placement) -> entaxis-ui-layout::Choice {
    let vs = default(env.variants, []);
    if len(vs) == 0 {
        {selected: "", code: ""}
    } else if any(vs, |v| contains([parent.path, parent.id], default(v.when.ancestor, ""))) {
        {selected: "", code: "UI103"}
    } else {
        eui_variant(default(env.offers, {}), pluck(vs, "when"))
    }
}

/// An already allocated extent wins. A fixed request can establish the group's own extent.
fn eui_group_extent(request: entaxis-ui-layout::Size, allocation: Number?) -> Number? {
    if allocation == null && request.kind == "fixed" { request.value } else { allocation }
}

/// Resolve the selected group's spacing and associated policies.
fn eui_to_box(parent: entaxis-ui-engine::UiInstance, env: Placement,
    style: Map<String, String>) -> entaxis-ui-layout::Layout {
    let t = default(env.tokens, {});
    {
        id: parent.path,
        kind: lower(default(style.kind, parent.kind)),
        width: eui_group_extent(eui_axis_request(style, "width", t), env.width),
        height: eui_group_extent(eui_axis_request(style, "height", t), env.height),
        padding: eui_units(style.padding, t),
        border: eui_units(style.border, t),
        gap: eui_units(style.gap, t),
        direction: style.direction,
        writing: style.writing,
        align: style.align,
        distribution: style.distribution,
        overflow: style.overflow,
        scroll_axis: style.scroll_axis,
    }
}

/// A failed responsive lookup, token or group never yields partial rectangles.
fn eui_bad_group(path: String, code: String, correction: String) -> Placed {
    {
        variant: "",
        result: {
            width: 0,
            height: 0,
            frames: [],
            findings: [{code: code, parent: path, axis: "", path: [path], correction: correction}],
        },
    }
}

/// A projected child's intrinsic dimensions must come from the target. An omitted measurement never
/// silently turns a requested text extent into a zero-size box.
fn eui_place_measured(box: entaxis-ui-layout::Layout,
    cs: List<entaxis-ui-layout::Child>) -> entaxis-ui-layout::Result {
    let r = eui_layout(box, cs);
    let missing = filter(
        cs,
        |c| c.width.kind == "hug" && c.preferred_width == null
            || c.height.kind == "hug" && c.preferred_height == null && len(c.measurements) == 0,
    );
    if len(missing) == 0 || any(
        r.findings,
        |f| contains(["UI100", "UI101", "UI106", "UI401"], f.code),
    ) {
        r
    } else {
        eui_reject_layout(
            box,
            map(
                missing,
                |c| {
                    code: "UI105",
                    parent: box.id,
                    axis: "",
                    path: [box.id, c.id],
                    correction: "Supply intrinsic measurements for Hug dimensions.",
                },
            ),
        )
    }
}

/// Resolve selected styles only. An explicit Fill or Fraction on the group still needs a parent.
fn eui_place_chosen(p: entaxis-ui-engine::UiInstance, children: List<entaxis-ui-engine::UiInstance>,
    actions: List<String>, env: Placement, variant: String) -> Placed {
    let chosen = find(default(env.variants, []), |v| v.when.name == variant);
    let style = merge(p.layout, default(chosen.layout, {}));
    let box = eui_to_box(p, env, style);
    let axes = ["width", "height"];
    let requests = map(axes, |axis| eui_axis_request(style, axis, default(env.tokens, {})));
    let indefinite = filter(
        range(2),
        |i| box[axes[i]] == null && contains(["fill", "fraction"], requests[i].kind),
    );
    if !eui_known_style(style) || any(children, |n| !eui_known_style(n.layout)) {
        eui_bad_group(p.path, "UI401", "Use only supported layout keys.")
    } else if any(requests, |r| !eui_size_valid(r)) {
        eui_bad_group(p.path, "UI100", "Check the requested size and supply all tokens.")
    } else if len(indefinite) > 0 {
        {
            variant: variant,
            result: eui_reject_layout(
                box,
                map(
                    indefinite,
                    |i| {
                        code: "UI101",
                        parent: p.path,
                        axis: axes[i],
                        path: [p.path + "." + requests[i].kind, "parent." + axes[i]],
                        correction: "Give the group a definite extent.",
                    },
                ),
            ),
        }
    } else {
        {
            variant: variant,
            result: eui_place_measured(box, map(children, |x| eui_to_child(x, env, actions))),
        }
    }
}

/// Place one projected row, column, stack or scroll viewport. The caller places each nested group
/// again with its allocated frame. Inline runs stay with their text for measurement by the target.
fn eui_place_group(tree: entaxis-ui-engine::UiTree, parent: String, env: Placement) -> Placed {
    let p = find(tree.nodes, |n| n.path == parent);
    if p == null || !contains(["Column", "Row", "Stack", "Scroll"], p.kind) {
        eui_bad_group(parent, "UI001", "Select a projected layout group by instance path.")
    } else {
        let selection = eui_choose_layout(p, env);
        let children = filter(tree.nodes, |n| len(n.ancestors) > 0 && last(n.ancestors) == parent);
        let actions = set(
            flatten(
                map(
                    filter(tree.nodes, |n| contains(["Link", "Button"], n.kind)),
                    |n| n.ancestors + [n.path],
                ),
            ),
        );
        if selection.code != "" {
            eui_bad_group(
                parent,
                selection.code,
                "Supply definite ancestor offers and a final unconditional branch.",
            )
        } else {
            eui_place_chosen(p, children, actions, env, selection.selected)
        }
    }
}
