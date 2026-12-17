//! `entaxis-ui-placement`: resolve a projected sibling group against token
//! values, ancestor offers and target measurements (0.6.x
//! `0-spec/entaxis-ui-placement.spec`).

use std::collections::BTreeMap;

use crate::engine::{UiInstance, UiTree};
use crate::layout::{
    Child, Choice, Layout, OptChoice, OptListOfMeasurement, OptSize, Result, Size, Variant,
    default_measurements, eui_layout, eui_reject_layout, eui_size_valid, eui_variant,
    layout_extent, no_measurements, plain_finding, some_measurements, some_size,
};
use crate::opt::{
    OptMapOfNum, OptNum, OptStr, contains_text, default_num_map, default_str, lookup_num,
    lookup_str, no_num, no_num_map, some_bool, some_num, some_str,
};
use crate::text::{lower, parse_number};

/// A responsive change affects only layout properties. The projected
/// instances survive.
#[derive(Clone, Debug, PartialEq)]
pub struct Responsive {
    pub when: Variant,
    pub layout: BTreeMap<String, String>,
}

/// `List<Responsive>?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptListOfResponsive {
    pub present: bool,
    pub value: Vec<Responsive>,
}

/// Intrinsic measurements of one projected child, keyed by its complete
/// instance path.
#[derive(Clone, Debug, PartialEq)]
pub struct Preferred {
    pub width: OptNum,
    pub height: OptNum,
    pub measurements: OptListOfMeasurement,
}

/// `Map<String, Preferred>?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptMapOfPreferred {
    pub present: bool,
    pub value: BTreeMap<String, Preferred>,
}

/// Width and height are the allocations given to the group by its parent.
/// Named offers are ancestor inline extents, evaluated before the group's
/// responsive branch.
#[derive(Clone, Debug, PartialEq)]
pub struct Placement {
    pub width: OptNum,
    pub height: OptNum,
    pub tokens: OptMapOfNum,
    pub offers: OptMapOfNum,
    pub variants: OptListOfResponsive,
    pub preferred: OptMapOfPreferred,
}

/// Source paths identify the parent, children and findings, even when keys
/// repeat a definition.
#[derive(Clone, Debug, PartialEq)]
pub struct Placed {
    pub variant: String,
    pub result: Result,
}

/// `Placed?`: unknown (null) when the responsive choice is.
#[derive(Clone, Debug, PartialEq)]
pub struct OptPlaced {
    pub present: bool,
    pub value: Placed,
}

/// A result, an unknown result (`present` false), or the error 0.6.x stops
/// with (`error` holds its message, empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedResult {
    pub error: String,
    pub present: bool,
    pub value: Result,
}

/// A placement with every field absent (`{}`).
pub fn no_placement() -> Placement {
    Placement {
        width: no_num(),
        height: no_num(),
        tokens: no_num_map(),
        offers: no_num_map(),
        variants: OptListOfResponsive {
            present: false,
            value: Vec::new(),
        },
        preferred: OptMapOfPreferred {
            present: false,
            value: BTreeMap::new(),
        },
    }
}

/// `default(env.variants, [])`.
fn default_variants(env: &Placement) -> Vec<Responsive> {
    if env.variants.present {
        env.variants.value.clone()
    } else {
        Vec::new()
    }
}

/// `default(default(env.preferred, {})[path], {})`.
fn preferred_of(env: &Placement, path: &str) -> Preferred {
    if env.preferred.present {
        for (k, v) in &env.preferred.value {
            if k == path {
                return v.clone();
            }
        }
    }
    Preferred {
        width: no_num(),
        height: no_num(),
        measurements: no_measurements(),
    }
}

/// Only previously resolved, nonnegative token values and numeric literals are
/// lengths. The negative sentinel ensures an unknown token fails size
/// validation.
pub fn eui_units(text: &OptStr, tokens: &BTreeMap<String, f64>) -> OptNum {
    if !text.present {
        return no_num();
    }
    let token = lookup_num(tokens, &text.value);
    if token.present {
        return token;
    }
    let parsed = parse_number(&text.value);
    if parsed.present {
        some_num(parsed.value)
    } else {
        some_num(-1.0)
    }
}

