//! The writer over the synthetic report page (records/console-design.md
//! D105 to D107): the screen writers/fixtures/jsx/report/Report.jsx as the
//! reader writes it (writers/fixtures/report, captured with `spec read`),
//! the kit's units of writers/fixtures/kit, and the screen's page and
//! transport beside the screen. It covers the page's landmarks, headings of
//! every level through the kit, meters with and without their optional
//! numbers, and bar lists known when the page is built and filled by the
//! runtime. The output is held byte for byte to tests/golden/report-page/
//! and also written to build/writers/ui-web/report-page/ for review; the
//! browser test serves it beside the console. `UI_WEB_BLESS=1` writes the
//! golden file anew. Each refusal is held on a probe page of its own.

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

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

/// The checked model of `writers/fixtures/model-01/`, the files `rel` and the units `inline`.
fn model(rel: &[String], inline: &[(&str, String)]) -> Model {
    model_or_errors(rel, inline).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of [`model`], or the errors of its check, each its code, its
/// message and the file and bytes of its span.
fn model_or_errors(rel: &[String], inline: &[(&str, String)]) -> Result<Model, Vec<String>> {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(rel.iter().cloned());
    let mut sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name,
        })
        .collect();
    for (name, t) in inline {
        sources.push(SourceFile {
            name: (*name).into(),
            text: t.clone(),
        });
    }
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| {
            let at = d
                .span
                .as_ref()
                .map(|s| format!("{}:{}..{}", s.file, s.start, s.end))
                .unwrap_or_default();
            format!("{}: {} at {at}", d.code, d.message)
        })
        .collect();
    if errors.is_empty() {
        Ok(checked.model.expect("a model"))
    } else {
        Err(errors)
    }
}

