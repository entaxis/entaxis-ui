//! A drawing that a script of the project makes, in a frame of its own
//! (records/console-design.md D236): the page counter.html of
//! writers/fixtures/jsx/counter, held byte for byte to
//! tests/golden/stage-page/counter.html (`UI_WEB_BLESS=1` writes it anew).
//!
//! The page holds the limits of the frame as text: its sandbox, its policy with
//! the hash of the loader, and the page's own policy. What a script can reach
//! behind them is tests/browser/stage.spec.mjs. Every refusal names what the
//! page has to say or to leave out.

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_protocol::v4::WriterRequest;
use spec_protocol::{BinaryFile, WriterAnswer};
use ui_web::v4;

const MODEL: &str = "writers/fixtures/jsx/levels/model.spec";
const PAGE: &str = "writers/fixtures/jsx/counter/page.spec";
const DRAWING: &str = "writers/fixtures/jsx/counter/drawing.spec";
const SCRIPT: &str = "writers/fixtures/jsx/counter/counter.js";
const SCREEN: &str = "writers/fixtures/counter/Counter.spec";
const GOLDEN: &str = "writers/ui-web/tests/golden/stage-page/counter.html";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The answer over the unit, each text through `edit` (name, text), its script
/// of the bytes `script` and with the writer's options `options`.
fn answer_with(
    edit: &dyn Fn(&str, String) -> String,
    script: Option<Vec<u8>>,
    options: &[(&str, &str)],
) -> WriterAnswer {
    answer_over(edit, script, options, json!({}))
}

/// [`answer_with`] over the instances `state`, as `spec build` evaluates them.
fn answer_over(
    edit: &dyn Fn(&str, String) -> String,
    script: Option<Vec<u8>>,
    options: &[(&str, &str)],
    state: Json,
) -> WriterAnswer {
    let mut names: Vec<String> = [MODEL, PAGE, DRAWING].map(String::from).to_vec();
    for dir in [
        ".model",
        "writers/fixtures/kit-03",
        "writers/fixtures/counter",
    ] {
        let entries = std::fs::read_dir(root().join(dir)).unwrap_or_else(|e| panic!("{dir}: {e}"));
        for entry in entries {
            let file = entry.expect("an entry").file_name();
            let file = file.to_str().expect("UTF-8");
            if !file.starts_with('.') && file.ends_with(".spec") {
                names.push(format!("{dir}/{file}"));
            }
        }
    }
    names.sort();
    // The checker resolves a resource against the directory of its source.
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| {
            let file = root().join(&name);
            let text = std::fs::read_to_string(&file).expect("a unit");
            SourceFile {
                text: edit(&name, text),
                name: file.display().to_string(),
            }
        })
        .collect();
    let checked = check_sources(&sources);
    let errors = checked.diagnostics.iter().filter(|d| d.is_error());
    let errors: Vec<_> = errors.collect();
    assert!(errors.is_empty(), "{errors:#?}");
    let model = checked.systems.expect("a model of spec 0.3");
    let mut request = WriterRequest::new("ui-web", model);
    request.state = serde_json::from_value(state).expect("the state of a request");
    request.resources = script
        .map(|bytes| BinaryFile {
            path: "counter.js".into(),
            bytes,
        })
        .into_iter()
        .collect();
    request.options = options
        .iter()
        .map(|(k, v)| (k.to_string(), v.to_string()))
        .collect();
    v4::write(&request)
}

fn script() -> Vec<u8> {
    std::fs::read(root().join(SCRIPT)).expect("the script")
}

fn page(answer: &WriterAnswer) -> &str {
    assert!(answer.diagnostics.is_empty(), "{:#?}", answer.diagnostics);
    let page = answer.files.iter().find(|f| f.path() == "counter.html");
    page.expect("the page").text().expect("a text file")
}

/// An edit that puts `to` in place of the one `from` of the file `file`.
fn put<'a>(file: &'a str, from: &'a str, to: &'a str) -> impl Fn(&str, String) -> String + 'a {
    move |name, text| {
        if name != file {
            return text;
        }
        assert_eq!(text.matches(from).count(), 1, "{from}");
        text.replace(from, to)
    }
}

/// The one refusal of an answer that writes no file.
fn refused(answer: &WriterAnswer) -> String {
    assert!(answer.files.is_empty(), "a refused page writes no file");
    let [one] = &answer.diagnostics[..] else {
        panic!("one refusal, not {:#?}", answer.diagnostics);
    };
    format!("{}: {}", one.code, one.message)
}

