//! The parser over the console screens, the refusal fixtures and the kit:
//! every screen is in the slice with the spans of records/console-design.md
//! §3.4, every fixture is refused once as writers/fixtures/jsx/refusals/
//! expected.tsv says, every kit component is in the slice's kit extension
//! (§3.6), and the components of writers/fixtures/jsx/parameters, without
//! `args` or with a plain-value parameter, are in the slice (D44).

use std::path::{Path, PathBuf};

use jsx_syntax::{CallBody, Node, PortableKind, TextRun, Value, parse};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The screens and the number of their nodes in preorder.
const SCREENS: [(&str, usize); 7] = [
    ("Console", 6),
    ("TypeScreen", 10),
    ("TypeView", 18),
    ("InstanceView", 12),
    ("EventForm", 8),
    ("InputControl", 26),
    ("TraceLine", 16),
];

#[test]
fn every_screen_is_in_the_slice() {
    for (screen, nodes) in SCREENS {
        let src = text(&format!("console/screens/{screen}.jsx"));
        let parsed = parse(&src);
        assert_eq!(parsed.refusals, vec![], "{screen}");
        let c = parsed.component.expect("a component");
        assert_eq!(c.root.preorder().len(), nodes, "{screen}");
        assert!(c.summary.is_some(), "{screen}");
        assert!(!c.parameters().is_empty(), "{screen}");
    }
}

/// A field block without `args`, with a summary or empty, is a component
/// without parameters (corpus row 72); nothing is inferred for it.
#[test]
fn a_component_without_args_has_no_parameters() {
    for (file, summary) in [("Overview", true), ("Footer", false)] {
        let src = text(&format!("writers/fixtures/jsx/parameters/{file}.jsx"));
        let parsed = parse(&src);
        assert_eq!(parsed.refusals, vec![], "{file}");
        let c = parsed.component.expect("a component");
        assert_eq!(c.args, None, "{file}");
        assert!(c.parameters().is_empty() && c.slot().is_none(), "{file}");
        assert_eq!(c.summary.is_some(), summary, "{file}");
    }
}

/// A parameter of a plain value type keeps its type as written.
#[test]
fn a_plain_value_parameter_keeps_its_type() {
    let src = text("writers/fixtures/jsx/parameters/Section.jsx");
    let c = parse(&src).component.expect("Section reads");
    let [p] = c.parameters() else {
        panic!("one parameter")
    };
    assert_eq!((p.name.as_str(), p.value_type.as_str()), ("title", "Text"));
    assert_eq!(p.span.text(&src), "title: Text");
    assert_eq!(p.type_span.text(&src), "Text");
    assert_eq!(p.default, None);
    assert_eq!(c.slot(), None);
}

/// A Text parameter keeps its default (records/console-design.md D80): the
/// texts of the buttons of ListField and MapField, each with the range of
/// its text between the quotes; the entry's range ends at the closing quote
/// and the type's at the type.
#[test]
fn a_text_parameter_keeps_its_default() {
    for name in ["ListField", "MapField"] {
        let src = text(&format!("kit/{name}.jsx"));
        let parsed = parse(&src);
        assert_eq!(parsed.refusals, vec![], "{name}");
        let c = parsed.component.expect("a component");
        let defaults: Vec<(&str, &str, &str)> = c
            .parameters()
            .iter()
            .filter_map(|p| {
                let d = p.default.as_ref()?;
                assert_eq!(d.span.text(&src), d.text, "{name}");
                Some((p.name.as_str(), p.value_type.as_str(), d.text.as_str()))
            })
            .collect();
        assert_eq!(
            defaults,
            vec![
                ("addLabel", "Text", "Add"),
                ("removeLabel", "Text", "Remove")
            ],
            "{name}"
        );
        for p in c.parameters() {
            assert_eq!(p.type_span.text(&src), p.value_type, "{name}");
            let entry = match &p.default {
                Some(d) => format!("{}: {} = \"{}\"", p.name, p.value_type, d.text),
                None => format!("{}: {}", p.name, p.value_type),
            };
            assert_eq!(p.span.text(&src), entry, "{name}");
        }
    }
}

