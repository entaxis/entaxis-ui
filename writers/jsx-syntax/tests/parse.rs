//! The parser over the console screens, the refusal fixtures and the kit:
//! every screen is in the slice with the spans of records/console-design.md
//! §3.4, every fixture is refused once as writers/fixtures/jsx/refusals/
//! expected.tsv says, and every kit component is outside the slice.

use std::path::{Path, PathBuf};

use jsx_syntax::{CallBody, Class, Node, TextRun, Value, parse};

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
    ("InstanceView", 10),
    ("EventForm", 8),
    ("InputControl", 10),
    ("TraceLine", 14),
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
        assert!(!c.args.parameters.is_empty(), "{screen}");
    }
}

#[test]
fn typeview_has_the_spans_of_the_design() {
    let src = text("console/screens/TypeView.jsx");
    let c = parse(&src).component.expect("TypeView reads");
    let at = |s: jsx_syntax::Span| (s.start, s.end);
    assert_eq!(at(c.span), (0, 1210));
    assert_eq!(at(c.args.parameters[0].span), (91, 112));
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
        for p in &c.args.parameters {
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
    assert_eq!(rows.len(), 70);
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

#[test]
fn no_kit_component_is_in_the_slice_yet() {
    let mut names = Vec::new();
    for entry in std::fs::read_dir(root().join("kit")).expect("kit/") {
        let name = entry
            .expect("an entry")
            .file_name()
            .into_string()
            .expect("UTF-8");
        let src = text(&format!("kit/{name}"));
        let parsed = parse(&src);
        assert_eq!(parsed.component, None, "{name}");
        assert!(
            parsed
                .refusals
                .iter()
                .any(|r| r.kind == "composition" && r.class == Class::Unsupported),
            "{name}: {:#?}",
            parsed.refusals
        );
        names.push(name);
    }
    assert_eq!(names.len(), 17);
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