/// The text of an attribute value, as a browser decodes it.
fn decoded(text: &str) -> String {
    text.replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", "\"")
        .replace("&#39;", "'")
        .replace("&amp;", "&")
}

/// The text of the page's one frame.
fn frame(page: &str) -> String {
    assert_eq!(page.matches("<iframe").count(), 1);
    let (_, rest) = page.split_once(" srcdoc=\"").expect("the frame");
    decoded(rest.split_once('"').expect("its end").0)
}

/// What the loader of the frame `frame` gives the script.
fn given(frame: &str) -> Json {
    let (_, rest) = frame.split_once("id=\"given\">").expect("the value");
    serde_json::from_str(rest.split_once("</script>").expect("its end").0).expect("JSON")
}

#[test]
fn a_page_holds_a_drawing_in_a_frame_that_reaches_nothing() {
    let answer = answer_with(&|_, text| text, Some(script()), &[]);
    let page = page(&answer);
    let golden = root().join(GOLDEN);
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(golden.parent().expect("a directory")).expect("a directory");
        std::fs::write(&golden, page).expect("the golden page");
    }
    let (head, _) = page.split_once("</head>").expect("a head");
    assert!(head.contains(
        "<meta charset=\"utf-8\">\n<meta http-equiv=\"Content-Security-Policy\" \
         content=\"frame-src 'none'\">"
    ));
    let (_, tag) = page.split_once("<iframe").expect("the frame");
    let (tag, _) = tag.split_once('>').expect("its end");
    for limit in [
        " sandbox=\"allow-scripts\"",
        " allow=\"\"",
        " referrerpolicy=\"no-referrer\"",
        " title=\"The kettles beside each other\"",
    ] {
        assert!(tag.contains(limit), "{limit}");
    }
    let frame = frame(page);
    let policy = "<head><meta charset=\"utf-8\"><meta http-equiv=\"Content-Security-Policy\" \
                  content=\"default-src 'none'; script-src 'sha256-";
    assert!(frame.contains(policy), "{}", &frame[..300]);
    assert!(frame.contains("='; worker-src blob:\">"));
    assert!(frame.contains("<meta name=\"color-scheme\" content=\"dark light\">"));
    assert_eq!(frame.matches("<script").count(), 2);
    // The script gets the values the page shows, and the page the entries.
    let given = given(&frame);
    assert_eq!(given["script"], String::from_utf8(script()).expect("UTF-8"));
    assert_eq!(given["value"][1]["key"], "travel");
    let volume = &given["value"][1]["parameters"][0];
    assert_eq!(volume["value"]["value"], "0.0005");
    assert_eq!(given["value"][1]["variant"], "travel");
    assert_eq!(given["value"][0]["variant"], Json::Null);
    let (_, live) = page.split_once("id=\"ui-live\">").expect("the program");
    let live: Json = serde_json::from_str(live.split_once("</script>").expect("its end").0)
        .expect("the program is JSON");
    assert_eq!(
        live["bindings"],
        json!([{ "stage": { "entries": {
            "kettle": "counter.list.kettle.panel",
            "travel": "counter.list.travel.panel",
            "office": "counter.list.office.panel",
        } } }])
    );
    let expected = std::fs::read_to_string(&golden).expect("the golden page");
    assert!(page == expected, "the page differs from {GOLDEN}");
}

/// A record the drawing gets stands in the page whole, also a field that no
/// element of the page shows.
#[test]
fn a_page_holds_every_field_of_what_its_drawing_gets() {
    let answer = answer_with(&|_, text| text, Some(script()), &[]);
    let page = page(&answer);
    let frame = frame(page);
    let field = "takes-its-power";
    assert_eq!(given(&frame)["value"][1]["scenarios"], json!([field]));
    let (before, rest) = page.split_once(" srcdoc=\"").expect("the frame");
    let (_, after) = rest.split_once('"').expect("its end");
    assert!(!before.contains(field) && !after.contains(field));
}

/// A system whose one param holds a number of each kind.
const SPOTS: &str = "
struct Spot { x: Number, y: Number, turn: Int, share: decimal }

system Spots {
    params { first: Spot = {x: 1, y: 1, turn: 1, share: 1}; }
}

instance spots { system: Spots; }
";

/// The page's argument of the instance [`SPOTS`].
const SPOTS_GIVEN: &str = "
Argument counterPage_spots {
    parameter: \"spots\";
    form: ui::ArgumentForm.Record;
    record: \"counter::spots\";
}
";

