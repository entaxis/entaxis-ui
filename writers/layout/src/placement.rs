//! `entaxis-ui-placement`: resolve a projected sibling group against token
//! values, ancestor offers and target measurements (0.6.x
//! `0-spec/entaxis-ui-placement.spec`).

use std::collections::BTreeMap;

use crate::engine::{UiInstance, UiTree};
use crate::layout::{
    CheckedResult, Child, Choice, Layout, Measurement, Result, Size, Variant, eui_layout,
    eui_reject_layout, eui_size_valid, eui_variant, layout_extent, plain_finding,
};
use crate::opt::{contains_text, lookup_num, lookup_str, text_or};
use crate::text::{lower, parse_number};

/// A responsive change affects only layout properties. The projected
/// instances survive.
#[derive(Clone, Debug, PartialEq)]
pub struct Responsive {
    pub when: Variant,
    pub layout: BTreeMap<String, String>,
}

/// Intrinsic measurements of one projected child, keyed by its complete
/// instance path.
#[derive(Clone, Debug, PartialEq)]
pub struct Preferred {
    pub width: Option<f64>,
    pub height: Option<f64>,
    pub measurements: Option<Vec<Measurement>>,
}

/// Width and height are the allocations given to the group by its parent.
/// Named offers are ancestor inline extents, evaluated before the group's
/// responsive branch.
#[derive(Clone, Debug, PartialEq)]
pub struct Placement {
    pub width: Option<f64>,
    pub height: Option<f64>,
    pub tokens: Option<BTreeMap<String, f64>>,
    pub offers: Option<BTreeMap<String, f64>>,
    pub variants: Option<Vec<Responsive>>,
    pub preferred: Option<BTreeMap<String, Preferred>>,
}

/// Source paths identify the parent, children and findings, even when keys
/// repeat a definition.
#[derive(Clone, Debug, PartialEq)]
pub struct Placed {
    pub variant: String,
    pub result: Result,
}

/// A placement with every field absent (`{}`).
pub fn no_placement() -> Placement {
    Placement {
        width: None,
        height: None,
        tokens: None,
        offers: None,
        variants: None,
        preferred: None,
    }
}

/// `default(default(env.preferred, {})[path], {})`.
fn preferred_of(env: &Placement, path: &str) -> Preferred {
    if let Some(preferred) = &env.preferred {
        for (k, v) in preferred {
            if k == path {
                return v.clone();
            }
        }
    }
    Preferred {
        width: None,
        height: None,
        measurements: None,
    }
}

/// Only previously resolved, nonnegative token values and numeric literals are
/// lengths. The negative sentinel ensures an unknown token fails size
/// validation.
pub fn eui_units(text: &Option<String>, tokens: &BTreeMap<String, f64>) -> Option<f64> {
    text.as_ref().map(|name| match lookup_num(tokens, name) {
        Some(token) => token,
        None => match parse_number(name) {
            Some(parsed) => parsed.value,
            None => -1.0,
        },
    })
}

