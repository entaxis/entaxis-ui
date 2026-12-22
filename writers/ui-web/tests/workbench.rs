//! The synthetic workbench screen (records/console-design.md D140), a
//! workbench as entaxis-studio shows one: writers/fixtures/jsx/workbench/
//! Workbench.jsx as the reader writes it (writers/fixtures/workbench), the
//! kit's units, its transport and its page, built with the service of
//! writers/fixtures/console-kinds as the model's, rendered to
//! tests/golden/workbench-page/workbench.html (`UI_WEB_BLESS=1` writes it
//! anew) and to build/writers/ui-web/workbench-page/ for review and the
//! browser test. A count of a list known when the page is built is folded
//! into the page's HTML; a count of live data is the expression `count` of
//! the live program, which the runtime evaluates (D140). A comparison of
//! values known when the page is built is folded into the tone its mapping
//! gives; a live one is the ordering of the live program, whose Boolean the
//! mapping maps (D141). Undo and Redo are the kit's Form called with the
//! scope and the action it binds, each with a secondary SubmitButton (D142).
//! A disclosure's availability is the state `data-available` of its
//! details, written when it is known when the page is built and a Boolean
//! attribute of the live program when it comes from the data (D173).

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

const SERVICE: &str = "writers/fixtures/console-kinds/kinds.spec";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The `.spec` files of `dir`, sorted, as `dir/<name>`.
fn spec_files(dir: &str) -> Vec<String> {
    let mut names: Vec<String> = std::fs::read_dir(root().join(dir))
        .unwrap_or_else(|e| panic!("{dir}: {e}"))
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n.ends_with(".spec") && n != ".spec")
        .map(|n| format!("{dir}/{n}"))
        .collect();
    names.sort();
    names
}

/// The checked model of `writers/fixtures/model-01/`, the read screen, its page and transport,
/// the kit's units and the service, each text through `edit`.
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/workbench"));
    names.extend(spec_files("writers/fixtures/jsx/workbench"));
    names.extend(spec_files("writers/fixtures/kit"));
    names.push(SERVICE.into());
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: edit(&name, text(&name)),
            name,
        })
        .collect();
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {}", d.code, d.message))
        .collect();
    assert_eq!(errors, Vec::<String>::new());
    checked.model.expect("a model")
}

/// The page's build on the route table of the synthetic service's build
/// (records/console-design.md D160).
fn on_kinds() -> ui_web::Options {
    ui_web::Options {
        routes: Some(common::table(
            &["writers/fixtures/console-kinds/routes/build.spec"],
            "kinds",
            &[],
        )),
        ..ui_web::Options::default()
    }
}

fn render(edit: &dyn Fn(&str, String) -> String) -> Result<Vec<WrittenFile>, ui_web::Refusal> {
    ui_web::render_with(&model(edit), &on_kinds())
}

fn rendered() -> Vec<WrittenFile> {
    render(&|_, t| t).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn page(files: &[WrittenFile]) -> &str {
    files
        .iter()
        .find(|f| f.path() == "workbench.html")
        .expect("workbench.html")
        .text()
        .expect("a text file")
}

fn live(html: &str) -> serde_json::Value {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let at = html.find(open).expect("the live program") + open.len();
    let end = at + html[at..].find("</script>").expect("its end");
    serde_json::from_str(&html[at..end]).expect("JSON")
}

/// Every expression of the live program whose operator is `op`.
fn operations<'v>(v: &'v serde_json::Value, op: &str, out: &mut Vec<&'v serde_json::Value>) {
    match v {
        serde_json::Value::Object(map) => {
            if let Some(e) = map.get(op) {
                out.push(e);
            }
            for e in map.values() {
                operations(e, op, out);
            }
        }
        serde_json::Value::Array(items) => {
            for e in items {
                operations(e, op, out);
            }
        }
        _ => {}
    }
}