fn render() -> Vec<WrittenFile> {
    let mut rel = spec_files("writers/fixtures/report");
    rel.extend(spec_files("writers/fixtures/jsx/report"));
    rel.extend(spec_files("writers/fixtures/kit"));
    let m = model(&rel, &[]);
    ui_web::render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// The live program the page holds.
fn live(page: &str) -> serde_json::Value {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let start = page.find(open).expect("the live program") + open.len();
    let end = start + page[start..].find("</script>").expect("its end");
    serde_json::from_str(&page[start..end]).expect("the live program is JSON")
}

/// The page's HTML in its root element, which is a `div` when the page
/// holds its own Main (D106).
fn body(page: &str) -> &str {
    let open = "<div id=\"ui-root\">";
    let start = page.find(open).expect("the root is a div") + open.len();
    let end = page
        .rfind("</div>\n<script type=\"application/json\"")
        .expect("its end");
    &page[start..end]
}

/// `html` without its templates, nested ones included: what the browser
/// shows without script.
fn production(html: &str) -> String {
    let mut out = String::new();
    let mut depth = 0usize;
    let mut rest = html;
    while !rest.is_empty() {
        let open = rest.find("<template");
        let close = rest.find("</template>");
        match (open, close) {
            (Some(o), Some(c)) if o < c => {
                if depth == 0 {
                    out.push_str(&rest[..o]);
                }
                depth += 1;
                rest = &rest[o + "<template".len()..];
            }
            (_, Some(c)) => {
                if depth == 0 {
                    out.push_str(&rest[..c]);
                }
                depth = depth.saturating_sub(1);
                rest = &rest[c + "</template>".len()..];
            }
            _ => {
                if depth == 0 {
                    out.push_str(rest);
                }
                break;
            }
        }
    }
    out
}

#[test]
fn the_report_page_renders_its_landmarks_meters_and_bars() {
    let files = render();
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["report.html", "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/report-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/report-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("report.html"), file(&files, "report.html"))
            .expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("report.html"))
        .unwrap_or_else(|e| panic!("golden report.html: {e}"));
    assert!(
        file(&files, "report.html") == expected,
        "report.html differs from tests/golden/report-page; see build/writers/ui-web/report-page"
    );
    // The browser test serves the console's app.css beside this page.
    let console = text("writers/ui-web/tests/golden/console-kinds/app.css");
    assert_eq!(file(&files, "app.css"), console);
}

/// The page holds its Main, so its root is a `div` (D106); its banner, its
/// main content and its content information lie side by side, in that
/// order, the set of links in the banner, and there is one `main`.
#[test]
fn the_landmarks_are_their_elements_and_the_page_has_one_main() {
    let files = render();
    let page = file(&files, "report.html");
    let html = body(page);
    assert_eq!(page.matches("<main").count(), 1);
    let header = html.find("<header id=\"report.top\"").expect("the banner");
    let nav = html
        .find("<nav id=\"report.top.sections\" aria-label=\"Sections\"")
        .expect("the set of links, named");
    let main = html
        .find("<main id=\"report.body\"")
        .expect("the main content");
    let footer = html
        .find("<footer id=\"report.end\"")
        .expect("the content information");
    assert!(header < nav && nav < main && main < footer, "{html}");
    assert!(html[header..main].contains("</header>"));
    assert!(html[main..footer].contains("</main>"));
}

/// The kit's headings reach every level: Heading is h1 and SectionHeading
/// writes the level its call gives, 2 to 6.
#[test]
fn the_kit_writes_headings_of_every_level() {
    let files = render();
    let html = production(body(file(&files, "report.html")));
    let mut levels = Vec::new();
    let mut rest = html.as_str();
    while let Some(at) = rest.find("<h") {
        if let Some(d) = rest[at + 2..].chars().next().and_then(|c| c.to_digit(10)) {
            levels.push(d);
        }
        rest = &rest[at + 2..];
    }
    assert_eq!(levels, [1, 2, 3, 4, 5, 6]);
}

/// A meter (D105) is `meter`, named by its label, its numbers known when
/// the page is built; the call that leaves out `low`, `high` and `optimum`
/// writes none of them.
#[test]
fn a_meter_is_named_and_leaves_out_the_numbers_its_call_leaves_out() {
    let files = render();
    let html = body(file(&files, "report.html"));
    let meter = |id: &str| -> &str {
        let at = html
            .find(&format!("<meter id=\"report.body.{id}\""))
            .unwrap_or_else(|| panic!("no meter {id}"));
        &html[at..at + html[at..].find("</meter>").expect("its end")]
    };
    let passed = meter("passed");
    for attribute in [
        "aria-label=\"Checks passed\"",
        "value=\"46\"",
        "min=\"0\"",
        "max=\"50\"",
        "low=\"40\"",
        "high=\"48\"",
        "optimum=\"50\"",
    ] {
        assert!(passed.contains(attribute), "{attribute}: {passed}");
    }
    assert!(passed.ends_with(">46 of 50"));
    let minutes = meter("minutes");
    assert!(minutes.contains("aria-label=\"Minutes of the budget\""));
    assert!(minutes.contains("value=\"34\"") && minutes.contains("max=\"60\""));
    for absent in ["low=", "high=", "optimum="] {
        assert!(!minutes.contains(absent), "{absent}: {minutes}");
    }
}

/// A bar list known when the page is built (D107): an ordered list named by
/// its label, each bar its label, its track and fill, which an assistive
/// technology skips, and its value; each fill as long as its value's share
/// of the largest value. A list of live bars is marked for the runtime and
/// its fills carry no length.
#[test]
fn a_bar_list_is_an_ordered_list_whose_bars_are_measured() {
    let files = render();
    let page = file(&files, "report.html");
    let html = body(page);
    let kinds = html
        .find("<ol id=\"report.body.kinds\" aria-label=\"Errors by kind\" class=\"ui-bars kit-bars\">")
        .expect("the known bar list");
    let end = kinds + html[kinds..].find("</ol>").expect("its end");
    let list = &html[kinds..end];
    for (id, label, width, value) in [
        ("timeout", "Timeout", "100.00%", "42"),
        ("refused", "Refused", "50.00%", "21"),
        ("parse", "Parse", "0.00%", "0"),
    ] {
        let bar = format!(
            "<li id=\"report.body.kinds.{id}\" class=\"ui-bar\" data-bar=\"{value}\"><span \
             class=\"ui-bar-label\">{label}</span><span aria-hidden=\"true\" \
             class=\"ui-bar-track\"><span class=\"ui-bar-fill\" style=\"width: {width}\"></span></span><span \
             class=\"ui-bar-value\">{value}</span></li>"
        );
        assert!(list.contains(&bar), "{bar}\n{list}");
    }
    let program = live(page);
    let bindings = program["bindings"].as_array().expect("bindings");
    assert_eq!(
        bindings.iter().filter(|b| b.get("bars").is_some()).count(),
        1,
        "the live bar list is marked: {bindings:?}"
    );
    let slowest = html
        .find("<ol id=\"report.body.slowest\"")
        .expect("the live bar list in its template");
    let template = &html[slowest..slowest + html[slowest..].find("</ol>").expect("its end")];
    assert!(template.contains("<span class=\"ui-bar-fill\"></span>"));
    assert!(!template.contains("style="));
}

// ---- Refusals --------------------------------------------------------------

/// The files of a probe page whose entry's body is a Column holding the
/// bodies `children`, with the instances `units` beside it; the report's
/// transport is in the model, so a probe may read its use.
fn probe(children: &[&str], units: &str) -> Result<Vec<WrittenFile>, ui_web::Refusal> {
    let unit = format!(
        "spec 0.1\n\npackage probe\n\nuse ui::{{Binding, Body, Component, Destination, Element, Page, Query, \
         Run, Semantics, TextRuns}}\n\nprobePage : Page {{\n    file = \"probe.html\"\n    title \
         = \"Probe\"\n    entry = probe\n}}\n\nprobe : Component {{\n    symbol = \"Probe\"\n    \
         body = probe_b\n}}\n\nprobe_b : Body {{\n    form = Element\n    element = \
         probe_el\n}}\n\nprobe_el : Element {{\n    id = \"probe\"\n    kind = Column\n    \
         children = [{}]\n}}\n\n{units}",
        children.join(", ")
    );
    let rel = vec!["writers/fixtures/jsx/report/transport.spec".to_string()];
    // The probe lies beside the files of writers/fixtures/shipped, against
    // whose directory the checker resolves a resource's path
    // (`resource-missing`, spec docs/resources.md §2).
    let name = root()
        .join("writers/fixtures/shipped/probe.spec")
        .display()
        .to_string();
    ui_web::render(&model(&rel, &[(&name, unit)]))
}

/// An element body `name` of the kind `kind` with the fields `fields`.
fn el(name: &str, kind: &str, fields: &str) -> String {
    format!(
        "{name} : Body {{\n    form = Element\n    element = {name}_el\n}}\n\n{name}_el : Element \
         {{\n    id = \"{name}\"\n    kind = {kind}\n{fields}}}\n\n"
    )
}

/// The Semantics `name` of the role `role` and the fields `fields`.
fn sem(name: &str, role: &str, fields: &str) -> String {
    format!("{name} : Semantics {{\n    role = {role}\n{fields}}}\n\n")
}

/// The TextRuns `name` of one literal run.
fn runs(name: &str, literal: &str) -> String {
    format!(
        "{name} : TextRuns {{\n    runs = [{name}_r]\n}}\n\n{name}_r : Run {{\n    form = \
         Literal\n    literal = \"{literal}\"\n}}\n\n"
    )
}

/// A container `name` of the landmark `role` holding `children`.
fn landmark(name: &str, role: &str, children: &[&str]) -> String {
    let mut out = el(
        name,
        "Column",
        &format!(
            "    semantics = {name}_sem\n    children = [{}]\n",
            children.join(", ")
        ),
    );
    out.push_str(&sem(&format!("{name}_sem"), role, ""));
    out
}

fn refused(result: Result<Vec<WrittenFile>, ui_web::Refusal>, code: &str, says: &str) {
    match result {
        Ok(files) => panic!(
            "written: {:?}",
            files.iter().map(|f| f.path()).collect::<Vec<_>>()
        ),
        Err(r) => {
            assert_eq!(r.code, code, "{}", r.message);
            assert!(r.message.contains(says), "{says}: {}", r.message);
            assert!(r.span.is_some(), "{}", r.message);
        }
    }
}

/// A page has one Main; its Header, Main and Footer lie apart from one
/// another, a Header or a Footer only in a page with a Main, and none of
/// them is known only at run time (D106). A Navigation may lie in a Header.
#[test]
fn the_landmarks_of_a_page_are_held_to_their_rules() {
    let ok = probe(
        &["top", "body"],
        &(landmark("top", "Header", &["links"])
            + &landmark("links", "Navigation", &[])
            + &landmark("body", "Main", &[])),
    )
    .unwrap_or_else(|r| panic!("{}", r.message));
    assert!(file(&ok, "probe.html").contains("<div id=\"ui-root\">"));
    refused(
        probe(
            &["a", "b"],
            &(landmark("a", "Main", &[]) + &landmark("b", "Main", &[])),
        ),
        "ui-web-invalid",
        "a second Main",
    );
    refused(
        probe(&["top"], &landmark("top", "Header", &[])),
        "ui-web-invalid",
        "a Header in a page without a Main",
    );
    probe(
        &["body", "end"],
        &(landmark("body", "Main", &[]) + &landmark("end", "Footer", &[])),
    )
    .unwrap_or_else(|r| panic!("{}", r.message));
    refused(
        probe(&["end"], &landmark("end", "Footer", &[])),
        "ui-web-invalid",
        "a Footer in a page without a Main",
    );
    refused(
        probe(
            &["top"],
            &(landmark("top", "Header", &["body"]) + &landmark("body", "Main", &[])),
        ),
        "ui-web-invalid",
        "a Main inside a Header",
    );
    refused(
        probe(
            &["links"],
            &(landmark("links", "Navigation", &["body"]) + &landmark("body", "Main", &[])),
        ),
        "ui-web-invalid",
        "a Main inside a Navigation",
    );
    let live = "jobs : Body {\n    form = Query\n    query = jobs_q\n}\n\njobs_q : Query {\n    \
                source = reportJobs\n    as = \"run\"\n    body = body\n}\n\n"
        .to_string()
        + &landmark("body", "Main", &[]);
    refused(
        probe(&["jobs"], &live),
        "ui-web-unsupported",
        "a Main known only at run time",
    );
}

/// A fragment is known when the page is built (D218): a browser looks for the
/// place that an address names before the page is filled, so neither a text
/// from the data nor a place that the data shows has one.
#[test]
fn a_fragment_known_only_at_run_time_is_refused() {
    let place = el("place", "Column", "    fragment = place_f\n");
    probe(&["place"], &(place.clone() + &runs("place_f", "jobs")))
        .unwrap_or_else(|r| panic!("{}", r.message));
    let jobs = "jobs : Body {\n    form = Query\n    query = jobs_q\n}\n\njobs_q : Query {\n    \
                source = reportJobs\n    as = \"run\"\n    body = place\n}\n\n";
    let from_data = "place_f : TextRuns {\n    runs = [place_r]\n}\n\nplace_r : Run {\n    form = \
                     Binding\n    binding = place_v\n}\n\nplace_v : Binding {\n    expression = \
                     \"count(run.data)\"\n    dependencies = [\"run.data\"]\n}\n\n";
    for fragment in [runs("place_f", "jobs"), from_data.to_string()] {
        refused(
            probe(&["jobs"], &format!("{jobs}{place}{fragment}")),
            "ui-web-unsupported",
            "a fragment known only at run time",
        );
    }
}

/// A label is written or refused, never dropped (D200): a group, a link and
/// a button are named by it, and a text, which its own words name, takes
/// none. A link and a button have no other role than their own.
#[test]
fn a_label_is_written_or_refused() {
    let labelled = |kind: &str, role: &str, fields: &str| {
        el("a", kind, &format!("{fields}    semantics = a_sem\n"))
            + &sem("a_sem", role, "    label = a_l\n")
            + &runs("a_l", "Ports by layer")
            + &runs("a_t", "Ports")
    };
    for kind in ["Column", "Row", "Grid", "Stack", "Scroll", "Group"] {
        let files =
            probe(&["a"], &labelled(kind, "Group", "")).unwrap_or_else(|r| panic!("{}", r.message));
        let page = file(&files, "probe.html");
        assert!(
            page.contains("id=\"probe.a\" aria-label=\"Ports by layer\"")
                && page.contains("role=\"group\""),
            "{kind}: {page}"
        );
    }
    let link = |role: &str| {
        labelled("Link", role, "    text = a_t\n    destination = a_d\n")
            + "a_d : Destination {\n    href = a_h\n}\n\n"
            + &runs("a_h", "#ports")
    };
    let filtered = labelled("Column", "Group\n    control = Filtered", "");
    for named in [link("Link"), filtered, labelled("Button", "Button", "")] {
        let files = probe(&["a"], &named).unwrap_or_else(|r| panic!("{}", r.message));
        let page = file(&files, "probe.html");
        assert!(page.contains("aria-label=\"Ports by layer\""), "{page}");
    }
    for (role, unit) in [
        ("Heading", link("Heading")),
        ("Link", labelled("Button", "Link", "")),
    ] {
        refused(
            probe(&["a"], &unit),
            "ui-web-unsupported",
            &format!("of role {role}"),
        );
    }
    for (kind, role) in [
        ("Text", "Paragraph"),
        ("Text", "Status"),
        ("Text", "Code"),
        ("Text", "Checkbox\n    control = Checkbox"),
        ("Text", "Option\n    control = Option"),
        ("Heading", "Heading"),
    ] {
        refused(
            probe(&["a"], &labelled(kind, role, "    text = a_t\n")),
            "ui-web-invalid",
            "is named by its text, and takes no label",
        );
    }
}

/// A meter needs its value and its label; its numbers are digits with an
/// optional point and at most nine digits after it, its min no more than
/// its max; and a meter's numbers belong to a meter alone (D105).
#[test]
fn a_meter_is_held_to_its_numbers_and_its_name() {
    let meter = |fields: &str, label: bool| {
        let mut units = el(
            "m",
            "Text",
            &format!("    text = m_t\n{fields}    semantics = m_sem\n"),
        );
        units.push_str(&runs("m_t", "fallback"));
        let named = if label { "    label = m_l\n" } else { "" };
        units.push_str(&sem("m_sem", "Meter", named));
        units.push_str(&runs("m_l", "Share"));
        units
    };
    let numbers = |pairs: &[(&str, &str)]| -> (String, String) {
        let fields: String = pairs
            .iter()
            .map(|(f, _)| format!("    {f} = m_{f}\n"))
            .collect();
        let units: String = pairs
            .iter()
            .map(|(f, v)| runs(&format!("m_{f}"), v))
            .collect();
        (fields, units)
    };
    let with = |pairs: &[(&str, &str)], label: bool| {
        let (fields, units) = numbers(pairs);
        probe(&["m"], &(meter(&fields, label) + &units))
    };
    let ok = with(&[("value", "0.25"), ("min", "0"), ("max", "1")], true)
        .unwrap_or_else(|r| panic!("{}", r.message));
    assert!(file(&ok, "probe.html").contains("<meter id=\"probe.m\""));
    refused(
        with(&[("min", "0"), ("max", "1")], true),
        "ui-web-invalid",
        "a meter needs its value",
    );
    refused(
        with(&[("value", "1")], false),
        "ui-web-invalid",
        "a meter needs a label",
    );
    for (field, bad) in [
        ("value", "-1"),
        ("value", "1."),
        ("min", "one"),
        ("max", "0.1234567891"),
        ("low", "9223372036854775808"),
    ] {
        let mut pairs = vec![("value", "1"), ("max", "2")];
        pairs.retain(|(f, _)| *f != field);
        pairs.push((field, bad));
        refused(
            with(&pairs, true),
            "ui-web-invalid",
            &format!("the meter's {field} `{bad}`"),
        );
    }
    refused(
        with(&[("value", "1"), ("min", "3"), ("max", "2")], true),
        "ui-web-invalid",
        "a meter's min is above its max",
    );
    let (fields, units) = numbers(&[("min", "0")]);
    let mut paragraph = el(
        "p",
        "Text",
        &format!("    text = p_t\n{}", fields.replace("m_", "p_")),
    );
    paragraph.push_str(&runs("p_t", "text"));
    paragraph.push_str(&units.replace("m_", "p_"));
    refused(
        probe(&["p"], &paragraph),
        "ui-web-invalid",
        "belong to a meter, a Text of role Meter",
    );
}

/// A bar list holds bars and is named by its label; a bar lies in a bar
/// list and has its label and its value, a number (D107).
#[test]
fn a_bar_list_and_its_bars_are_held_to_their_structure() {
    let bar = |name: &str, value: Option<&str>, label: bool| {
        let mut fields = String::new();
        if label {
            fields.push_str(&format!("    text = {name}_t\n"));
        }
        if value.is_some() {
            fields.push_str(&format!("    value = {name}_v\n"));
        }
        let mut units = el(name, "Bar", &fields);
        units.push_str(&runs(&format!("{name}_t"), "Label"));
        if let Some(v) = value {
            units.push_str(&runs(&format!("{name}_v"), v));
        }
        units
    };
    let list = |label: bool, bars: &[&str]| {
        let mut units = el(
            "l",
            "BarList",
            &format!(
                "{}    children = [{}]\n",
                if label { "    semantics = l_sem\n" } else { "" },
                bars.join(", ")
            ),
        );
        units.push_str("l_sem : Semantics {\n    label = l_l\n}\n\n");
        units.push_str(&runs("l_l", "Bars"));
        units
    };
    let ok = probe(
        &["l"],
        &(list(true, &["a", "b"]) + &bar("a", Some("3"), true) + &bar("b", Some("1.5"), true)),
    )
    .unwrap_or_else(|r| panic!("{}", r.message));
    let page = file(&ok, "probe.html");
    assert!(page.contains("style=\"width: 100.00%\""));
    assert!(page.contains("style=\"width: 50.00%\""));
    refused(
        probe(&["a"], &bar("a", Some("1"), true)),
        "ui-web-invalid",
        "a Bar is a child of a BarList",
    );
    refused(
        probe(&["l"], &(list(false, &["a"]) + &bar("a", Some("1"), true))),
        "ui-web-invalid",
        "a BarList needs a label",
    );
    refused(
        probe(&["l"], &(list(true, &["a"]) + &bar("a", None, true))),
        "ui-web-invalid",
        "a Bar needs its value",
    );
    refused(
        probe(&["l"], &(list(true, &["a"]) + &bar("a", Some("1"), false))),
        "ui-web-invalid",
        "a Bar needs its label",
    );
    refused(
        probe(
            &["l"],
            &(list(true, &["a"]) + &bar("a", Some("1.2.3"), true)),
        ),
        "ui-web-invalid",
        "the bar's value `1.2.3`",
    );
    let mut paragraph = el("p", "Text", "    text = p_t\n");
    paragraph.push_str(&runs("p_t", "text"));
    refused(
        probe(&["l"], &(list(true, &["p"]) + &paragraph)),
        "ui-web-invalid",
        "a Text in a bar list, which holds elements of the kind Bar",
    );
}

/// A Link of the IR to a file beside the site's documents (D108): written
/// when the model declares it a `std::core::Resource` of placement
/// Product, refused by name when it does not.
#[test]
fn a_link_to_a_file_is_held_to_the_files_the_build_ships() {
    let link = |href: &str| {
        let mut units = el(
            "a",
            "Link",
            "    text = a_t\n    destination = a_d\n    semantics = a_sem\n",
        );
        units.push_str(&runs("a_t", "the report"));
        units.push_str(&sem("a_sem", "Link", ""));
        units.push_str("a_d : Destination {\n    href = a_h\n}\n\n");
        units.push_str(&runs("a_h", href));
        units
    };
    let shipped = "report : Resource {\n    path = \"report.csv\"\n}\n\n";
    let ok =
        probe(&["a"], &(link("report.csv") + shipped)).unwrap_or_else(|r| panic!("{}", r.message));
    assert!(
        file(&ok, "probe.html").contains("<a id=\"probe.a\" href=\"report.csv\">the report</a>")
    );
    refused(
        probe(&["a"], &link("report.csv")),
        "ui-web-invalid",
        "the href `report.csv` names a file beside the site's documents that the build does not \
         ship",
    );
    refused(
        probe(&["a"], &(link("logs/run.txt") + shipped)),
        "ui-web-invalid",
        "has the path `logs/run.txt`",
    );
}

/// Data a page reads when it is built is held to its declared type before
/// any writer reads it (records/console-design.md D109): a misspelled key of
/// a record, here an element's `txet`, or of a page's arguments, `titel`,
/// is refused by the check by its name, at its place.
#[test]
fn a_misspelled_key_of_build_time_data_is_refused_by_name_at_its_place() {
    let mut units = el("p", "Text", "    txet = p_t\n");
    units.push_str(&runs("p_t", "text"));
    let unit =
        format!("spec 0.1\n\npackage probe\n\nuse ui::{{Body, Element, Run, TextRuns}}\n\n{units}");
    let errors = model_or_errors(&[], &[("probe.spec", unit.clone())]).expect_err("refused");
    let at = unit.find("txet").expect("the key");
    assert_eq!(errors.len(), 1, "{errors:#?}");
    assert!(
        errors[0].starts_with("unknown-field: ")
            && errors[0].contains("txet")
            && errors[0].contains(&format!(" at probe.spec:{at}..")),
        "{}",
        errors[0]
    );
    let mut rel = spec_files("writers/fixtures/report");
    rel.extend(spec_files("writers/fixtures/kit"));
    rel.push("writers/fixtures/jsx/report/transport.spec".into());
    let page = text("writers/fixtures/jsx/report/page.spec")
        .replace("parameter = \"title\"", "parameter = \"titel\"");
    let errors = model_or_errors(&rel, &[("page.spec", page)]).expect_err("refused");
    assert!(
        errors
            .iter()
            .any(|e| e.contains("contains(entry.parameters.name, a.parameter)")),
        "{errors:#?}"
    );
}
