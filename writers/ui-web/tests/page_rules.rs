//! The rules of a page that UI 0.6.x held in `valid_page`,
//! `eui_route_problem` and `eui_borrow` (`0-spec/entaxis-ui/page.spec`,
//! `0-spec/entaxis-ui.spec`), held on the new line by the checker of the IR
//! or by the writer (records/parity.md, P-portable-21; records/
//! console-design.md D203). Each test names the examples it stands for by
//! their function and number in the old source.

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;

/// The body of a page whose root is the element `root`.
const ROOT: &str = "body : Body {
    form = Element
    element = root
}
";

fn repository() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The IR and a page whose entry takes the text `offer`, by default
/// `unknown`, and has the instance `body`, which `instances` declares; or
/// the errors of its check.
fn checked(instances: &str) -> Result<Model, Vec<String>> {
    let dir = repository().join("writers/fixtures/model-01");
    let mut sources: Vec<SourceFile> = std::fs::read_dir(&dir)
        .expect("the IR")
        .map(|e| e.expect("an entry").file_name().into_string())
        .map(|name| name.expect("UTF-8"))
        .filter(|name| name.ends_with(".spec") && name != ".spec")
        .map(|name| SourceFile {
            text: std::fs::read_to_string(dir.join(&name)).expect("a unit of the IR"),
            name: format!("writers/fixtures/model-01/{name}"),
        })
        .collect();
    sources.sort_by(|a, b| a.name.cmp(&b.name));
    sources.push(SourceFile {
        name: "rules.spec".into(),
        text: format!(
            "spec 0.1

package rules

use ui::{{Binding, Body, Component, Destination, Element, Layout, Page, Parameter, Route, Run, Semantics, SlotRef, TextRuns}}

page : Page {{
    file = \"index.html\"
    title = \"Rules\"
    entry = screen
}}

screen : Component {{
    symbol = \"Screen\"
    parameters = [offer]
    body = body
}}

offer : Parameter {{
    name = \"offer\"
    valueType = \"Text\"
    default = \"unknown\"
}}

{instances}"
        ),
    });
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {}", d.code, d.message))
        .collect();
    if errors.is_empty() {
        Ok(checked.model.expect("a model"))
    } else {
        Err(errors)
    }
}

fn model(instances: &str) -> Model {
    checked(instances).unwrap_or_else(|errors| panic!("{errors:#?}\n{instances}"))
}

/// What the page's main element holds.
fn shown(instances: &str) -> String {
    let files = ui_web::render(&model(instances))
        .unwrap_or_else(|r| panic!("{}: {}\n{instances}", r.code, r.message));
    let page = files
        .iter()
        .find(|f| f.path() == "index.html")
        .and_then(|f| f.text())
        .expect("the page");
    let (_, rest) = page.split_once("<main id=\"ui-root\">").expect("a main");
    rest.split_once("</main>").expect("its end").0.to_string()
}

/// The code and the message of the writer's refusal.
fn refused(instances: &str) -> (&'static str, String) {
    match ui_web::render(&model(instances)) {
        Ok(_) => panic!("written\n{instances}"),
        Err(r) => {
            assert!(r.span.is_some(), "no span: {}", r.message);
            (r.code, r.message)
        }
    }
}

/// An element of the instance `name` with the lines `fields`.
fn element(name: &str, id: &str, kind: &str, fields: &str) -> String {
    format!("\n{name} : Element {{\n    id = \"{id}\"\n    kind = {kind}\n{fields}}}\n")
}

/// A Text of the instance `name` that shows `text`.
fn text(name: &str, id: &str, text: &str) -> String {
    element(name, id, "Text", &format!("    text = {name}_runs\n")) + &runs(name, text)
}

/// The runs `<name>_runs` of the one literal `text`.
fn runs(name: &str, text: &str) -> String {
    format!(
        "\n{name}_runs : TextRuns {{\n    runs = [{name}_run]\n}}\n\n{name}_run : Run {{\n    form = Literal\n    literal = \"{text}\"\n}}\n"
    )
}

/// The bodies of the elements `names`, `<name>_body` each.
fn bodies(names: &[&str]) -> String {
    names
        .iter()
        .map(|n| format!("\n{n}_body : Body {{\n    form = Element\n    element = {n}\n}}\n"))
        .collect()
}

/// A Link of the instance `name` to `href` with the lines `fields`.
fn link(name: &str, id: &str, href: &str, fields: &str) -> String {
    element(
        name,
        id,
        "Link",
        &format!("    semantics = {name}_role\n    destination = {name}_to\n{fields}"),
    ) + &format!(
        "\n{name}_role : Semantics {{\n    role = Link\n}}\n\n{name}_to : Destination {{\n    href = {name}_href_runs\n}}\n"
    ) + &runs(&format!("{name}_href"), href)
}