#[test]
fn typeview_has_the_spans_of_the_design() {
    let src = text("console/screens/TypeView.jsx");
    let c = parse(&src).component.expect("TypeView reads");
    let at = |s: jsx_syntax::Span| (s.start, s.end);
    assert_eq!(at(c.span), (0, 1210));
    assert_eq!(at(c.parameters()[0].span), (91, 112));
    assert_eq!(at(c.root.span()), (117, 1209));
    let Node::Call(stack) = &c.root else {
        panic!("a call")
    };
    assert_eq!(at(stack.attributes[0].span), (124, 140));
    let nodes = c.root.preorder();
    let Node::Each(each) = nodes[2] else {
        panic!("node 2 is an Each")
    };
    let Value::Expr { expr, .. } = &each.of.value else {
        panic!("of is an expression")
    };
    assert_eq!(at(expr.span()), (198, 209));
    let Node::Call(paragraph) = nodes[4] else {
        panic!("node 4 is a call")
    };
    let CallBody::Text(body) = &paragraph.body else {
        panic!("a text body")
    };
    let TextRun::Expr { expr, braces } = &body.runs[0] else {
        panic!("run 0 is bound")
    };
    assert_eq!((at(*braces), at(expr.span())), ((301, 313), (302, 312)));
    let TextRun::Literal { text: t, span } = &body.runs[1] else {
        panic!("run 1 is literal")
    };
    assert_eq!((t.as_str(), at(*span)), (": ", (313, 315)));
    let Node::If(choose) = nodes[5] else {
        panic!("node 5 is an If")
    };
    assert_eq!(at(choose.tag.span), (352, 431));
    let Value::Expr { expr, .. } = &choose.test.value else {
        panic!("test is an expression")
    };
    assert_eq!(at(expr.span()), (362, 373));
}

#[test]
fn spans_hold_their_constructs() {
    for (screen, _) in SCREENS {
        let src = text(&format!("console/screens/{screen}.jsx"));
        let c = parse(&src).component.expect("a component");
        for p in c.parameters() {
            assert_eq!(p.span.text(&src), format!("{}: {}", p.name, p.value_type));
        }
        for n in c.root.preorder() {
            let s = n.span().text(&src);
            assert!(s.starts_with('<') && s.ends_with('>'), "{screen}: {s}");
            let attrs: Vec<&jsx_syntax::Attribute> = match n {
                Node::Element(e) => e.attributes.iter().collect(),
                Node::Call(c) => c.attributes.iter().collect(),
                Node::If(i) => vec![&i.test],
                Node::Each(e) => vec![&e.of, &e.item],
                Node::Query(q) => [&q.source, &q.item]
                    .into_iter()
                    .chain(&q.arguments)
                    .collect(),
                Node::Insertion(_) => Vec::new(),
            };
            for a in attrs {
                let s = a.span.text(&src);
                assert!(s.starts_with(&format!("{}=", a.name)), "{screen}: {s}");
                match &a.value {
                    Value::Text {
                        text: t,
                        span,
                        quoted,
                    } => {
                        assert_eq!(span.text(&src), t);
                        assert_eq!(quoted.text(&src), format!("\"{t}\""));
                    }
                    Value::Expr { expr, braces } => {
                        assert_eq!(braces.text(&src), format!("{{{}}}", expr.span().text(&src)));
                    }
                    Value::Action { call, braces } => {
                        assert_eq!(braces.text(&src), format!("{{{}}}", call.span.text(&src)));
                    }
                }
            }
            if let Some(k) = n.key() {
                assert_eq!(
                    k.braces.text(&src),
                    format!("{{{}}}", k.expr.span().text(&src))
                );
            }
            if let Node::Call(call) = n
                && let CallBody::Text(body) = &call.body
            {
                let mut joined = String::new();
                for run in &body.runs {
                    match run {
                        TextRun::Literal { text: t, span } => {
                            assert_eq!(span.text(&src), t);
                            joined.push_str(t);
                        }
                        TextRun::Expr { braces, .. } => joined.push_str(braces.text(&src)),
                        TextRun::Children { span } => joined.push_str(span.text(&src)),
                    }
                }
                assert_eq!(body.span.text(&src), joined, "{screen}");
            }
        }
    }
}

struct Expected {
    file: String,
    kind: String,
    class: String,
    start: u32,
    end: u32,
    reason: String,
}

fn expected() -> Vec<Expected> {
    text("writers/fixtures/jsx/refusals/expected.tsv")
        .lines()
        .filter(|l| !l.starts_with('#') && !l.is_empty())
        .map(|l| {
            let f: Vec<&str> = l.split('\t').collect();
            assert_eq!(f.len(), 6, "{l}");
            Expected {
                file: f[0].into(),
                kind: f[1].into(),
                class: f[2].into(),
                start: f[3].parse().expect("a start"),
                end: f[4].parse().expect("an end"),
                reason: f[5].into(),
            }
        })
        .collect()
}

#[test]
fn every_refusal_fixture_is_refused_once() {
    let rows = expected();
    assert_eq!(rows.len(), 96);
    let dir = root().join("writers/fixtures/jsx/refusals");
    let mut files: Vec<String> = std::fs::read_dir(&dir)
        .expect("the fixtures")
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n != "expected.tsv")
        .collect();
    files.sort();
    let mut listed: Vec<String> = rows.iter().map(|r| r.file.clone()).collect();
    listed.sort();
    assert_eq!(files, listed, "every fixture has one expected row");
    for row in rows {
        let src = text(&format!("writers/fixtures/jsx/refusals/{}", row.file));
        let parsed = parse(&src);
        if row.kind == "call" || row.kind == "file" {
            // The reader refuses these: a name no input or kit declares, a
            // file that is no component file. The text alone is in the slice.
            if row.file.ends_with(".jsx") {
                assert_eq!(parsed.refusals, vec![], "{}", row.file);
            }
            continue;
        }
        assert_eq!(parsed.component, None, "{}", row.file);
        assert_eq!(
            parsed.refusals.len(),
            1,
            "{}: {:#?}",
            row.file,
            parsed.refusals
        );
        let r = &parsed.refusals[0];
        let got = (
            r.kind.as_str(),
            r.class.name(),
            r.span.start,
            r.span.end,
            r.reason.as_str(),
        );
        let want = (
            row.kind.as_str(),
            row.class.as_str(),
            row.start,
            row.end,
            row.reason.as_str(),
        );
        assert_eq!(got, want, "{}", row.file);
    }
}