#[test]
fn the_workbench_page_is_its_golden_page() {
    let files = rendered();
    let out = root().join("build/writers/ui-web/workbench-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/workbench-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("workbench.html"), page(&files)).expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("workbench.html"))
        .unwrap_or_else(|e| panic!("golden workbench.html: {e}"));
    assert!(
        page(&files) == expected,
        "workbench.html differs from tests/golden/workbench-page; see \
         build/writers/ui-web/workbench-page"
    );
    // The browser test serves the console's app.css beside this page.
    let css = files
        .iter()
        .find(|f| f.path() == "app.css")
        .expect("app.css")
        .text()
        .expect("a text file");
    assert!(css == text("writers/ui-web/tests/golden/console-kinds/app.css"));
}

/// The number of the service's types is known when the page is built: the
/// page shows it without script, and the live program counts nothing of
/// the service view. The service serves the two types its route table
/// names (records/console-design.md D160).
#[test]
fn a_count_known_when_built_is_folded() {
    let files = rendered();
    let html = page(&files);
    assert!(
        html.contains(
            "<p id=\"workbench.model.types\" class=\"kit-badge\" data-tone=\"info\">2 types</p>"
        ),
        "{html}"
    );
    let program = live(html);
    let mut counts = Vec::new();
    operations(&program, "count", &mut counts);
    assert!(
        counts.iter().all(|c| !c.to_string().contains("types")),
        "{program}"
    );
}

/// A count of live data is the expression `count` of its path in the live
/// program: the diagnostics' lists and map, and the scenarios.
#[test]
fn a_count_of_live_data_is_the_runtime_s() {
    let files = rendered();
    let program = live(page(&files));
    let mut counts = Vec::new();
    operations(&program, "count", &mut counts);
    let mut fields: Vec<String> = counts
        .iter()
        .map(|c| {
            let path = c["p"].as_array().expect("a path");
            path[1..]
                .iter()
                .map(|s| s.as_str().expect("a field"))
                .collect::<Vec<_>>()
                .join(".")
        })
        .collect();
    fields.sort();
    // The chips count each list twice: in their text and in their tone.
    fields.dedup();
    assert_eq!(
        fields,
        ["data", "data.errors", "data.obligations", "data.warnings"]
    );
}

/// Every comparison of values known when the page is built is folded into
/// the tone its mapping gives: the service serves 2 types, Ticket and Note,
/// the targets of its route table (records/console-design.md D160), and the
/// types' badge is `info` where the comparison holds and `warn` where it
/// does not.
#[test]
fn a_comparison_known_when_built_is_folded_into_its_tone() {
    for (comparison, tone) in [
        ("count(service.types) > 0", "info"),
        ("count(service.types) > 2", "warn"),
        ("count(service.types) >= 2", "info"),
        ("count(service.types) < 2", "warn"),
        ("count(service.types) <= 2", "info"),
        ("count(service.types) == 2", "info"),
        ("count(service.types) != 2", "warn"),
        ("3 < 2", "warn"),
    ] {
        let edit = |n: &str, t: String| {
            if n.ends_with("Workbench.spec") {
                t.replacen(
                    "expression = \"count(service.types) > 0\"",
                    &format!("expression = \"{}\"", comparison.replace('"', "\\\"")),
                    1,
                )
            } else {
                t
            }
        };
        let files = render(&edit).unwrap_or_else(|r| panic!("{comparison}: {}", r.message));
        let html = page(&files);
        assert!(
            html.contains(&format!(
                "<p id=\"workbench.model.types\" class=\"kit-badge\" data-tone=\"{tone}\">2 types</p>"
            )),
            "{comparison}: {html}"
        );
    }
}

/// A comparison of live data is the runtime's: each chip's tone binding
/// holds the ordering of the count and a natural, and the mapping of its
/// Boolean, an unknown one taking the default. The others are the share of
/// obligations decided (D148), a scenario's status chip (D143) and its
/// time (D148).
#[test]
fn a_live_comparison_carries_its_ordering_and_the_mapping_of_its_boolean() {
    let files = rendered();
    let program = live(page(&files));
    let tones: Vec<&serde_json::Value> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter_map(|b| b.get("tone"))
        .collect();
    assert_eq!(tones.len(), 6, "{program}");
    let field = |path: &serde_json::Value| path["count"]["p"][2].as_str().map(String::from);
    for (tone, (op, of, n, yes)) in tones.iter().zip([
        ("gt", "errors", "0", "error"),
        ("gt", "warnings", "0", "warn"),
        ("ge", "obligations", "1", "warn"),
    ]) {
        let test = &tone["of"][0]["x"][op];
        assert_eq!(field(&test[0]).as_deref(), Some(of), "{tone}");
        assert_eq!(test[1], serde_json::json!({ "n": n }), "{tone}");
        assert_eq!(
            tone["cases"],
            serde_json::json!({ "true": yes, "false": "ok" }),
            "{tone}"
        );
        assert_eq!(tone["default"], "neutral");
    }
}

/// A decimal and a duration literal (D148): a live comparison with one names
/// the kind it compares, `of`, the literal its canonical numeral or its
/// milliseconds; the share of obligations decided is a Value beside the
/// decimal `0.75`, and a scenario's time a Value beside `1.5s`, written
/// `1500ms`.
#[test]
fn a_live_comparison_with_a_decimal_or_a_duration_names_its_kind() {
    let files = rendered();
    let program = live(page(&files));
    let bindings = program["bindings"].as_array().expect("the bindings");
    let row = bindings
        .iter()
        .find_map(|b| b.get("each").and(b["as"].as_str()))
        .expect("the live rows");
    let query = bindings
        .iter()
        .find_map(|b| {
            (b["query"] == "diagnostics")
                .then(|| b["as"].as_str())
                .flatten()
        })
        .expect("the diagnostics' scope");
    let tests: Vec<&serde_json::Value> = bindings
        .iter()
        .filter_map(|b| b.get("tone"))
        .map(|t| &t["of"][0]["x"])
        .filter(|x| x.get("of").is_some())
        .collect();
    assert_eq!(
        tests,
        [
            &serde_json::json!({
                "ge": [{ "p": [query, "data", "decided"] }, { "dec": "0.75" }],
                "of": "decimal",
            }),
            &serde_json::json!({
                "gt": [{ "p": [row, "took"] }, { "dur": "1500" }],
                "of": "duration",
            }),
        ]
    );
    // The writer has no text of a value of its own: the chips show the
    // data's, the decided share as "<numeral> decided".
    let decided = bindings
        .iter()
        .find(|b| b["t"].get(1) == Some(&serde_json::json!(" decided")))
        .expect("the decided share's text");
    assert_eq!(
        decided["t"][0],
        serde_json::json!({ "x": { "p": [query, "data", "decided"] } })
    );
}

/// A comparison of a decimal or a duration known when the page is built is
/// folded into the tone; one of a decimal or a duration with a value of
/// another kind is refused by name, as an ordering of two kinds that are
/// not one kind of number is, and a literal spec 0.1 does not write.
#[test]
fn a_decimal_or_a_duration_compares_like_with_like_or_is_refused() {
    let at = |comparison: &'static str| {
        move |n: &str, t: String| {
            if n.ends_with("Workbench.spec") {
                t.replacen(
                    "expression = \"count(service.types) > 0\"",
                    &format!("expression = \"{comparison}\""),
                    1,
                )
            } else {
                t
            }
        }
    };
    for (comparison, tone) in [
        ("0.8 >= 0.75", "info"),
        ("0.5 >= 0.75", "warn"),
        ("1.0 == 1.0", "info"),
        ("1500ms < 90000ms", "info"),
        ("2m == 120000ms", "info"),
        ("1h <= 59m", "warn"),
    ] {
        let files =
            render(&at(comparison)).unwrap_or_else(|r| panic!("{comparison}: {}", r.message));
        let html = page(&files);
        assert!(
            html.contains(&format!(
                "<p id=\"workbench.model.types\" class=\"kit-badge\" data-tone=\"{tone}\">2 types</p>"
            )),
            "{comparison}: {html}"
        );
    }
    for (comparison, code, why) in [
        (
            "count(service.types) > 0.5",
            "ui-web-invalid",
            "`count(service.types)` is a Natural and `0.5` a Decimal: `>` orders two naturals, \
             two decimals or two durations",
        ),
        (
            "count(service.types) == 1500ms",
            "ui-web-invalid",
            "`count(service.types)` is a Natural and `1500ms` a Duration: `==` compares a \
             decimal with a decimal and a duration with a duration",
        ),
        (
            "0.5 < 1500ms",
            "ui-web-invalid",
            "`0.5` is a Decimal and `1500ms` a Duration",
        ),
        (
            "count(service.types) > 1.5s",
            "ui-web-unsupported",
            "only natural, decimal and duration literals are evaluated, not `1.5s`",
        ),
    ] {
        let r = match render(&at(comparison)) {
            Ok(_) => panic!("{comparison}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, code, "{comparison}: {}", r.message);
        assert!(r.message.contains(why), "{comparison}: {}", r.message);
    }
}

/// Undo and Redo are the kit's Form, which the screen calls with its scope
/// and its action: each a `form` named by its label, its submit button a
/// secondary one, and in the live program its scope and the use it submits.
#[test]
fn a_form_call_binds_its_scope_and_its_action_and_its_button_is_secondary() {
    let files = rendered();
    let html = page(&files);
    for (id, label) in [("undo", "Undo"), ("redo", "Redo")] {
        let form = format!(
            "<form id=\"workbench.model.history.{id}\" aria-label=\"{label}\" \
             class=\"Column kit-form\" data-ui="
        );
        assert!(html.contains(&form), "{form}: {html}");
        let button = format!(
            "<button id=\"workbench.model.history.{id}.go\" class=\"kit-submit\" \
             data-emphasis=\"secondary\" type=\"submit\">{label}</button>"
        );
        assert!(html.contains(&button), "{button}: {html}");
    }
    let program = live(html);
    let mut submits = Vec::new();
    operations(&program, "submit", &mut submits);
    let uses: Vec<&str> = submits
        .iter()
        .map(|s| s["use"].as_str().expect("a use"))
        .collect();
    assert_eq!(
        uses,
        ["undo", "redo", "seed", "run", "plan", "fire"],
        "{program}"
    );
    for s in submits {
        assert_eq!(s["exclusive"], true, "{s}");
    }
    for (name, after) in [
        ("diagnostics", serde_json::json!(["undo", "redo"])),
        ("scenarios", serde_json::json!(["undo", "redo", "run"])),
    ] {
        assert_eq!(program["uses"][name]["after"], after, "{program}");
    }
}

/// A primary button has the look of its variant alone, as the console's
/// buttons have; an emphasis that is none of the three is refused by name.
#[test]
fn a_primary_button_writes_no_emphasis_and_another_is_refused_by_name() {
    let variant = |to: &'static str| {
        move |n: &str, t: String| {
            if n.ends_with("Workbench.spec") {
                t.replace("literal = \"secondary\"", &format!("literal = \"{to}\""))
            } else {
                t
            }
        }
    };
    let files = render(&variant("primary")).unwrap_or_else(|r| panic!("{}", r.message));
    assert!(
        page(&files).contains(
            "<button id=\"workbench.model.history.undo.go\" class=\"kit-submit\" \
             type=\"submit\">Undo</button>"
        ),
        "{}",
        page(&files)
    );
    let r = match render(&variant("loud")) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("the emphasis `loud`: a button's emphasis is primary, secondary or quiet"),
        "{}",
        r.message
    );
}