/// A numeric literal or length token requests a fixed dimension. Fill and
/// Fraction take an optional weight and a required fraction respectively, from
/// the axis value.
pub fn eui_axis_request(
    style: &BTreeMap<String, String>,
    axis: &str,
    tokens: &BTreeMap<String, f64>,
) -> Size {
    let v = default_str(&lookup_str(style, axis), "hug");
    let explicit = v == "hug" || v == "fill" || v == "fraction" || v == "fixed";
    let value = if explicit {
        lookup_str(style, &(axis.to_string() + "_value"))
    } else {
        some_str(&v)
    };
    Size {
        kind: if explicit {
            v.clone()
        } else {
            "fixed".to_string()
        },
        value: eui_units(&value, tokens),
        min: eui_units(&lookup_str(style, &(axis.to_string() + "_min")), tokens),
        max: eui_units(&lookup_str(style, &(axis.to_string() + "_max")), tokens),
    }
}

/// A key of an axis request.
fn axis_key(k: &str) -> bool {
    k == "width"
        || k == "height"
        || k == "width_value"
        || k == "height_value"
        || k == "width_min"
        || k == "height_min"
        || k == "width_max"
        || k == "height_max"
}

/// A key of the group's own policies.
fn group_key(k: &str) -> bool {
    k == "kind"
        || k == "gap"
        || k == "padding"
        || k == "border"
        || k == "align"
        || k == "distribution"
        || k == "overflow"
        || k == "scroll_axis"
        || k == "direction"
        || k == "writing"
}

/// A `<axis>_value` key needs an explicit Fixed, Fill or Fraction request.
fn value_key_known(style: &BTreeMap<String, String>, axis: &str) -> bool {
    if !lookup_str(style, &(axis.to_string() + "_value")).present {
        return true;
    }
    let request = lookup_str(style, axis);
    request.present
        && (request.value == "fixed" || request.value == "fill" || request.value == "fraction")
}

/// Reject unsupported layout keys instead of letting an unrecognized
/// constraint disappear.
pub fn eui_known_style(style: &BTreeMap<String, String>) -> bool {
    for k in style.keys() {
        if !(axis_key(k) || group_key(k)) {
            return false;
        }
    }
    value_key_known(style, "width") && value_key_known(style, "height")
}

/// Preserve the child's full path as the layout key, never its title or list
/// offset.
pub fn eui_to_child(x: &UiInstance, env: &Placement, actions: &[String]) -> Child {
    let t = default_num_map(&env.tokens);
    let pref = preferred_of(env, &x.path);
    Child {
        id: x.path.clone(),
        width: some_size(&eui_axis_request(&x.layout, "width", &t)),
        height: some_size(&eui_axis_request(&x.layout, "height", &t)),
        preferred_width: pref.width.clone(),
        preferred_height: pref.height.clone(),
        measurements: some_measurements(&default_measurements(&pref.measurements)),
        required: some_bool(contains_text(actions, &x.path)),
    }
}

/// Select one matching responsive declaration in source order. The viewport
/// and ancestors have already been offered their widths. A group cannot be its
/// own named ancestor. Unknown when `eui_variant` is.
pub fn eui_choose_layout(parent: &UiInstance, env: &Placement) -> OptChoice {
    let vs = default_variants(env);
    if vs.is_empty() {
        return OptChoice {
            present: true,
            value: Choice {
                selected: String::new(),
                code: String::new(),
            },
        };
    }
    for v in &vs {
        let ancestor = default_str(&v.when.ancestor, "");
        if ancestor == parent.path || ancestor == parent.id {
            return OptChoice {
                present: true,
                value: Choice {
                    selected: String::new(),
                    code: "UI103".to_string(),
                },
            };
        }
    }
    let mut whens = Vec::new();
    for v in &vs {
        whens.push(v.when.clone());
    }
    eui_variant(&default_num_map(&env.offers), &whens)
}

/// An already allocated extent wins. A fixed request can establish the group's
/// own extent.
pub fn eui_group_extent(request: &Size, allocation: &OptNum) -> OptNum {
    if !allocation.present && request.kind == "fixed" {
        request.value.clone()
    } else {
        allocation.clone()
    }
}

/// Resolve the selected group's spacing and associated policies.
pub fn eui_to_box(
    parent: &UiInstance,
    env: &Placement,
    style: &BTreeMap<String, String>,
) -> Layout {
    let t = default_num_map(&env.tokens);
    Layout {
        id: parent.path.clone(),
        kind: lower(&default_str(&lookup_str(style, "kind"), &parent.kind)),
        width: eui_group_extent(&eui_axis_request(style, "width", &t), &env.width),
        height: eui_group_extent(&eui_axis_request(style, "height", &t), &env.height),
        padding: eui_units(&lookup_str(style, "padding"), &t),
        border: eui_units(&lookup_str(style, "border"), &t),
        gap: eui_units(&lookup_str(style, "gap"), &t),
        direction: lookup_str(style, "direction"),
        writing: lookup_str(style, "writing"),
        align: lookup_str(style, "align"),
        distribution: lookup_str(style, "distribution"),
        overflow: lookup_str(style, "overflow"),
        scroll_axis: lookup_str(style, "scroll_axis"),
    }
}