/// A numeric literal or length token requests a fixed dimension. Fill and
/// Fraction take an optional weight and a required fraction respectively, from
/// the axis value.
pub fn eui_axis_request(
    style: &BTreeMap<String, String>,
    axis: &str,
    tokens: &BTreeMap<String, f64>,
) -> Size {
    let v = text_or(&lookup_str(style, axis), "hug");
    let explicit = v == "hug" || v == "fill" || v == "fraction" || v == "fixed";
    let value = if explicit {
        lookup_str(style, &(axis.to_string() + "_value"))
    } else {
        Some(v.clone())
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
    if lookup_str(style, &(axis.to_string() + "_value")).is_none() {
        return true;
    }
    let request = text_or(&lookup_str(style, axis), "hug");
    request == "fixed" || request == "fill" || request == "fraction"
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
    let t = env.tokens.clone().unwrap_or(BTreeMap::new());
    let pref = preferred_of(env, &x.path);
    Child {
        id: x.path.clone(),
        width: Some(eui_axis_request(&x.layout, "width", &t)),
        height: Some(eui_axis_request(&x.layout, "height", &t)),
        preferred_width: pref.width,
        preferred_height: pref.height,
        measurements: Some(pref.measurements.unwrap_or(Vec::new())),
        required: Some(contains_text(actions, &x.path)),
    }
}

/// Select one matching responsive declaration in source order. The viewport
/// and ancestors have already been offered their widths. A group cannot be its
/// own named ancestor. Unknown when `eui_variant` is.
pub fn eui_choose_layout(parent: &UiInstance, env: &Placement) -> Option<Choice> {
    let vs = env.variants.clone().unwrap_or(Vec::new());
    if vs.is_empty() {
        return Some(Choice {
            selected: String::new(),
            code: String::new(),
        });
    }
    for v in &vs {
        let ancestor = text_or(&v.when.ancestor, "");
        if ancestor == parent.path || ancestor == parent.id {
            return Some(Choice {
                selected: String::new(),
                code: "UI103".to_string(),
            });
        }
    }
    let whens: Vec<Variant> = vs.iter().map(|v| v.when.clone()).collect();
    eui_variant(&env.offers.clone().unwrap_or(BTreeMap::new()), &whens)
}

/// An already allocated extent wins. A fixed request can establish the group's
/// own extent.
pub fn eui_group_extent(request: &Size, allocation: Option<f64>) -> Option<f64> {
    if allocation.is_none() && request.kind == "fixed" {
        request.value
    } else {
        allocation
    }
}

/// Resolve the selected group's spacing and associated policies.
pub fn eui_to_box(
    parent: &UiInstance,
    env: &Placement,
    style: &BTreeMap<String, String>,
) -> Layout {
    let t = env.tokens.clone().unwrap_or(BTreeMap::new());
    Layout {
        id: parent.path.clone(),
        kind: lower(&text_or(&lookup_str(style, "kind"), &parent.kind)),
        width: eui_group_extent(&eui_axis_request(style, "width", &t), env.width),
        height: eui_group_extent(&eui_axis_request(style, "height", &t), env.height),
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

/// Whether an optional request is Hug and `other` holds, by 0.6.x's Kleene
/// `&&`: an absent request reads as unknown (`None`), which only a false
/// `other` decides.
fn hug_and(s: &Option<Size>, other: bool) -> Option<bool> {
    match s {
        Some(size) => Some(size.kind == "hug" && other),
        None => {
            if other {
                None
            } else {
                Some(false)
            }
        }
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
        let width_test = hug_and(&c.width, c.preferred_width.is_none());
        if width_test == Some(true) {
            missing.push(c.id.clone());
            continue;
        }
        let mut height_test = hug_and(&c.height, c.preferred_height.is_none());
        if height_test != Some(false) {
            match &c.measurements {
                Some(ms) => {
                    if !ms.is_empty() {
                        height_test = Some(false);
                    }
                }
                None => {
                    return CheckedResult {
                        error: "eui_place_measured(): let.missing: len() of null".to_string(),
                        present: false,
                        value: eui_reject_layout(box_, &Vec::new()),
                    };
                }
            }
        }
        if height_test == Some(true) {
            missing.push(c.id.clone());
        } else if width_test.is_none() || height_test.is_none() {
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
    if let Some(vs) = &env.variants {
        for v in vs {
            if v.when.name == variant {
                for (k, value) in &v.layout {
                    style.insert(k.clone(), value.clone());
                }
                break;
            }
        }
    }
    let box_ = eui_to_box(p, env, &style);
    let t = env.tokens.clone().unwrap_or(BTreeMap::new());
    let mut requests = Vec::new();
    for i in 0..2 {
        requests.push(eui_axis_request(&style, &axis_name(i), &t));
    }
    let mut indefinite = Vec::new();
    for i in 0..2 {
        let kind = &requests[i as usize].kind;
        if layout_extent(&box_, &axis_name(i)).is_none() && (kind == "fill" || kind == "fraction") {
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
        if !eui_size_valid(&Some(r.clone())) {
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
pub fn eui_place_group(tree: &UiTree, parent: &str, env: &Placement) -> Option<Placed> {
    let n = tree.nodes.len() as i64;
    let mut at = -1;
    for i in 0..n {
        if tree.nodes[i as usize].path == parent {
            at = i;
            break;
        }
    }
    if at < 0 {
        return Some(eui_bad_group(
            parent,
            "UI001",
            "Select a projected layout group by instance path.",
        ));
    }
    let p = &tree.nodes[at as usize];
    if !(p.kind == "Column" || p.kind == "Row" || p.kind == "Stack" || p.kind == "Scroll") {
        return Some(eui_bad_group(
            parent,
            "UI001",
            "Select a projected layout group by instance path.",
        ));
    }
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
    eui_choose_layout(p, env).map(|choice| {
        if choice.code.is_empty() {
            eui_place_chosen(p, &children, &actions, env, &choice.selected)
        } else {
            eui_bad_group(
                parent,
                &choice.code,
                "Supply definite ancestor offers and a final unconditional branch.",
            )
        }
    })
}