/// `valid_page` 5, one ID twice. An ID is the path of the local IDs around
/// it, so a child may repeat the local ID of its parent, which 0.6.x
/// refused; two elements beside each other may not.
#[test]
fn an_id_is_unique_in_its_page() {
    let nested = [
        ROOT.to_string(),
        element("root", "start", "Column", "    children = [b_body]\n"),
        bodies(&["b"]),
        text("b", "start", "B"),
    ]
    .concat();
    assert_eq!(
        shown(&nested),
        "<div id=\"start\" class=\"Column\"><p id=\"start.start\">B</p></div>"
    );
    let beside = |second: &str| {
        [
            ROOT.to_string(),
            element(
                "root",
                "start",
                "Column",
                "    children = [a_body, b_body]\n",
            ),
            bodies(&["a", "b"]),
            text("a", "one", "A"),
            text("b", second, "B"),
        ]
        .concat()
    };
    assert!(shown(&beside("two")).contains("<p id=\"start.two\">B</p>"));
    let (code, message) = refused(&beside("one"));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("two elements with the ID `start.one`"),
        "{message}"
    );
}

/// A fragment is a second ID, written as it is, at the start of what its
/// element holds (records/console-design.md D218): a list and a row hand it to
/// their first, and an element whose own ID it is needs none.
#[test]
fn a_fragment_is_an_id_as_it_was_written() {
    let list = |id: &str, fragments: [&str; 2]| {
        [
            ROOT.to_string(),
            element(
                "root",
                id,
                "UnorderedList",
                "    children = [a_body, b_body]\n    fragment = top_runs\n",
            ),
            runs("top", fragments[0]),
            bodies(&["a", "b"]),
            element("a", "one", "ListItem", "    text = a_runs\n"),
            runs("a", "A"),
            element(
                "b",
                "two",
                "ListItem",
                "    text = b_runs\n    fragment = place_runs\n",
            ),
            runs("b", "B"),
            runs("place", fragments[1]),
        ]
        .concat()
    };
    assert_eq!(
        shown(&list("start", ["all", "g_two.x"])),
        "<ul id=\"start\"><li id=\"start.one\"><span id=\"all\" class=\"ui-fragment\"></span>A</li>\
         <li id=\"start.two\"><span id=\"g_two.x\" class=\"ui-fragment\"></span>B</li></ul>"
    );
    for (ids, id) in [(["all", "all"], "all"), (["all", "start.one"], "start.one")] {
        let (code, message) = refused(&list("start", ids));
        assert_eq!(code, "ui-web-invalid", "{message}");
        assert!(
            message.contains(&format!("two elements with the ID `{id}`")),
            "{message}"
        );
    }
    let (_, message) = refused(&list("start", ["all", "a place"]));
    assert!(
        message.contains("an ID is a text without white space"),
        "{message}"
    );

    let own = |id: &str| {
        let fields = "    text = root_runs\n    fragment = place_runs\n";
        [
            ROOT.to_string(),
            element("root", id, "Text", fields),
            runs("root", "A"),
            runs("place", "start"),
        ]
        .concat()
    };
    assert_eq!(shown(&own("start")), "<p id=\"start\">A</p>");
    assert!(shown(&own("other")).contains("<span id=\"start\" class=\"ui-fragment\"></span>A</p>"));
}

/// `valid_page` 1, a link with a text and children, and 2, a link in a
/// link; a link of children alone shows them.
#[test]
fn a_link_holds_a_text_or_children_and_no_link() {
    let with = |fields: &str, child: String| {
        [
            ROOT.to_string(),
            link("root", "x", "a.html", fields),
            bodies(&["y"]),
            child,
        ]
        .concat()
    };
    let children = "    children = [y_body]\n";
    assert_eq!(
        shown(&with(children, text("y", "y", "B"))),
        "<a id=\"x\" href=\"a.html\"><p id=\"x.y\">B</p></a>"
    );
    let both = with(
        &format!("    text = root_runs\n{children}"),
        text("y", "y", "B") + &runs("root", "A"),
    );
    let (code, message) = refused(&both);
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("a Link holds runs or children, not both"),
        "{message}"
    );
    let nested = with(
        children,
        link("y", "y", "b.html", "    text = y_runs\n") + &runs("y", "Read"),
    );
    let (code, message) = refused(&nested);
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("a Link inside a link or a button"),
        "{message}"
    );
}

