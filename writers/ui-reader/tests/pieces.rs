//! The reader over the synthetic screens of the pieces a site is made of
//! (records/console-design.md D177 on), each a directory `<name>` of
//! writers/fixtures/jsx with its screens, the model they read (every `.spec`
//! file but `page.spec`) and their pages (`page.spec`): the screens read
//! into the expected units of writers/fixtures/<name> byte for byte, which
//! check with `.model/`, the kit's units as the reader writes them, the
//! model and the pages. The writer's side is writers/ui-web/tests/pieces.rs.

mod common;

use common::{
    assert_check, assert_expected_units, assert_spans, files, instances, request_with, text,
};
use spec_protocol::{File, ReaderAnswer, ReaderRequest};

const PIECES: [&str; 12] = [
    "depot", "filter", "harbour", "hub", "past", "pictures", "recorded", "rings", "rows", "runs",
    "site", "tally",
];

/// The `--with` sources of the screens of `piece`: the IR, the kit's units
/// and the model they read.
fn with(piece: &str) -> Vec<String> {
    let mut with = vec![
        "writers/fixtures/model-01".to_string(),
        "writers/fixtures/kit".to_string(),
    ];
    with.extend(
        files(&format!("writers/fixtures/jsx/{piece}"), ".spec")
            .into_iter()
            .filter(|f| !f.ends_with("/page.spec")),
    );
    with
}

fn read(piece: &str) -> (ReaderRequest, ReaderAnswer) {
    let inputs = files(&format!("writers/fixtures/jsx/{piece}"), ".jsx")
        .into_iter()
        .map(|path| File {
            text: text(&path),
            path,
        })
        .collect();
    read_inputs(piece, inputs)
}

fn read_inputs(piece: &str, inputs: Vec<File>) -> (ReaderRequest, ReaderAnswer) {
    let with = with(piece);
    let with: Vec<&str> = with.iter().map(String::as_str).collect();
    let request = request_with(inputs, &with, piece);
    let answer = ui_reader::read(&request);
    (request, answer)
}

#[test]
fn the_screens_read_into_the_expected_units() {
    for piece in PIECES {
        let (request, answer) = read(piece);
        assert_eq!(answer.diagnostics, vec![], "{piece}");
        assert_eq!(answer.problems(&request), Vec::<String>::new(), "{piece}");
        assert_expected_units(
            &answer,
            &format!("writers/fixtures/{piece}"),
            &format!("build/writers/{piece}-units"),
        );
        assert_spans(&request, &answer);
        let (_, _, refused) = answer.coverage.counts();
        assert!(refused.is_empty(), "{piece}: {refused:?}");
    }
}

#[test]
fn the_units_check_with_the_read_kit_the_model_and_the_pages() {
    let (_, kit) = common::answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    for piece in PIECES {
        let (_, units) = read(piece);
        assert_eq!(units.diagnostics, vec![], "{piece}");
        let beside = files(&format!("writers/fixtures/jsx/{piece}"), ".spec");
        let beside: Vec<&str> = beside.iter().map(String::as_str).collect();
        assert_check(&[(piece, &units), ("kit", &kit)], &beside);
    }
}

/// The message of the one problem the reader finds in the screen
/// `Probe.jsx` of the body `body`, over the model of `piece`, with the
/// parameters `args`.
fn problem(piece: &str, args: &str, body: &str) -> String {
    let source = format!("---\nsummary: A probe.\n{args}---\n<Stack id=\"probe\">{body}</Stack>\n");
    let (_, answer) = read_inputs(
        piece,
        vec![File {
            path: "Probe.jsx".into(),
            text: source,
        }],
    );
    let [diagnostic] = answer.diagnostics.as_slice() else {
        panic!("{body}: {:?}", answer.diagnostics);
    };
    diagnostic.message.clone()
}

