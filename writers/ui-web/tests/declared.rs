//! What a model declares of its systems, on a page (records/console-design.md
//! D235): the screen writers/fixtures/jsx/kettles/Kettles.jsx over a system of
//! writers/fixtures/jsx/levels/model.spec and its two variants. The page names
//! the params and types no value, so each value it shows is one of the model.
//!
//! A value the model declares as an expression refuses the page by the system
//! and the param, and so does a name the model has not.

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::v2;
use spec_protocol::WriterAnswer;
use spec_protocol::v4::WriterRequest;
use ui_web::v4;

const MODEL: &str = "writers/fixtures/jsx/levels/model.spec";
const PAGE: &str = "writers/fixtures/jsx/kettles/page.spec";
const SCREEN: &str = "writers/fixtures/kettles/Kettles.spec";
const GOLDEN: &str = "writers/ui-web/tests/golden/declared-page/kettles.html";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The answer over the unit, each text through `edit` (name, text).
fn answer(edit: &dyn Fn(&str, String) -> String) -> WriterAnswer {
    let mut names: Vec<String> = [MODEL, PAGE].map(String::from).to_vec();
    for dir in [
        ".model",
        "writers/fixtures/kit-03",
        "writers/fixtures/kettles",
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
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| {
            let text = std::fs::read_to_string(root().join(&name)).expect("a unit");
            SourceFile {
                text: edit(&name, text),
                name,
            }
        })
        .collect();
    let checked = check_sources(&sources);
    let errors = checked.diagnostics.iter().filter(|d| d.is_error());
    let errors: Vec<_> = errors.collect();
    assert!(errors.is_empty(), "{errors:#?}");
    let model: v2::Model = checked.systems.expect("a model of spec 0.3");
    v4::write(&WriterRequest::new("ui-web", model))
}

fn page(answer: &WriterAnswer) -> &str {
    assert!(answer.diagnostics.is_empty(), "{:#?}", answer.diagnostics);
    let page = answer.files.iter().find(|f| f.path() == "kettles.html");
    page.expect("the page").text().expect("a text file")
}

/// The one refusal of the unit whose file `file` has `to` in place of `from`.
fn refusal(file: &str, from: &str, to: &str) -> String {
    let answer = answer(&|name, text| {
        if name != file {
            return text;
        }
        assert_eq!(text.matches(from).count(), 1, "{from}");
        text.replace(from, to)
    });
    assert!(answer.files.is_empty(), "a refused page writes no file");
    let [one] = &answer.diagnostics[..] else {
        panic!("one refusal, not {:#?}", answer.diagnostics);
    };
    format!("{}: {}", one.code, one.message)
}

/// The rows of the table of the kettle `key`: name, value and source.
fn rows(page: &str, key: &str) -> Vec<[String; 3]> {
    let table = format!("<table id=\"kettles.{key}.panel.values\"");
    let (_, rest) = page.split_once(&table).expect("the table");
    let (table, _) = rest.split_once("</table>").expect("its end");
    let text = |cell: &str| {
        let (_, text) = cell.split_once('>').expect("a cell");
        text.split_once('<').expect("its end").0.to_string()
    };
    table
        .split("<tr")
        .skip(2)
        .map(|row| {
            let name = row.split("<th").nth(1).expect("a name");
            let cells: Vec<&str> = row.split("<td").skip(1).collect();
            [text(name), text(cells[0]), text(cells[1])]
        })
        .collect()
}

#[test]
fn a_page_shows_the_values_a_system_and_its_variants_declare() {
    let answer = answer(&|_, text| text);
    let page = page(&answer);
    let golden = root().join(GOLDEN);
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(golden.parent().expect("a directory")).expect("a directory");
        std::fs::write(&golden, page).expect("the golden page");
    }
    for (key, expected) in [
        (
            "kettle",
            [
                ["Power", "2.2 kW", "plate"],
                ["Volume", "0.0017 m³", "plate"],
                ["Current while it waits", "600 µA", ""],
                ["colour", "steel", "plate"],
            ],
        ),
        (
            "travel",
            [
                ["Power", "1 kW", "leaflet"],
                ["Volume", "5e-4 m³", "leaflet"],
                ["Current while it waits", "600 µA", ""],
                ["colour", "steel", "plate"],
            ],
        ),
        (
            "office",
            [
                ["Power", "2.2 kW", "plate"],
                ["Volume", "0.003 m³", "leaflet"],
                ["Current while it waits", "600 µA", ""],
                ["colour", "white", "leaflet"],
            ],
        ),
    ] {
        assert_eq!(rows(page, key), expected, "{key}");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden page");
    assert!(page == expected, "the page differs from {GOLDEN}");
}

/// A value of the page follows the one of the model.
#[test]
fn a_value_changed_in_the_model_is_changed_on_the_page() {
    let answer = answer(&|name, text| match name {
        MODEL => text.replace("power: Number = 2200;", "power: Number = 1800;"),
        _ => text,
    });
    assert_eq!(rows(page(&answer), "kettle")[0][1], "1.8 kW");
}

#[test]
fn a_name_the_model_has_not_is_refused_with_the_names_it_has() {
    for (from, to, why) in [
        (
            "key: \"kettle\";\n    system: \"kettle::Kettle\";",
            "key: \"kettle\";\n    system: \"kettle::Urn\";",
            "`kettle::Urn` names no system of the model",
        ),
        (
            "variant: \"travel\";",
            "variant: \"camping\";",
            "kettle::Kettle has no variant `camping`: it has travel, office",
        ),
        (
            "parameter: \"standby\";",
            "parameter: \"idle\";",
            "kettle::Kettle has no param `idle`: it has power, volume, standby, colour",
        ),
        (
            "variant: \"office\";\n    source: \"leaflet\";",
            "variant: \"office\";\n    source: \"letter\";",
            "no package of the model declares the source `letter`",
        ),
    ] {
        let refused = refusal(PAGE, from, to);
        assert!(refused.starts_with("ui-web-invalid: "), "{refused}");
        assert!(refused.ends_with(why), "{refused}");
    }
}

#[test]
fn a_value_that_is_an_expression_is_refused_by_its_param() {
    let answer = answer(&|name, text| match name {
        MODEL => {
            text.replace("volume: 0.0005", "volume: small()")
                + "\nfn small() -> Number {\n    0.0005\n}\n"
        }
        _ => text,
    });
    let [one] = &answer.diagnostics[..] else {
        panic!("one refusal, not {:#?}", answer.diagnostics);
    };
    assert_eq!(one.code, "ui-web-unsupported");
    let of = "the param `volume` of kettle::Kettle in the variant `travel` holds neither a number";
    assert!(one.message.contains(of), "{}", one.message);
}

/// A level is the record that spec makes of a system that refines another,
/// and a request carries none yet.
#[test]
fn a_level_is_refused_until_a_request_carries_its_record() {
    let refused = refusal(SCREEN, "\"List<ui::System>\"", "\"List<ui::Level>\"");
    assert!(refused.starts_with("ui-web-unsupported: "), "{refused}");
    let why = "the parameter `kettles` of type List<ui::Level>: the request carries no record of \
               the levels of the model";
    assert!(refused.ends_with(why), "{refused}");
}