/// A call binds a form scope and Submit only on a component whose body is a
/// form: a Disclosure's is no form.
#[test]
fn a_form_call_of_no_form_is_refused_by_name() {
    let edit = |n: &str, t: String| {
        if n.ends_with("Workbench.spec") {
            t.replacen(
                "component = ui::kit::kitForm",
                "component = ui::kit::kitDisclosure",
                1,
            )
        } else {
            t
        }
    };
    let r = match render(&edit) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains(
            "a call of Disclosure binds a form scope and Submit on the root of its body, which is \
             no Form"
        ),
        "{}",
        r.message
    );
}

/// The scenarios are a DataTable (D143): its header cells hold their text,
/// and the template of its live row holds a data cell of text, one of a
/// chip and one of the kit's Form with a quiet SubmitButton, whose scope and
/// submission the row's clone binds.
#[test]
fn a_data_cell_holds_a_chip_and_a_form_and_a_header_cell_its_text() {
    let files = rendered();
    let html = page(&files);
    for (id, text) in [
        ("name", "Scenario"),
        ("status", "Status"),
        ("steps", "Steps"),
        ("took", "Time"),
        ("run", "Run"),
    ] {
        let th = format!("<th id=\"workbench.scenarios.head.{id}\" scope=\"col\">{text}</th>");
        assert!(html.contains(&th), "{th}: {html}");
    }
    let at = html.find("<tr data-ui=").expect("the row's template");
    let row = &html[at..at + html[at..].find("</tr>").expect("its end")];
    let cells: Vec<&str> = row.split("<td data-ui=").skip(1).collect();
    assert_eq!(cells.len(), 5, "{row}");
    assert!(cells[0].contains("><!--ui:"), "{row}");
    assert!(
        cells[1].contains("><p class=\"kit-badge\" data-ui="),
        "{row}"
    );
    assert!(
        cells[3].contains("><p class=\"kit-badge\" data-ui="),
        "{row}"
    );
    for part in [
        "><form class=\"Column kit-form\" data-ui=",
        "><button class=\"kit-submit\" data-emphasis=\"quiet\" type=\"submit\" data-ui=",
        ">Run</button></form></td>",
    ] {
        assert!(cells[4].contains(part), "{part}: {row}");
    }
    let program = live(html);
    let bindings = program["bindings"].as_array().expect("the bindings");
    let each = bindings
        .iter()
        .find(|b| b.get("each").is_some())
        .expect("the live rows");
    let row = each["as"].as_str().expect("the row's variable");
    assert_eq!(each["key"], serde_json::json!({ "p": [row, "name"] }));
    let chip = bindings
        .iter()
        .find_map(|b| b.get("tone").filter(|t| t["cases"].get("passed").is_some()))
        .expect("the status chip's tone");
    assert_eq!(
        chip,
        &serde_json::json!({
            "cases": { "passed": "ok", "failed": "error" },
            "default": "neutral",
            "of": [{ "x": { "p": [row, "status"] } }],
        })
    );
    let run = bindings
        .iter()
        .find_map(|b| b.get("submit").filter(|s| s["use"] == "run"))
        .expect("the run's submission");
    assert_eq!(
        run,
        &serde_json::json!({
            "args": { "scenario": { "p": [row, "name"] } },
            "exclusive": true,
            "use": "run",
        })
    );
}