/// A failed responsive lookup, token or group never yields partial rectangles.
pub fn eui_bad_group(path: &str, code: &str, correction: &str) -> Placed {
    let issues = vec![plain_finding(
        code,
        path,
        "",
        vec![path.to_string()],
        correction,
    )];
    Placed {
        variant: String::new(),
        result: Result {
            width: 0.0,
            height: 0.0,
            frames: Vec::new(),
            findings: issues,
        },
    }
}

/// Kleene `&&` of 0.6.x, its operands 1 (true), 0 (false) or -1 (unknown).
fn and3(a: i64, b: i64) -> i64 {
    if a == 0 || b == 0 {
        0
    } else if a == 1 && b == 1 {
        1
    } else {
        -1
    }
}

/// Whether an optional request is Hug: -1 (unknown) when it is absent, as
/// 0.6.x reads a member of a missing field.
fn hug3(s: &OptSize) -> i64 {
    if !s.present {
        -1
    } else if s.value.kind == "hug" {
        1
    } else {
        0
    }
}

/// A projected child's intrinsic dimensions must come from the target. An
/// omitted measurement never silently turns a requested text extent into a
/// zero-size box.
///
/// Its filter reads `c.width.kind`, `c.height.kind` and
/// `len(c.measurements)` as 0.6.x evaluates them: an absent request makes a
/// test unknown, and `len` of absent measurements, when it is reached, is
/// the error `eui_place_measured(): let.missing: len() of null`. An unknown
/// test makes the result unknown unless a validation finding decides it.
pub fn eui_place_measured(box_: &Layout, cs: &[Child]) -> CheckedResult {
    let r = eui_layout(box_, cs);
    let mut missing = Vec::new();
    let mut unknown = false;
    for c in cs {
        let width_test = and3(
            hug3(&c.width),
            if c.preferred_width.present { 0 } else { 1 },
        );
        let mut test = width_test;
        if width_test != 1 {
            let mut height_test = and3(
                hug3(&c.height),
                if c.preferred_height.present { 0 } else { 1 },
            );
            if height_test != 0 {
                if !c.measurements.present {
                    return CheckedResult {
                        error: "eui_place_measured(): let.missing: len() of null".to_string(),
                        present: false,
                        value: eui_reject_layout(box_, &Vec::new()),
                    };
                }
                height_test = and3(
                    height_test,
                    if c.measurements.value.is_empty() {
                        1
                    } else {
                        0
                    },
                );
            }
            test = if width_test == 0 && height_test == 0 {
                0
            } else if height_test == 1 {
                1
            } else {
                -1
            };
        }
        if test == 1 {
            missing.push(c.id.clone());
        } else if test == -1 {
            unknown = true;
        }
    }
    let mut decided = false;
    for f in &r.findings {
        if f.code == "UI100" || f.code == "UI101" || f.code == "UI106" || f.code == "UI401" {
            decided = true;
            break;
        }
    }
    if (!unknown && missing.is_empty()) || decided {
        return CheckedResult {
            error: String::new(),
            present: true,
            value: r,
        };
    }
    if unknown {
        return CheckedResult {
            error: String::new(),
            present: false,
            value: eui_reject_layout(box_, &Vec::new()),
        };
    }
    let mut issues = Vec::new();
    for id in &missing {
        issues.push(plain_finding(
            "UI105",
            &box_.id,
            "",
            vec![box_.id.clone(), id.clone()],
            "Supply intrinsic measurements for Hug dimensions.",
        ));
    }
    CheckedResult {
        error: String::new(),
        present: true,
        value: eui_reject_layout(box_, &issues),
    }
}

/// `axes[i]` of `["width", "height"]`.
fn axis_name(i: i64) -> String {
    if i == 0 {
        "width".to_string()
    } else {
        "height".to_string()
    }
}