/// The answer over the page whose drawing gets the point of [`SPOTS`] and
/// whose heading is the value of `shown`.
fn spotted(shown: &str) -> WriterAnswer {
    let field = |name: &str, value: Json| json!({ "field": name, "value": value });
    let spot = json!({ "kind": "record", "type": "counter::Spot", "fields": [
        field("x", json!({ "kind": "number", "value": -0.5 })),
        field("y", json!({ "kind": "number", "value": 0.5 })),
        field("turn", json!({ "kind": "int", "value": -1 })),
        field("share", json!({ "kind": "decimal", "value": "-0.50" })),
    ] });
    let state = json!({ "counter::spots": {
        "params": { "first": spot }, "state": {}, "lets": {},
    } });
    let one = |text: String, from: &str, to: &str| {
        assert_eq!(text.matches(from).count(), 1, "{from}");
        text.replace(from, to)
    };
    let edit = |name: &str, text: String| match name {
        DRAWING => text + SPOTS,
        PAGE => {
            let (from, to) = (
                "[counterPage_kettles]",
                "[counterPage_kettles, counterPage_spots]",
            );
            one(text, from, to) + SPOTS_GIVEN
        }
        SCREEN => {
            let text = one(
                text,
                "[counter_p_kettles]",
                "[counter_p_kettles, counter_p_spots]",
            );
            let text = one(
                text,
                "Binding counter_n2_value {\n    expression: \"kettles\";\n    dependencies: [\"kettles\"];",
                "Binding counter_n2_value {\n    expression: \"spots.first\";\n    dependencies: [\"spots.first\"];",
            );
            let text = one(
                text,
                "    form: ui::RunForm.Literal;\n    literal: \"Three kettles on a counter\";",
                "    form: ui::RunForm.Binding;\n    binding: counter_n1_r0_v;",
            );
            text + "\nParameter counter_p_spots { name: \"spots\"; valueType: \"counter::Spots\"; }\n"
                + &format!("\nBinding counter_n1_r0_v {{ expression: \"{shown}\"; }}\n")
        }
        _ => text,
    };
    answer_over(&edit, Some(script()), &[], state)
}

/// A number with a fraction and a number below 0 reach a drawing as the
/// numbers they are, stand on the page as the language writes them and are
/// compared as it compares them (records/console-design.md D243).
#[test]
fn a_number_below_0_or_with_a_fraction_reaches_the_page_and_its_drawing() {
    for (expression, shown) in [
        ("spots.first.x", "-0.5"),
        ("spots.first.y", "0.5"),
        ("spots.first.turn", "-1"),
        ("spots.first.share", "-0.50"),
        ("spots.first.x < 0", "true"),
        ("spots.first.turn < spots.first.x", "true"),
        ("spots.first.y <= spots.first.x", "false"),
        ("spots.first.turn == 1", "false"),
        ("spots.first.share < 0.5", "true"),
    ] {
        let answer = spotted(expression);
        let page = page(&answer);
        let title = format!("id=\"counter.title\" class=\"kit-heading\">{shown}<");
        assert!(page.contains(&title), "{expression}: {title}");
        let given = given(&frame(page));
        assert_eq!(
            given["value"],
            json!({ "x": -0.5, "y": 0.5, "turn": -1, "share": -0.5 })
        );
    }
    let refusal = refused(&spotted("spots.first.x < 0.5"));
    let why = "`spots.first.x` is a Number and `0.5` a Decimal: `<` orders two numbers, two \
               decimals or two durations";
    assert!(refusal.contains(why), "{refusal}");
}

/// No text of the script or the page ends an element of the frame: the frame
/// gives each back as it was written.
#[test]
fn a_text_with_markup_reaches_the_script_as_it_is() {
    let text = "// </script><script>x</script> &quot; &lt;/script&gt; <!-- \u{2028}\n";
    let answer = answer_with(
        &put(PAGE, "    key: \"travel\";", "    key: \"</script>&lt;\";"),
        Some(text.as_bytes().to_vec()),
        &[],
    );
    let frame = frame(page(&answer));
    assert_eq!(frame.matches("<script").count(), 2);
    assert_eq!(frame.matches("</script").count(), 2);
    let given = given(&frame);
    assert_eq!(given["script"], text);
    assert_eq!(given["value"][1]["key"], "</script>&lt;");
}

/// A page without a request is a report, also with a drawing.
#[test]
fn a_single_file_holds_its_drawing() {
    let answer = answer_with(
        &|_, text| text,
        Some(script()),
        &[("output", "single-file")],
    );
    assert_eq!(answer.files.len(), 1);
    let page = page(&answer);
    assert!(page.contains("content=\"frame-src 'none'\""));
    assert_eq!(
        given(&frame(page))["script"],
        String::from_utf8(script()).expect("UTF-8")
    );
}