/// Each row's Run form and its button are named by the row (D146): the
/// screen's message `runLabel`, "Run {name}", whose placeholder the row's
/// scenario fills, is the accessible name of both, a live attribute the
/// runtime fills for each clone of the row, while the button shows Run; a
/// SubmitButton given no label, such as Undo, is named by its text.
#[test]
fn each_row_names_its_run_form_and_button_by_its_scenario() {
    let files = rendered();
    let html = page(&files);
    let program = live(html);
    let bindings = program["bindings"].as_array().expect("the bindings");
    let row = bindings
        .iter()
        .find_map(|b| b.get("each").and(b["as"].as_str()))
        .expect("the live rows");
    let name = serde_json::json!(["Run ", { "x": { "p": [row, "name"] } }]);
    let named: Vec<&serde_json::Value> = bindings
        .iter()
        .filter(|b| b["a"].get("aria-label") == Some(&name))
        .collect();
    assert_eq!(named.len(), 2, "{bindings:?}");
    assert!(named.iter().any(|b| b.get("submit").is_some()), "the form");
    assert!(named.iter().all(|b| b["a"].get("id").is_some()));
    let at = html.find("<tr data-ui=").expect("the row's template");
    let template = &html[at..at + html[at..].find("</tr>").expect("its end")];
    assert!(template.contains(">Run</button></form></td>"), "{template}");
    assert!(!template.contains("aria-label=\"Run\""), "{template}");
    for id in ["undo", "redo"] {
        let button = format!(
            "<button id=\"workbench.model.history.{id}.go\" class=\"kit-submit\" \
             data-emphasis=\"secondary\" type=\"submit\">"
        );
        assert!(html.contains(&button), "{button}: {html}");
    }
}

