//! The fixture `entaxis-placement-cases` (0.6.x
//! `fixtures/layout/entaxis-placement-cases.spec`): end-to-end placement
//! checks on projected inputs. Each test is one example case of the fixture,
//! numbered in source order.
//!
//! The fixture projects its trees with `eui_compile` and `eui_project` of
//! `entaxis-ui` and `entaxis-ui-engine`, which stay outside this library. The
//! trees below are those projections, as the pinned Entaxis 0.7.3 release
//! evaluates `placement_chapter()` and the two trees of `placement_list_case`
//! (`query ... | select to_json(...)`); every field is kept.

mod common;

use std::collections::BTreeMap;

use common::{instance, nums, texts, tree, variant};
use ui_layout::engine::UiTree;
use ui_layout::layout::no_measurements;
use ui_layout::opt::{some_num, some_num_map};
use ui_layout::placement::{
    OptListOfResponsive, OptMapOfPreferred, Placement, Preferred, Responsive, eui_place_group,
    no_placement,
};

const OPEN: &str = r#"["ChapterLink","open"]"#;
const BODY: &str = r#"["ChapterLink","open","body"]"#;

/// The actual chapter definition, based on a permitted snapshot of its four
/// public text fields.
fn placement_chapter() -> UiTree {
    let mut open = instance("open", OPEN, &[], "Link", "link", "", "", &[]);
    open.name = "The state space".to_string();
    open.argument = "state".to_string();
    open.destination = "state.html".to_string();
    let text = |id: &str, role: &str, order: &str, text: &str| {
        instance(
            id,
            &format!(r#"["ChapterLink","open","body","{id}"]"#),
            &[OPEN, BODY],
            "Text",
            role,
            order,
            text,
            &[],
        )
    };
    tree(vec![
        open,
        instance(
            "body",
            BODY,
            &[OPEN],
            "Column",
            "column",
            ".1000",
            "",
            &[
                ("gap", "space.sm"),
                ("padding", "space.lg"),
                ("width", "fill"),
            ],
        ),
        text("number", "label", ".1000.1000", "04"),
        text("title", "title", ".1000.1001", "The state space"),
        text("lead", "body", ".1000.1002", "Explore."),
        text("minutes", "secondary", ".1000.1003", "6 min"),
    ])
}

/// Use a named ancestor, choose the first matching declaration, and keep every
/// child path.
fn placement_chapter_case(width: f64) -> Vec<f64> {
    let tree = placement_chapter();
    let body = tree.nodes.iter().find(|n| n.id == "body").unwrap();
    let kids: Vec<_> = tree.nodes.iter().filter(|n| n.kind == "Text").collect();
    let pref: BTreeMap<String, Preferred> = kids
        .iter()
        .map(|c| {
            (
                c.path.clone(),
                Preferred {
                    width: some_num(64.0),
                    height: some_num(20.0),
                    measurements: no_measurements(),
                },
            )
        })
        .collect();
    let mut env = no_placement();
    env.width = some_num(width);
    env.offers = some_num_map(&nums(&[("pane", width), ("viewport", 1200.0)]));
    env.preferred = OptMapOfPreferred {
        present: true,
        value: pref,
    };
    env.tokens = some_num_map(&nums(&[("space.sm", 8.0), ("space.lg", 24.0)]));
    env.variants = OptListOfResponsive {
        present: true,
        value: vec![
            Responsive {
                when: variant("wide", Some("pane"), Some(480.0), None),
                layout: texts(&[("kind", "row")]),
            },
            Responsive {
                when: variant("compact", None, None, None),
                layout: BTreeMap::new(),
            },
        ],
    };
    let placed = eui_place_group(&tree, &body.path, &env);
    assert!(placed.present);
    let placement = placed.value;
    let r = &placement.result;
    let ids: Vec<&str> = r.frames.iter().map(|f| f.id.as_str()).collect();
    let paths: Vec<&str> = kids.iter().map(|k| k.path.as_str()).collect();
    let expected_variant = if width >= 480.0 { "wide" } else { "compact" };
    if !r.findings.is_empty() || ids != paths || placement.variant != expected_variant {
        return vec![];
    }
    let mut out = vec![r.width, r.height];
    out.extend(r.frames.iter().map(|f| f.x));
    out.extend(r.frames.iter().map(|f| f.y));
    out
}

#[test]
fn placement_chapter_case_1() {
    assert_eq!(
        placement_chapter_case(479.0),
        [
            479.0, 152.0, 24.0, 24.0, 24.0, 24.0, 24.0, 52.0, 80.0, 108.0
        ]
    );
}

#[test]
fn placement_chapter_case_2() {
    assert_eq!(
        placement_chapter_case(480.0),
        [
            480.0, 68.0, 24.0, 96.0, 168.0, 240.0, 24.0, 24.0, 24.0, 24.0
        ]
    );
}

#[test]
fn placement_chapter_case_3() {
    assert_eq!(
        placement_chapter_case(481.0),
        [
            481.0, 68.0, 24.0, 96.0, 168.0, 240.0, 24.0, 24.0, 24.0, 24.0
        ]
    );
}

/// The projection of the fixture's `Rail` definition with `show` set or not:
/// an omitted branch takes no space, and the numeric and text keys `1` stay
/// distinct (`i:1`, `s:1`).
fn rail(show: bool) -> UiTree {
    const RAIL: &str = r#"["Rail","rail"]"#;
    let mut nodes = vec![instance(
        "rail",
        RAIL,
        &[],
        "Row",
        "row",
        "",
        "",
        &[("gap", "10")],
    )];
    if show {
        nodes.push(instance(
            "marker",
            r#"["Rail","rail","marker"]"#,
            &[RAIL],
            "Text",
            "text",
            ".1000",
            "+",
            &[("height", "14"), ("width", "20")],
        ));
    }
    nodes.push(instance(
        "item",
        r#"["Rail","rail","repeat","s:1","item"]"#,
        &[RAIL],
        "Text",
        "text",
        ".1001.1000",
        "Red",
        &[("height", "16"), ("width", "fill")],
    ));
    nodes.push(instance(
        "item",
        r#"["Rail","rail","repeat","i:1","item"]"#,
        &[RAIL],
        "Text",
        "text",
        ".1001.1001",
        "Blue",
        &[("height", "16"), ("width", "fill")],
    ));
    tree(nodes)
}

/// An omitted branch takes no space. Numeric and text keys stay distinct
/// through placement.
fn placement_list_case(show: bool) -> Vec<f64> {
    let tree = rail(show);
    let mut env = no_placement();
    env.width = some_num(200.0);
    let place = eui_place_group(&tree, &tree.nodes[0].path, &env);
    assert!(place.present);
    place.value.result.frames.iter().map(|f| f.width).collect()
}

#[test]
fn placement_list_case_1() {
    assert_eq!(placement_list_case(true), [20.0, 80.0, 80.0]);
}

#[test]
fn placement_list_case_2() {
    assert_eq!(placement_list_case(false), [95.0, 95.0]);
}

/// A changed offer neither creates a new generation nor hides invalid sizes.
fn placement_bad_case(env: &Placement) -> Vec<String> {
    let tree = placement_chapter();
    let parent = tree.nodes.iter().find(|n| n.id == "body").unwrap();
    let placed = eui_place_group(&tree, &parent.path, env);
    assert!(placed.present);
    placed
        .value
        .result
        .findings
        .iter()
        .map(|f| f.code.clone())
        .collect()
}

#[test]
fn placement_bad_case_1() {
    let mut env = no_placement();
    env.width = some_num(320.0);
    env.tokens = some_num_map(&nums(&[("space.sm", 8.0), ("space.lg", 16.0)]));
    assert_eq!(
        placement_bad_case(&env),
        ["UI105", "UI105", "UI105", "UI105"]
    );
}

#[test]
fn placement_bad_case_2() {
    let mut env = no_placement();
    env.width = some_num(320.0);
    assert_eq!(placement_bad_case(&env), ["UI100"]);
}

#[test]
fn placement_bad_case_3() {
    let mut env = no_placement();
    env.tokens = some_num_map(&nums(&[("space.sm", 8.0), ("space.lg", 16.0)]));
    assert_eq!(placement_bad_case(&env), ["UI101"]);
}

#[test]
fn placement_bad_case_4() {
    let mut env = no_placement();
    env.width = some_num(320.0);
    env.offers = some_num_map(&nums(&[("body", 320.0)]));
    env.variants = OptListOfResponsive {
        present: true,
        value: vec![
            Responsive {
                when: variant("wide", Some("body"), Some(300.0), None),
                layout: BTreeMap::new(),
            },
            Responsive {
                when: variant("small", None, None, None),
                layout: BTreeMap::new(),
            },
        ],
    };
    assert_eq!(placement_bad_case(&env), ["UI103"]);
}

#[test]
fn placement_bad_case_5() {
    let mut env = no_placement();
    env.width = some_num(320.0);
    env.variants = OptListOfResponsive {
        present: true,
        value: vec![Responsive {
            when: variant("plain", None, None, None),
            layout: texts(&[("unknown_scale", "blue")]),
        }],
    };
    assert_eq!(placement_bad_case(&env), ["UI401"]);
}