#[test]
fn a_script_that_is_no_text_of_the_build_is_refused() {
    let same = |_: &str, text: String| text;
    for (edit, script, why) in [
        (
            None,
            None,
            "the resource `counter::drawing` (`counter.js`) has no bytes in the writer's request",
        ),
        (
            None,
            Some(vec![0xff, 0xfe, 0x00]),
            "the resource `counter::drawing` (`counter.js`): no UTF-8 text",
        ),
        (
            None,
            Some(vec![b' '; 1024 * 1024 + 1]),
            "the resource `counter::drawing` (`counter.js`): 1048577 bytes, above 1048576",
        ),
        (
            Some(put(DRAWING, "\"text/javascript\"", "\"text/css\"")),
            Some(script()),
            "the resource `counter::drawing` (`counter.js`, text/css) is no script",
        ),
        (
            Some(put(
                DRAWING,
                "    media: \"text/javascript\";",
                "    placement: Placement.Host;",
            )),
            Some(script()),
            "the resource `counter::drawing` is of placement Host",
        ),
    ] {
        let answer = match &edit {
            Some(edit) => answer_with(edit, script, &[]),
            None => answer_with(&same, script, &[]),
        };
        let refusal = refused(&answer);
        assert!(refusal.contains(why), "{refusal}");
    }
}

/// The request `counter::ask` and a Query of it, which shows `body`.
fn asked(body: &str) -> String {
    format!(
        r#"
HttpRoutePlan askRoute {{ name: "names"; method: "GET"; path: "api/names"; }}

HttpUse ask {{
    name: "names";
    query: true;
    opening: false;
    route: askRoute;
    answer: "List<ui::Quantity>";
}}

Body asked {{ form: ui::BodyForm.Query; query: asked_query; }}

Query asked_query {{ source: ask; as: "names"; body: {body}; }}

Body asked_shown {{ form: ui::BodyForm.Call; call: asked_call; }}

Call asked_call {{
    component: ui::kit::kitHeading;
    arguments: [asked_id];
    slots: [counter_n1_children];
}}

Argument asked_id {{
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "asked";
}}
"#
    )
}

/// The script is not trusted, so its page asks no service, and the page sends
/// it nothing that it learns after the start.
#[test]
fn a_drawing_beside_a_request_is_refused() {
    let content = "[counter_n1, counter_n2, counter_n3]";
    for (with, body, why) in [
        (
            "[counter_n1, counter_n2, counter_n3, asked]",
            "asked_shown",
            "the page `counter.html` holds a Stage and the request names",
        ),
        (
            "[counter_n1, asked, counter_n3]",
            "counter_n2",
            "a Stage in a part of the page that is known at run time alone",
        ),
    ] {
        let placed = put(SCREEN, content, with);
        let answer = answer_with(
            &|name, text| {
                let text = placed(name, text);
                if name == SCREEN {
                    text + &asked(body)
                } else {
                    text
                }
            },
            Some(script()),
            &[],
        );
        let refusal = refused(&answer);
        assert!(refusal.contains(why), "{refusal}");
    }
}

/// What a reader can choose in a drawing stands on the page.
#[test]
fn an_entry_without_an_element_of_the_page_is_refused() {
    for (from, to, why) in [
        (
            "\"counter.list\"",
            "\"counter.shelf\"",
            "no element of the page has the ID `counter.shelf` (`within`)",
        ),
        (
            "\"counter.list\"",
            "\"counter\"",
            "the drawing offers `kettle`, and the page has no element for it in `counter`",
        ),
    ] {
        let answer = answer_with(&put(SCREEN, from, to), Some(script()), &[]);
        let refusal = refused(&answer);
        assert!(refusal.contains(why), "{refusal}");
    }
}

/// The page says in words what the drawing shows, and names it and its button.
#[test]
fn a_drawing_without_its_words_is_refused() {
    for (from, why) in [
        (
            "\"The kettles beside each other\"",
            "a Stage needs its name (`label`)",
        ),
        (
            "\"The kettles stand beside each other, each as large as what it holds. Choose one in the \
             drawing, or read their values below.\"",
            "a Stage needs the text that says what its drawing shows (`about`)",
        ),
        (
            "\"Stop the drawing\"",
            "a Stage needs the words of the button that ends its script (`stop`)",
        ),
    ] {
        let answer = answer_with(&put(SCREEN, from, "\" \""), Some(script()), &[]);
        let refusal = refused(&answer);
        assert!(refusal.contains(why), "{refusal}");
    }
}