/// A message whose placeholder the runtime fills is a text to show: a
/// binding that reads it as a value, here the anchor of the kit's Form, is
/// refused by name.
#[test]
fn a_message_filled_per_row_read_as_a_value_is_refused() {
    let edit = |n: &str, t: String| {
        if n.ends_with("kit/Form.spec") {
            t.replace(
                "kitForm_n0_id : Binding {\n    expression = \"id\"\n    dependencies = [\"id\"]",
                "kitForm_n0_id : Binding {\n    expression = \"label\"\n    dependencies = \
                 [\"label\"]",
            )
        } else {
            t
        }
    };
    let r = match render(&edit) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains(
            "`label` holds a message whose placeholders are filled at run time: it stands alone \
             as a text run, an accessible name or an argument of a call"
        ),
        "{}",
        r.message
    );
}

/// The plan is a form of spec-model/2 (D150): each Choice names its closed
/// set, `data-closed-set` on its fieldset, the priority's in the page and
/// the level's and the rate's key in the templates of a list's and a map's
/// entry, so the runtime's member carries it; the plan's use names its
/// model, and a Choice given none writes none.
#[test]
fn a_choice_names_its_closed_set_on_its_fieldset() {
    let files = rendered();
    let html = page(&files);
    let set = "data-closed-set=\"WorkbenchPriority\"";
    assert_eq!(html.matches(set).count(), 3, "{html}");
    assert!(
        html.contains(&format!(
            "<fieldset id=\"workbench.plan.priority\" class=\"Column ui-choice kit-choice\" \
             {set} data-value=\"member\" name=\"priority\">"
        )),
        "{html}"
    );
    for name in ["item", "key"] {
        let fieldset = format!("{set} data-value=\"member\" name=\"{name}\" data-ui=");
        assert!(html.contains(&fieldset), "{fieldset}: {html}");
    }
    let program = live(html);
    assert_eq!(program["uses"]["plan"]["values"], "spec-model/2");
    let console = render(&|n, t| {
        if n.ends_with("Workbench.spec") {
            t.replace(
                "    literal = \"WorkbenchPriority\"\n",
                "    literal = \"\"\n",
            )
        } else {
            t
        }
    })
    .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert!(!page(&console).contains("data-closed-set="));
}