/// Resolve selected styles only. An explicit Fill or Fraction on the group
/// still needs a parent.
pub fn eui_place_chosen(
    p: &UiInstance,
    children: &[UiInstance],
    actions: &[String],
    env: &Placement,
    variant: &str,
) -> Placed {
    let mut style = p.layout.clone();
    for v in &default_variants(env) {
        if v.when.name == variant {
            for (k, value) in &v.layout {
                style.insert(k.clone(), value.clone());
            }
            break;
        }
    }
    let box_ = eui_to_box(p, env, &style);
    let t = default_num_map(&env.tokens);
    let mut requests = Vec::new();
    for i in 0..2 {
        requests.push(eui_axis_request(&style, &axis_name(i), &t));
    }
    let mut indefinite = Vec::new();
    for i in 0..2 {
        let kind = &requests[i as usize].kind;
        if !layout_extent(&box_, &axis_name(i)).present && (kind == "fill" || kind == "fraction") {
            indefinite.push(i);
        }
    }
    let mut known = eui_known_style(&style);
    if known {
        for n in children {
            if !eui_known_style(&n.layout) {
                known = false;
                break;
            }
        }
    }
    if !known {
        return eui_bad_group(&p.path, "UI401", "Use only supported layout keys.");
    }
    for r in &requests {
        if !eui_size_valid(&some_size(r)) {
            return eui_bad_group(
                &p.path,
                "UI100",
                "Check the requested size and supply all tokens.",
            );
        }
    }
    if !indefinite.is_empty() {
        let mut issues = Vec::new();
        for i in &indefinite {
            let axis = axis_name(*i);
            let path = vec![
                p.path.clone() + "." + &requests[*i as usize].kind,
                "parent.".to_string() + &axis,
            ];
            issues.push(plain_finding(
                "UI101",
                &p.path,
                &axis,
                path,
                "Give the group a definite extent.",
            ));
        }
        return Placed {
            variant: variant.to_string(),
            result: eui_reject_layout(&box_, &issues),
        };
    }
    let mut cs = Vec::new();
    for x in children {
        cs.push(eui_to_child(x, env, actions));
    }
    let placed = eui_place_measured(&box_, &cs);
    if !placed.error.is_empty() || !placed.present {
        panic!("eui_place_chosen(): projected children have requests and measurements");
    }
    Placed {
        variant: variant.to_string(),
        result: placed.value,
    }
}

/// Place one projected row, column, stack or scroll viewport. The caller
/// places each nested group again with its allocated frame. Inline runs stay
/// with their text for measurement by the target. Unknown when the responsive
/// choice is (no valid variant matches the offers).
pub fn eui_place_group(tree: &UiTree, parent: &str, env: &Placement) -> OptPlaced {
    let n = tree.nodes.len() as i64;
    let mut at = -1;
    for i in 0..n {
        if tree.nodes[i as usize].path == parent {
            at = i;
            break;
        }
    }
    if at < 0 {
        return some_placed(eui_bad_group(
            parent,
            "UI001",
            "Select a projected layout group by instance path.",
        ));
    }
    let p = &tree.nodes[at as usize];
    if !(p.kind == "Column" || p.kind == "Row" || p.kind == "Stack" || p.kind == "Scroll") {
        return some_placed(eui_bad_group(
            parent,
            "UI001",
            "Select a projected layout group by instance path.",
        ));
    }
    let selection = eui_choose_layout(p, env);
    let mut children = Vec::new();
    for node in &tree.nodes {
        let k = node.ancestors.len() as i64;
        if k > 0 && node.ancestors[(k - 1) as usize] == parent {
            children.push(node.clone());
        }
    }
    let mut actions: Vec<String> = Vec::new();
    for node in &tree.nodes {
        if node.kind == "Link" || node.kind == "Button" {
            for a in &node.ancestors {
                if !contains_text(&actions, a) {
                    actions.push(a.clone());
                }
            }
            if !contains_text(&actions, &node.path) {
                actions.push(node.path.clone());
            }
        }
    }
    if !selection.present {
        return OptPlaced {
            present: false,
            value: eui_bad_group(parent, "", ""),
        };
    }
    if !selection.value.code.is_empty() {
        return some_placed(eui_bad_group(
            parent,
            &selection.value.code,
            "Supply definite ancestor offers and a final unconditional branch.",
        ));
    }
    some_placed(eui_place_chosen(
        p,
        &children,
        &actions,
        env,
        &selection.value.selected,
    ))
}

/// A known placement.
fn some_placed(value: Placed) -> OptPlaced {
    OptPlaced {
        present: true,
        value,
    }
}