/// A list, a set and a map fit a parameter by what they hold (D242): the types
/// stand whole in the refusal, and one that is not known is taken.
#[test]
fn a_list_of_another_type_is_refused_by_name() {
    let refused = |given: &str, declared: &str| {
        let screen = |name: &str, args: &str, body: &str| File {
            path: format!("{name}.jsx"),
            text: format!(
                "---\nsummary: A probe.\nargs:\n  {args}\n---\n<Stack id=\"probe\">{body}</Stack>\n"
            ),
        };
        let shown = "<Paragraph id=\"p\">{count(names)}</Paragraph>";
        let (_, answer) = read_inputs(
            "pictures",
            vec![
                screen("Names", &format!("names: {declared}"), shown),
                screen(
                    "Probe",
                    &format!("items: {given}"),
                    "<Names names={items}/>",
                ),
            ],
        );
        let messages = answer.diagnostics.iter().map(|d| d.message.clone());
        messages.collect::<Vec<_>>()
    };
    for (given, declared) in [
        ("List<Natural>", "List<Text>"),
        ("List<List<Bool>>", "List<List<Text>>"),
        ("Set<Bool>", "Set<Natural>"),
        ("Map<Text, Bool>", "Map<Text, Text>"),
        ("Map<Natural, Text>", "Map<Text, Text>"),
        ("Option<List<Natural>>", "List<Option<Text>>"),
        ("List<ui::Point>", "List<Text>"),
    ] {
        assert_eq!(
            refused(given, declared),
            [format!(
                "argument: a {given} for the parameter `names` of <Names>, a {declared}"
            )]
        );
    }
    for (given, declared) in [
        ("List<Text>", "List<Text>"),
        ("List<Text>", "List<Option<Text>>"),
        ("List<Natural>", "List<Value>"),
        ("Map<Text, Value>", "Map<Text, Bool>"),
        ("List<ui::Quantity>", "List<ui::Point>"),
    ] {
        assert_eq!(refused(given, declared), Vec::<String>::new(), "{given}");
    }
}

/// An Image names a resource of the model (D177).
#[test]
fn an_image_of_no_resource_is_refused_by_name() {
    let (_, answer) = read("pictures");
    let unit = instances(&answer.units[0].text);
    let sources: Vec<&str> = unit
        .values()
        .filter_map(|(_, fields)| fields.get("source").map(String::as_str))
        .collect();
    assert_eq!(sources.len(), 3);
    assert!(sources.contains(&"gallery::tile"), "{sources:?}");
    let message = problem(
        "pictures",
        "",
        "<Image id=\"i\" source=\"gallery::round\" decorative={true}/>",
    );
    assert!(
        message.contains("the model has no std::core::Resource `gallery::round`"),
        "{message}"
    );
}

/// A Stage names the script of its drawing, a resource of the model, says in
/// words what the page has to say without it, and holds nothing else (D236).
#[test]
fn a_stage_without_its_script_or_its_words_is_refused_by_name() {
    let given = [
        ("label", "label=\"L\""),
        ("about", "about=\"A\""),
        ("stop", "stop=\"S\""),
        ("script", "script=\"gallery::tile\""),
    ];
    let stage = |without: &str, more: &str| {
        let kept = given.iter().filter(|(name, _)| *name != without);
        let attributes: Vec<&str> = kept.map(|(_, a)| *a).chain([more]).collect();
        problem(
            "pictures",
            "",
            &format!("<Stage id=\"s\" {}", attributes.join(" ")),
        )
    };
    for (without, more, why) in [
        ("label", "/>", "a Stage needs its name: `label`"),
        ("about", "/>", "what its drawing shows: `about`"),
        ("stop", "/>", "the button that ends its script: `stop`"),
        ("script", "/>", "the resource of its script: `script`"),
        (
            "script",
            "script=\"gallery::round\"/>",
            "no std::core::Resource `gallery::round`",
        ),
        ("", "within=\"list\"/>", "`within`: both or neither"),
        ("", "value=\"1\"/>", "value takes an expression: value={"),
        (
            "",
            "><Text id=\"t\">x</Text></Stage>",
            "a Stage holds no children",
        ),
        ("", "href=\"a.html\"/>", "href"),
    ] {
        let message = stage(without, more);
        assert!(message.contains(why), "{more}: {message}");
    }
}

/// A count of a value (D178) counts the items of a list, or the values a
/// field has in them, and the value is one of their kind.
#[test]
fn a_count_of_a_value_is_typed_by_the_items_it_counts() {
    let args = "args:\n  parts: List<atlas::Part>\n";
    let of = |e: &str| {
        problem(
            "tally",
            args,
            &format!("<Paragraph id=\"p\">{{{e}}}</Paragraph>"),
        )
    };
    for (e, what) in [
        (
            "count(parts.status, Broken)",
            "`Broken` is no member of atlas::Status, the type of an item of `parts.status`: \
             Planned, Built",
        ),
        (
            "count(parts.name, 3)",
            "an item of `parts.name` is a Text and `3` a Natural",
        ),
        (
            "count(parts.status.x, Built)",
            "`parts.status.x`: the closed set `atlas::Status` has no field `x`",
        ),
        (
            "count(parts.size, Built)",
            "`atlas::Part` has no field `size`",
        ),
        ("count(nothing, 1)", "`nothing` names nothing in scope"),
    ] {
        let message = of(e);
        assert!(message.contains(what), "{e}: {message}");
    }
    let message = problem(
        "tally",
        "args:\n  part: atlas::Part\n",
        "<Paragraph id=\"p\">{count(part.name, \"x\")}</Paragraph>",
    );
    assert!(
        message.contains("`part.name` is a Text; count(path, value) counts the items of a list"),
        "{message}"
    );
}
