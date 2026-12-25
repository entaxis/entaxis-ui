//! The parser over the console screens, the refusal fixtures and the kit:
//! every screen is in the slice with the spans of records/console-design.md
//! §3.4, every fixture is refused once as writers/fixtures/jsx/refusals/
//! expected.tsv says, every kit component is in the slice's kit extension
//! (§3.6), and the components of writers/fixtures/jsx/parameters, without
//! `args` or with a plain-value parameter, are in the slice (D44).

use std::path::{Path, PathBuf};

use jsx_syntax::{
    CallBody, Node, PortableKind, TextRun, Value, is_message, message_code, parse,
    placeholder_problem,
};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The screens and the number of their nodes in preorder.
const SCREENS: [(&str, usize); 10] = [
    ("Console", 9),
    ("TypeScreen", 32),
    ("TypeView", 46),
    ("InstanceView", 24),
    ("EventForm", 16),
    ("InstanceView4", 34),
    ("EventForm4", 8),
    ("InputControl", 32),
    ("TraceLine", 20),
    ("TraceLine4", 24),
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
        let messages: &[(&str, &str, &str)] = if name == "ListField" {
            &[
                ("itemMessage", "Text", "{label} item {position}"),
                ("missingMessage", "Text", "{label}: no value given"),
            ]
        } else {
            &[
                ("keyMessage", "Text", "{label} key {position}"),
                ("valueMessage", "Text", "{label} value {position}"),
                ("missingMessage", "Text", "{label}: no value given"),
                (
                    "duplicateMessage",
                    "Text",
                    "{label}: the key {key} is given twice, in entries {earlier} and {later}; a map's keys are distinct",
                ),
            ]
        };
        let mut expected = vec![
            ("addLabel", "Text", "Add"),
            ("removeLabel", "Text", "Remove"),
        ];
        expected.extend_from_slice(messages);
        assert_eq!(defaults, expected, "{name}");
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

/// A default is a text in double quotes that holds any character a literal
/// attribute holds (records/console-design.md D84): `: ` and ` #`, which a
/// plain YAML scalar cannot hold, `=` and ` = `, `,`, `)` and the `}` that
/// closes a placeholder. It keeps the rules of a literal attribute's text:
/// a `}` outside a placeholder, an entity and a quote inside it stay
/// refused.
#[test]
fn a_default_holds_any_text_a_literal_attribute_holds() {
    let defaults = [
        (
            "colon",
            "{label}: {entry} is negative; a decimal is 0 or more",
        ),
        ("equals", "a = b, c=d"),
        ("comma", "one, two,three"),
        ("paren", "f(x) (y))"),
        ("brace", "({label}) {entry}{limit}"),
        ("hash", "#1: done # not a comment"),
        ("all", "{label}: x = (1, 2) {entry}"),
    ];
    let mut src = String::from("---\nsummary: Defaults.\nargs:\n");
    for (name, text) in defaults {
        src.push_str(&format!("  {name}: Text = \"{text}\"\n"));
    }
    src.push_str("---\n<Badge id=\"b\">x</Badge>\n");
    let parsed = parse(&src);
    assert_eq!(parsed.refusals, vec![]);
    let c = parsed.component.expect("a component");
    let read: Vec<(&str, &str, &str)> = c
        .parameters()
        .iter()
        .map(|p| {
            let d = p.default.as_ref().expect("a default");
            assert_eq!(d.span.text(&src), d.text, "{}", p.name);
            assert_eq!(p.type_span.text(&src), "Text", "{}", p.name);
            assert_eq!(
                p.span.text(&src),
                format!("{}: Text = \"{}\"", p.name, d.text)
            );
            (p.name.as_str(), p.value_type.as_str(), d.text.as_str())
        })
        .collect();
    let expected: Vec<(&str, &str, &str)> =
        defaults.iter().map(|(n, t)| (*n, "Text", *t)).collect();
    assert_eq!(read, expected);

    for (text, reason) in [
        (
            "a } b: c",
            "not in the slice: braces in a default outside the placeholders of a message, `{name}`",
        ),
        ("a: &amp; b", "not in the slice: an entity in a default"),
        (
            "a\" b: \"c",
            "not in the slice: a default is a text in double quotes: `name: Text = \"text\"`",
        ),
    ] {
        let src = format!(
            "---\nsummary: One refused default.\nargs:\n  x: Text = \"{text}\"\n---\n<Badge id=\"b\">x</Badge>\n"
        );
        let parsed = parse(&src);
        let [refusal] = parsed.refusals.as_slice() else {
            panic!("one refusal of {text}: {:?}", parsed.refusals)
        };
        assert_eq!(
            (refusal.kind.as_str(), refusal.reason.as_str()),
            ("field-block:default", reason),
            "{text}"
        );
    }
}

#[test]
fn typeview_has_the_spans_of_the_design() {
    let src = text("console/screens/TypeView.jsx");
    let c = parse(&src).component.expect("TypeView reads");
    let at = |s: jsx_syntax::Span| (s.start, s.end);
    assert_eq!(at(c.span), (0, 3240));
    assert_eq!(at(c.parameters()[0].span), (391, 412));
    assert_eq!(at(c.root.span()), (417, 3239));
    let Node::Call(stack) = &c.root else {
        panic!("a call")
    };
    assert_eq!(at(stack.attributes[0].span), (424, 440));
    let nodes = c.root.preorder();
    let Node::Each(each) = nodes[6] else {
        panic!("node 6 is an Each")
    };
    let Value::Expr { expr, .. } = &each.of.value else {
        panic!("of is an expression")
    };
    assert_eq!(at(expr.span()), (682, 693));
    let Node::Call(paragraph) = nodes[24] else {
        panic!("node 24 is a call")
    };
    let CallBody::Text(body) = &paragraph.body else {
        panic!("a text body")
    };
    let TextRun::Expr { expr, braces } = &body.runs[0] else {
        panic!("run 0 is bound")
    };
    assert_eq!((at(*braces), at(expr.span())), ((1719, 1731), (1720, 1730)));
    let TextRun::Literal { text: t, span } = &body.runs[1] else {
        panic!("run 1 is literal")
    };
    assert_eq!((t.as_str(), at(*span)), (": ", (1731, 1733)));
    let Node::If(choose) = nodes[11] else {
        panic!("node 11 is an If")
    };
    assert_eq!(at(choose.tag.span), (926, 1017));
    let Value::Expr { expr, .. } = &choose.test.value else {
        panic!("test is an expression")
    };
    assert_eq!(at(expr.span()), (936, 947));
}

#[test]
fn spans_hold_their_constructs() {
    for (screen, _) in SCREENS {
        let src = text(&format!("console/screens/{screen}.jsx"));
        let c = parse(&src).component.expect("a component");
        for p in c.parameters() {
            let default = p
                .default
                .as_ref()
                .map_or(String::new(), |d| format!(" = \"{}\"", d.text));
            assert_eq!(
                p.span.text(&src),
                format!("{}: {}{default}", p.name, p.value_type)
            );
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
                    .chain(&q.messages)
                    .collect(),
                Node::Program(p) => [&p.run, &p.item].into_iter().chain(&p.messages).collect(),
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
                    Value::Action { call, braces } | Value::Message { call, braces } => {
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
                        TextRun::Inline { .. } => {
                            panic!("the JSX of this line writes no form: {screen}")
                        }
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
    assert_eq!(rows.len(), 152);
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
/// a Column or a Row. MachineGraph's root is a Graph (records/console-design.md
/// D121): it binds `id`, holds nothing and declares no slot. RunLog and
/// RunStatus compose the kit's components under a portable root that binds
/// `id` and declare no slot (records/run-host-design.md §3.2).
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
        if let Node::Element(root) = &c.root
            && root.kind == jsx_syntax::PortableKind::Graph
        {
            assert_eq!(name, "MachineGraph.jsx");
            assert!(c.slot().is_none() && root.children.is_empty() && root.text.is_none());
            let id = root.attribute("id").expect("an id");
            assert!(
                matches!(&id.value, Value::Expr { expr, .. } if expr.span().text(&src) == "id")
            );
            names.push(name);
            continue;
        }
        // The past of a figure is drawn of its points (D219), a time shows its own
        // (D221), and a cell its figure, what those of its column come to or
        // nothing (D222): leaves, as a graph.
        if [
            "Age.jsx",
            "ClockTime.jsx",
            "DurationCell.jsx",
            "EmptyCell.jsx",
            "FigureCell.jsx",
            "KpiLine.jsx",
            "LargestCell.jsx",
            "SumCell.jsx",
        ]
        .contains(&name.as_str())
        {
            assert!(c.slot().is_none(), "{name}");
            let Node::Element(root) = &c.root else {
                panic!("{name}: a portable root")
            };
            assert!(
                root.attribute("id").is_some() && root.children.is_empty(),
                "{name}"
            );
            names.push(name);
            continue;
        }
        // The views of a run in the page and of what a model declares compose
        // the kit's own components under one portable root that binds `id`,
        // and declare no slot (records/run-host-design.md §3.2, D235).
        if [
            "DeclaredTable.jsx",
            "DerivedTable.jsx",
            "LevelList.jsx",
            "RollUpTable.jsx",
            "RunLog.jsx",
            "RunStatus.jsx",
            "Step.jsx",
        ]
        .contains(&name.as_str())
        {
            assert!(c.slot().is_none(), "{name}");
            let Node::Element(root) = &c.root else {
                panic!("{name}: a portable root")
            };
            let id = root.attribute("id").expect("an id");
            assert!(
                matches!(&id.value, Value::Expr { expr, .. } if expr.span().text(&src) == "id"),
                "{name}"
            );
            assert!(!root.children.is_empty(), "{name}");
            names.push(name);
            continue;
        }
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
    assert_eq!(names.len(), 119);
}

#[test]
fn textfield_has_the_spans_of_its_source() {
    let src = text("kit/TextField.jsx");
    let c = parse(&src).component.expect("TextField reads");
    let at = |s: jsx_syntax::Span| (s.start, s.end);
    assert_eq!(at(c.span), (0, 835));
    let params: Vec<(u32, u32)> = c.parameters().iter().map(|p| at(p.span)).collect();
    assert_eq!(
        params,
        [
            (409, 417),
            (420, 430),
            (433, 444),
            (447, 461),
            (464, 485),
            (488, 509),
            (512, 620)
        ]
    );
    let slot = c.slot().expect("a slot");
    assert_eq!(
        (at(slot.span), at(slot.name_span), at(slot.type_span)),
        ((623, 637), (623, 631), (633, 637))
    );
    let Node::Element(text) = &c.root else {
        panic!("a Text")
    };
    assert_eq!(text.kind, PortableKind::Text);
    assert_eq!(
        (at(text.tag.span), at(text.tag.start_tag)),
        ((642, 834), (642, 817))
    );
    let attrs: Vec<(&str, (u32, u32))> = text
        .attributes
        .iter()
        .map(|a| (a.name.as_str(), at(a.span)))
        .collect();
    assert_eq!(
        attrs,
        [
            ("id", (648, 655)),
            ("role", (656, 668)),
            ("control", (669, 688)),
            ("variant", (689, 708)),
            ("label", (709, 722)),
            ("name", (723, 734)),
            ("required", (735, 754)),
            ("rows", (755, 766)),
            ("initial", (767, 784)),
            ("changedMessage", (785, 816)),
        ]
    );
    let Value::Expr { expr, braces } = &text.attribute("id").expect("id").value else {
        panic!("a bound id")
    };
    assert_eq!((at(*braces), at(expr.span())), ((651, 655), (652, 654)));
    let body = text.text.as_ref().expect("a text");
    assert_eq!(at(body.span), (817, 827));
    assert_eq!(
        body.runs,
        [TextRun::Children {
            span: jsx_syntax::Span::new(817, 827)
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

/// Messages (records/console-design.md D83): a `<code>Message` attribute
/// of a control holds its text, a default's and a literal's braces are its
/// placeholders, a Query names its messages apart from its arguments, and
/// a call gives a parameter a message filled when the page is built, a call
/// of named arguments.
#[test]
fn messages_hold_placeholders_and_a_call_gives_a_message() {
    assert!(is_message("negativeMessage") && is_message("httpTextMessage"));
    assert!(!is_message("Message") && !is_message("NegativeMessage") && !is_message("addLabel"));
    assert_eq!(message_code("httpEmptyMessage"), Some("httpEmpty"));
    assert_eq!(placeholder_problem("{label}: {entry} is negative"), None);
    for bad in ["{label", "label}", "{}", "{a b}", "{1}"] {
        assert!(placeholder_problem(bad).is_some(), "{bad}");
    }

    let src = text("kit/DecimalField.jsx");
    let parsed = parse(&src);
    assert_eq!(parsed.refusals, vec![]);
    let c = parsed.component.expect("a component");
    let negative = c
        .parameters()
        .iter()
        .find(|p| p.name == "negativeMessage")
        .and_then(|p| p.default.as_ref())
        .expect("the default of negativeMessage");
    assert_eq!(
        negative.text,
        "{label}: {entry} is negative; a decimal is 0 or more"
    );
    assert_eq!(negative.span.text(&src), negative.text);
    let Node::Element(root) = &c.root else {
        panic!("a Text root")
    };
    let codes: Vec<&str> = root
        .attributes
        .iter()
        .filter_map(|a| message_code(&a.name))
        .collect();
    assert_eq!(
        codes,
        ["empty", "negative", "malformed", "fraction", "above"]
    );

    let src = text("console/screens/TypeScreen.jsx");
    let c = parse(&src).component.expect("a component");
    let query = c
        .root
        .preorder()
        .into_iter()
        .find_map(|n| match n {
            Node::Query(q) => Some(q.clone()),
            _ => None,
        })
        .expect("the Query");
    let names: Vec<&str> = query.arguments.iter().map(|a| a.name.as_str()).collect();
    assert_eq!(names, ["path"]);
    let messages: Vec<&str> = query.messages.iter().map(|a| a.name.as_str()).collect();
    assert_eq!(
        messages,
        [
            "httpMessage",
            "httpTextMessage",
            "httpEmptyMessage",
            "networkMessage",
            "answerMessage",
            "inputMessage"
        ]
    );
    let Value::Text { text: http, .. } = &query.messages[0].value else {
        panic!("a literal message")
    };
    assert_eq!(http, "HTTP {status}: {code}: {error}");

    let src = text("console/screens/InputControl.jsx");
    let c = parse(&src).component.expect("a component");
    let mut keys = Vec::new();
    for n in c.root.preorder() {
        if let Node::Call(call) = n {
            for a in &call.attributes {
                if let Value::Message { call: m, braces } = &a.value {
                    assert_eq!(a.name, "label");
                    assert_eq!(braces.text(&src), format!("{{{}}}", m.span.text(&src)));
                    let args: Vec<&str> = m.arguments.iter().map(|x| x.name.as_str()).collect();
                    assert_eq!(args, ["label"]);
                    keys.push(m.action.clone());
                }
            }
        }
    }
    assert_eq!(keys, ["valueLabel", "itemLabel", "keyLabel", "valueLabel"]);
}