/// `valid_page` 6 and `eui_route_problem` 1, 4 and 5: a link goes to a
/// document of the site, never up a directory or to a script.
#[test]
fn a_link_goes_to_a_document_of_the_site() {
    let to = |href: &str| {
        [
            ROOT.to_string(),
            link("root", "open", href, "    text = root_runs\n"),
            runs("root", "Read"),
        ]
        .concat()
    };
    assert_eq!(
        shown(&to("a.html")),
        "<a id=\"open\" href=\"a.html\">Read</a>"
    );
    for href in ["../a.html", "javascript:go()", "javascript:void(0)"] {
        let (code, message) = refused(&to(href));
        assert_eq!(code, "ui-web-invalid", "{href}: {message}");
        assert!(message.contains(&format!("`{href}`")), "{href}: {message}");
        assert!(message.contains("localPageLink"), "{href}: {message}");
    }
}

/// `eui_route_problem` 2 and 3, a chapter without a page and one mapped to
/// another page: the page has no table of routes that could disagree with
/// an address, so a destination by route is refused.
#[test]
fn a_destination_by_route_is_refused() {
    let unit = [
        ROOT.to_string(),
        element(
            "root",
            "open",
            "Link",
            "    text = root_runs\n    semantics = root_role\n    destination = to\n",
        ),
        runs("root", "Read"),
        "\nroot_role : Semantics {\n    role = Link\n}\n\nto : Destination {\n    route = chapter\n    argument = id\n}\n\nchapter : Route {\n    name = \"chapter\"\n}\n\nid : Binding {\n    expression = \"offer\"\n    dependencies = [\"offer\"]\n}\n".to_string(),
    ]
    .concat();
    let (code, message) = refused(&unit);
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(message.contains("the page has no route table"), "{message}");
}

/// `valid_page` 3 and 4, a named layout, and 8, one the page does not
/// declare. The IR takes an element's layout by its name; the writer
/// computes none yet and refuses it by name (D39), so nothing is dropped.
#[test]
fn a_layout_is_one_the_model_declares() {
    let unit = |declared: &str| {
        [
            ROOT.to_string(),
            element("root", "start", "Row", "    layout = pair\n"),
            format!("\n{declared} : Layout {{\n}}\n"),
        ]
        .concat()
    };
    let (code, message) = refused(&unit("pair"));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(message.contains("a layout request"), "{message}");
    let errors = checked(&unit("other")).expect_err("an unknown layout");
    assert!(errors.iter().all(|e| e.contains("`pair`")), "{errors:#?}");
}

/// `valid_page` 7, a slot the page does not have, and 9, an unknown kind.
#[test]
fn a_slot_and_a_kind_are_declared_ones() {
    let slot = "body : Body {\n    form = SlotRef\n    slot = one\n}\n\none : SlotRef {\n    name = \"unknown\"\n}\n";
    let (code, message) = refused(slot);
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(message.contains("declares no slot `unknown`"), "{message}");
    let kind = [ROOT.to_string(), element("root", "one", "Unknown", "")].concat();
    let errors = checked(&kind).expect_err("an unknown kind");
    assert!(errors.iter().all(|e| e.contains("Unknown")), "{errors:#?}");
}

/// `eui_borrow` 1: a button whose availability is not known to be given is
/// disabled, and the message beside it shows.
#[test]
fn a_button_is_disabled_unless_it_is_available() {
    let unit = [
        ROOT.to_string(),
        element(
            "root",
            "offer",
            "Column",
            "    children = [borrow_body, status_body]\n",
        ),
        bodies(&["borrow", "status"]),
        element(
            "borrow",
            "borrow",
            "Button",
            "    semantics = borrow_role\n    enabled = available\n    children = [label_body]\n",
        ),
        "\nborrow_role : Semantics {\n    role = Button\n}\n\navailable : Binding {\n    expression = \"offer == \\\"available\\\"\"\n    dependencies = [\"offer\"]\n}\n\nlabel_body : Body {\n    form = TextRuns\n    runs = label_runs\n}\n".to_string(),
        runs("label", "Borrow"),
        text("status", "status", "Refresh"),
    ]
    .concat();
    let status = "<p id=\"offer.status\">Refresh</p></div>";
    assert_eq!(
        shown(&unit),
        format!(
            "<div id=\"offer\" class=\"Column\"><button id=\"offer.borrow\" type=\"button\" disabled>Borrow</button>{status}"
        )
    );
    // The entry takes the default of its parameter: the model gives it here
    // the other state.
    let mut given = model(&unit);
    let offer = given
        .instances
        .iter_mut()
        .find(|i| i.name == "rules::offer")
        .expect("the parameter");
    offer.values.retain(|a| a.field != "default");
    offer.values.push(spec_model::Assignment {
        field: "default".into(),
        value: spec_model::Value::Text {
            value: "available".into(),
        },
    });
    let files = ui_web::render(&given).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let page = files
        .iter()
        .find(|f| f.path() == "index.html")
        .and_then(|f| f.text())
        .expect("the page");
    assert!(
        page.contains("<button id=\"offer.borrow\" type=\"button\">Borrow</button>"),
        "{page}"
    );
}