/// A closed set known only at run time (D151): the generic fire form's
/// Choice names the enum its parameter's data gives, `param.typeName`. The
/// page writes no attribute of it; the live program binds the fieldset's
/// `data-closed-set` to the field, beside its form key, which the runtime
/// writes as each parameter arrives and reads when it drafts. The fire's
/// use names spec-model/2.
#[test]
fn a_closed_set_from_the_data_is_a_live_attribute_of_the_choice() {
    let files = rendered();
    let html = page(&files);
    assert!(
        html.contains(
            "<fieldset class=\"Column ui-choice kit-choice\" data-value=\"member\" data-ui="
        ),
        "{html}"
    );
    let program = live(html);
    assert_eq!(program["uses"]["fire"]["values"], "spec-model/2");
    let bindings = program["bindings"].as_array().expect("bindings");
    let param = bindings
        .iter()
        .find(|b| b["each"] == serde_json::json!({ "p": ["v14", "data"] }))
        .expect("the repetition of the parameters");
    let var = param["as"].as_str().expect("its variable");
    let choice = bindings
        .iter()
        .find(|b| b["a"].get("data-closed-set").is_some())
        .expect("the live closed set");
    assert_eq!(
        choice["a"]["data-closed-set"],
        serde_json::json!([{ "x": { "p": [var, "typeName"] } }]),
        "{choice}"
    );
    assert_eq!(
        choice["a"]["name"],
        serde_json::json!([{ "x": { "p": [var, "name"] } }]),
        "{choice}"
    );
    assert_eq!(
        bindings
            .iter()
            .filter(|b| b["a"].get("data-closed-set").is_some())
            .count(),
        1
    );
}

/// A closed set belongs to a Choice: one on another control is refused by
/// name.
#[test]
fn a_closed_set_elsewhere_is_refused_by_name() {
    let elsewhere = |n: &str, t: String| {
        if n.ends_with("kit/Form.spec") {
            t.replace(
                "    semantics = kitForm_n0_sem\n    children = [kitForm_n1]\n}\n",
                "    semantics = kitForm_n0_sem\n    closedSet = kitForm_n0_set\n    children = \
                 [kitForm_n1]\n}\n\nkitForm_n0_set : TextRuns {\n    runs = [kitForm_n0_set_r0]\n}\n\n\
                 kitForm_n0_set_r0 : Run {\n    form = Literal\n    literal = \"Phase\"\n}\n",
            )
        } else {
            t
        }
    };
    let r = match render(&elsewhere) {
        Ok(_) => panic!("a closed set on a Form: written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains("a closed set belongs to a Choice"),
        "{}",
        r.message
    );
}

/// A data cell holds its runs or its children, not both: the kit's
/// TableCell with a text beside its slot is refused by name.
#[test]
fn a_cell_of_runs_and_children_is_refused() {
    let edit = |n: &str, t: String| {
        if n.ends_with("kit/TableCell.spec") {
            t.replace(
                "    children = [kitTableCell_n1]\n",
                "    text = kitTableHeader_n0_runs\n    children = [kitTableCell_n1]\n",
            )
        } else {
            t
        }
    };
    let r = match render(&edit) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("a Cell holds runs or children, not both"),
        "{}",
        r.message
    );
}