/// Every kit component: a slot `children: html` and one portable root that
/// binds `id` and shows the slot, as a run of a Text or as the one node of
/// a Column or a Row.
#[test]
fn every_kit_component_is_in_the_kit_extension() {
    let mut names = Vec::new();
    for entry in std::fs::read_dir(root().join("kit")).expect("kit/") {
        let name = entry
            .expect("an entry")
            .file_name()
            .into_string()
            .expect("UTF-8");
        let src = text(&format!("kit/{name}"));
        let parsed = parse(&src);
        assert_eq!(parsed.refusals, vec![], "{name}");
        let c = parsed.component.expect("a component");
        let slot = c.slot().expect("a slot");
        assert_eq!(slot.span.text(&src), "children: html", "{name}");
        assert_eq!(slot.type_span.text(&src), "html", "{name}");
        let Node::Element(root) = &c.root else {
            panic!("{name}: a portable root")
        };
        let id = root.attribute("id").expect("an id");
        assert!(
            matches!(&id.value, Value::Expr { expr, .. } if expr.span().text(&src) == "id"),
            "{name}"
        );
        if root.kind.holds_text() {
            assert!(root.children.is_empty(), "{name}");
            let body = root.text.as_ref().expect("a text");
            let [TextRun::Children { span }] = body.runs.as_slice() else {
                panic!("{name}: one run {{children}}")
            };
            assert_eq!(span.text(&src), "{children}", "{name}");
        } else {
            assert_eq!(root.text, None, "{name}");
            let [Node::Insertion(i)] = root.children.as_slice() else {
                panic!("{name}: one node {{children}}")
            };
            assert_eq!(i.span.text(&src), "{children}", "{name}");
        }
        assert_eq!(c.root.preorder().len(), 1 + root.children.len(), "{name}");
        names.push(name);
    }
    assert_eq!(names.len(), 32);
}

#[test]
fn textfield_has_the_spans_of_its_source() {
    let src = text("kit/TextField.jsx");
    let c = parse(&src).component.expect("TextField reads");
    let at = |s: jsx_syntax::Span| (s.start, s.end);
    assert_eq!(at(c.span), (0, 366));
    let params: Vec<(u32, u32)> = c.parameters().iter().map(|p| at(p.span)).collect();
    assert_eq!(params, [(161, 169), (172, 182), (185, 196), (199, 213)]);
    let slot = c.slot().expect("a slot");
    assert_eq!(
        (at(slot.span), at(slot.name_span), at(slot.type_span)),
        ((216, 230), (216, 224), (226, 230))
    );
    let Node::Element(text) = &c.root else {
        panic!("a Text")
    };
    assert_eq!(text.kind, PortableKind::Text);
    assert_eq!(
        (at(text.tag.span), at(text.tag.start_tag)),
        ((235, 365), (235, 348))
    );
    let attrs: Vec<(&str, (u32, u32))> = text
        .attributes
        .iter()
        .map(|a| (a.name.as_str(), at(a.span)))
        .collect();
    assert_eq!(
        attrs,
        [
            ("id", (241, 248)),
            ("role", (249, 261)),
            ("control", (262, 281)),
            ("variant", (282, 301)),
            ("label", (302, 315)),
            ("name", (316, 327)),
            ("required", (328, 347)),
        ]
    );
    let Value::Expr { expr, braces } = &text.attribute("id").expect("id").value else {
        panic!("a bound id")
    };
    assert_eq!((at(*braces), at(expr.span())), ((244, 248), (245, 247)));
    let body = text.text.as_ref().expect("a text");
    assert_eq!(at(body.span), (348, 358));
    assert_eq!(
        body.runs,
        [TextRun::Children {
            span: jsx_syntax::Span::new(348, 358)
        }]
    );
}

#[test]
fn deep_nesting_is_refused_not_overflowed() {
    let mut src = String::from("---\nsummary: Deep.\nargs:\n  x: Text\n---\n");
    for _ in 0..1000 {
        src.push_str("<Stack id=\"s\">\n");
    }
    let parsed = parse(&src);
    assert_eq!(parsed.component, None);
    assert_eq!(parsed.refusals[0].kind, "syntax");
}
