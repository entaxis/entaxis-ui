//! `entaxis-ui-placement`: resolve a projected sibling group against token
//! values, ancestor offers and target measurements (0.6.x
//! `0-spec/entaxis-ui-placement.spec`).

use std::collections::BTreeMap;

use crate::engine::{UiInstance, UiTree};
use crate::layout::{
    Child, Choice, Layout, OptListOfMeasurement, Result, Size, Variant, default_measurements,
    eui_layout, eui_reject_layout, eui_size_valid, eui_variant, layout_extent, no_measurements,
    plain_finding, some_measurements, some_size,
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
        parsed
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
/// own named ancestor.
pub fn eui_choose_layout(parent: &UiInstance, env: &Placement) -> Choice {
    let vs = default_variants(env);
    if vs.is_empty() {
        return Choice {
            selected: String::new(),
            code: String::new(),
        };
    }
    for v in &vs {
        let ancestor = default_str(&v.when.ancestor, "");
        if ancestor == parent.path || ancestor == parent.id {
            return Choice {
                selected: String::new(),
                code: "UI103".to_string(),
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

/// A projected child's intrinsic dimensions must come from the target. An
/// omitted measurement never silently turns a requested text extent into a
/// zero-size box.
pub fn eui_place_measured(box_: &Layout, cs: &[Child]) -> Result {
    let r = eui_layout(box_, cs);
    let mut missing = Vec::new();
    for c in cs {
        let width_hug =
            c.width.present && c.width.value.kind == "hug" && !c.preferred_width.present;
        let height_hug = c.height.present
            && c.height.value.kind == "hug"
            && !c.preferred_height.present
            && default_measurements(&c.measurements).is_empty();
        if width_hug || height_hug {
            missing.push(c.id.clone());
        }
    }
    let mut keep = missing.is_empty();
    if !keep {
        for f in &r.findings {
            if f.code == "UI100" || f.code == "UI101" || f.code == "UI106" || f.code == "UI401" {
                keep = true;
                break;
            }
        }
    }
    if keep {
        return r;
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
    eui_reject_layout(box_, &issues)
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
    Placed {
        variant: variant.to_string(),
        result: eui_place_measured(&box_, &cs),
    }
}

/// Place one projected row, column, stack or scroll viewport. The caller
/// places each nested group again with its allocated frame. Inline runs stay
/// with their text for measurement by the target.
pub fn eui_place_group(tree: &UiTree, parent: &str, env: &Placement) -> Placed {
    let n = tree.nodes.len() as i64;
    let mut at = -1;
    for i in 0..n {
        if tree.nodes[i as usize].path == parent {
            at = i;
            break;
        }
    }
    if at < 0 {
        return eui_bad_group(
            parent,
            "UI001",
            "Select a projected layout group by instance path.",
        );
    }
    let p = &tree.nodes[at as usize];
    if !(p.kind == "Column" || p.kind == "Row" || p.kind == "Stack" || p.kind == "Scroll") {
        return eui_bad_group(
            parent,
            "UI001",
            "Select a projected layout group by instance path.",
        );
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
    if !selection.code.is_empty() {
        return eui_bad_group(
            parent,
            &selection.code,
            "Supply definite ancestor offers and a final unconditional branch.",
        );
    }
    eui_place_chosen(p, &children, &actions, env, &selection.selected)
}