/// The seed is an IntegerField (D145) in the kit's Form, whose use is on
/// spec-model/2 (D144): its input is the runtime's `int`, which the runtime
/// checks, as a decimal's, with the IR's four messages and no pattern of
/// the browser's; the use names its model and the page its unknown text.
#[test]
fn an_integer_field_is_the_runtime_s_int_in_a_form_of_spec_model_2() {
    let files = rendered();
    let html = page(&files);
    let input = "<input aria-describedby=\"workbench.model.seed.value-hint \
                 workbench.model.seed.value-error\" \
                 aria-errormessage=\"workbench.model.seed.value-error\" aria-required=\"true\" \
                 data-value=\"int\" id=\"workbench.model.seed.value-input\" name=\"seed\" \
                 type=\"text\" data-ui=";
    assert!(html.contains(input), "{input}: {html}");
    assert!(
        html.contains(
            "<p class=\"ui-error\" id=\"workbench.model.seed.value-error\" role=\"alert\"></p>"
        ),
        "{html}"
    );
    let program = live(html);
    assert_eq!(program["uses"]["seed"]["values"], "spec-model/2");
    assert_eq!(
        program["uses"]["seed"]["body"],
        serde_json::json!([["args", "record"]])
    );
    assert_eq!(program["unknown"], "unknown");
    for use_ in ["diagnostics", "scenarios", "undo", "redo", "run"] {
        assert!(program["uses"][use_].get("values").is_none(), "{use_}");
    }
    let field = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .find(|b| b["messages"].get("below").is_some())
        .expect("the field's messages");
    assert_eq!(field["label"], "Seed");
    let mut codes: Vec<&str> = field["messages"]
        .as_object()
        .expect("its messages")
        .keys()
        .map(String::as_str)
        .collect();
    codes.sort();
    assert_eq!(codes, ["above", "below", "empty", "malformed"]);
    assert_eq!(
        field["messages"]["below"],
        serde_json::json!([{ "ph": "label" }, ": ", { "ph": "entry" }, " is below ", { "ph": "limit" }])
    );
}

/// spec-model/1 has no int (contracts §1): an IntegerField in a form whose
/// use exchanges values of spec-model/1 is refused by name, and so is one
/// that takes `required`, which it always is (D145).
#[test]
fn an_integer_field_on_a_use_of_spec_model_1_is_refused_by_name() {
    let model1 = |n: &str, t: String| {
        if n.ends_with("workbench/transport.spec") {
            t.replacen("    values = SpecModel2\n", "", 1)
        } else {
            t
        }
    };
    let r = match render(&model1) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains(
            "an IntegerField in a form whose use `seed` exchanges values of spec-model/1, which \
             has no int; its HttpUse takes one with `values = SpecModel2`"
        ),
        "{}",
        r.message
    );
    let required = |n: &str, t: String| {
        if n.ends_with("kit/IntegerField.spec") {
            t.replace(
                "    field = kitIntegerField_n0_name\n",
                "    field = kitIntegerField_n0_name\n    required = kitIntegerField_n0_required\n",
            ) + "\nkitIntegerField_n0_required : Binding {\n    expression = \"true\"\n    resultType = \"Bool\"\n}\n"
        } else {
            t
        }
    };
    let r = match render(&required) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert!(
        r.message
            .contains("`required` belongs to a control that may lack a value"),
        "{}",
        r.message
    );
}

/// A disclosure's availability known when the page is built (D173): in the
/// events row, `available={true}` writes the state `data-available` on the
/// details of add and clear, and `available={false}` none on archive, as
/// none on purge, which gives none; the noted row's disclosures give none
/// and leave it to their Available and Unavailable notes (D116). Export,
/// beside the live Publish, is available when the page is built too. The
/// live program binds none of them.
#[test]
fn an_availability_known_when_built_is_the_state_of_the_details() {
    let files = rendered();
    let html = page(&files);
    for (id, available) in [
        ("events.add", true),
        ("events.clear", true),
        ("events.archive", false),
        ("events.purge", false),
        ("noted.open", false),
        ("noted.close", false),
        ("release.export", true),
    ] {
        let tag = format!(
            "<details id=\"workbench.{id}\" class=\"Column ui-disclosure kit-disclosure\"{}>",
            if available { " data-available" } else { "" }
        );
        assert!(html.contains(&tag), "{tag}: {html}");
    }
    assert_eq!(html.matches(" data-available>").count(), 3, "{html}");
    assert!(
        html.contains(
            "<p id=\"workbench.noted.open.note\" class=\"kit-available\">Available in Draft</p>"
        ),
        "{html}"
    );
    let program = live(html);
    let bound = program["bindings"]
        .as_array()
        .expect("bindings")
        .iter()
        .filter(|b| b["b"].get("data-available").is_some())
        .count();
    assert_eq!(bound, 1, "Publish alone is live");
}

/// A disclosure's availability from the data (D173): Publish's
/// `available={count(health.data.errors) == 0}` is an expression of the
/// live program, the Boolean attribute `data-available` of its details'
/// binding, which the runtime sets while it holds and removes otherwise; the
/// page writes none.
#[test]
fn a_live_availability_is_a_boolean_attribute_of_the_live_program() {
    let files = rendered();
    let html = page(&files);
    assert!(
        html.contains(
            "<details id=\"workbench.release.publish\" class=\"Column ui-disclosure \
             kit-disclosure\" data-ui="
        ),
        "{html}"
    );
    let program = live(html);
    let bindings = program["bindings"].as_array().expect("bindings");
    let publish = bindings
        .iter()
        .find(|b| b["b"].get("data-available").is_some())
        .expect("the live availability");
    let var = publish["b"]["data-available"]["istrue"]["eq"][0]["count"]["p"][0]
        .as_str()
        .unwrap_or_else(|| panic!("the scope: {publish}"));
    assert!(
        bindings
            .iter()
            .any(|b| b["query"] == "diagnostics" && b["as"] == var),
        "{var}"
    );
    assert_eq!(
        publish,
        &serde_json::json!({ "b": { "data-available": { "istrue": { "eq": [
            { "count": { "p": [var, "data", "errors"] } },
            { "n": "0" }
        ] } } } })
    );
}

/// An availability belongs to a Disclosure (D173): the IR's rule is open
/// and reads the kind alone, so the checker takes a Form given one, which
/// the writer refuses by name; and an availability that is no Bool is
/// refused by its value.
#[test]
fn an_availability_elsewhere_or_of_another_type_is_refused_by_name() {
    let elsewhere = |n: &str, t: String| {
        if n.ends_with("kit/Form.spec") {
            t.replace(
                "    semantics = kitForm_n0_sem\n    children = [kitForm_n1]\n}\n",
                "    semantics = kitForm_n0_sem\n    available = kitForm_n0_available\n    \
                 children = [kitForm_n1]\n}\n\nkitForm_n0_available : Binding {\n    \
                 expression = \"true\"\n}\n",
            )
        } else {
            t
        }
    };
    let r = match render(&elsewhere) {
        Ok(_) => panic!("an availability on a Form: written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("an availability belongs to a Disclosure"),
        "{}",
        r.message
    );
    let text = |n: &str, t: String| {
        if n.ends_with("Workbench.spec") {
            t.replace(
                "workbench_n14_a_available_v : Binding {\n    expression = \"true\"\n}\n",
                "workbench_n14_a_available_v : Binding {\n    expression = \"\\\"yes\\\"\"\n}\n",
            )
        } else {
            t
        }
    };
    let r = match render(&text) {
        Ok(_) => panic!("an availability of a Text: written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("the availability of a Disclosure is the text \"yes\"; it is a Bool"),
        "{}",
        r.message
    );
}
