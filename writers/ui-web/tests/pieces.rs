//! The writer over the synthetic pages of the pieces a site is made of
//! (records/console-design.md D177 on): for each name of [`PIECES`] the units
//! of its screens as the reader writes them (writers/fixtures/<name>, held to
//! the reader by writers/ui-reader/tests/pieces.rs), the model and the pages
//! beside the screens (writers/fixtures/jsx/<name>) and the kit's units. The
//! page `<name>.html`, and each other page beside it, is held byte for byte
//! to tests/golden/<name>-page/ (`UI_WEB_BLESS=1` writes it anew) and written
//! to build/writers/ui-web/<name>-page/ for review; its style sheet is every
//! page's.

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::{Assignment, Model, Value};
use spec_protocol::WrittenFile;
use ui_web::{Options, Refusal};

const PIECES: [&str; 12] = [
    "depot", "filter", "harbour", "hub", "past", "pictures", "recorded", "rings", "rows", "runs",
    "site", "tally",
];

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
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

/// The checked model of `piece`, each source named by its path, against
/// whose directory the checker resolves a resource, and changed by `edit`,
/// which takes the source's name and its text.
fn model(piece: &str, edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files(&format!("writers/fixtures/{piece}")));
    names.extend(spec_files(&format!("writers/fixtures/jsx/{piece}")));
    names.extend(spec_files("writers/fixtures/kit"));
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| {
            let path = root().join(&name);
            let text = std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("{name}: {e}"));
            SourceFile {
                text: edit(name.rsplit('/').next().expect("a file"), text),
                name: path.display().to_string(),
            }
        })
        .collect();
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {} {:?}", d.code, d.message, d.span))
        .collect();
    assert_eq!(errors, Vec::<String>::new(), "{piece}");
    checked.model.expect("a model")
}

fn same(_: &str, text: String) -> String {
    text
}

fn rendered(m: &Model) -> Result<Vec<WrittenFile>, Refusal> {
    let options = Options {
        resources: common::resources(m),
        ..Options::default()
    };
    ui_web::render_with(m, &options)
}

/// The page of `piece`, whose sources `edit` changed.
fn page_of(piece: &str, edit: &dyn Fn(&str, String) -> String) -> String {
    let files = rendered(&model(piece, edit))
        .unwrap_or_else(|r| panic!("{piece}: {}: {}", r.code, r.message));
    file(&files, &format!("{piece}.html")).to_string()
}

fn refusal(piece: &str, edit: &dyn Fn(&str, String) -> String) -> String {
    match rendered(&model(piece, edit)) {
        Ok(_) => panic!("{piece}: written"),
        Err(r) => format!("{}: {}", r.code, r.message),
    }
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// `text` with `from`, which must stand in it once, replaced by `to`.
fn replaced(text: String, from: &str, to: &str) -> String {
    assert_eq!(text.matches(from).count(), 1, "{from}");
    text.replacen(from, to, 1)
}

/// The live program the page holds.
fn live(page: &str) -> serde_json::Value {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let start = page.find(open).expect("the live program") + open.len();
    let end = start + page[start..].find("</script>").expect("its end");
    serde_json::from_str(&page[start..end]).expect("the live program is JSON")
}

/// The HTML of the element `id` of `page`, from its start tag to the first
/// `close` after it.
fn element<'p>(page: &'p str, id: &str, close: &str) -> &'p str {
    let at = page
        .find(&format!(" id=\"{id}\""))
        .unwrap_or_else(|| panic!("no element {id}"));
    let start = page[..at].rfind('<').expect("its start tag");
    let end = start + page[start..].find(close).expect("its end tag") + close.len();
    &page[start..end]
}

#[test]
fn the_pages_are_their_golden_pages() {
    let mut differ = Vec::new();
    for piece in PIECES {
        let files = rendered(&model(piece, &same))
            .unwrap_or_else(|r| panic!("{piece}: {}: {}", r.code, r.message));
        let out = root().join(format!("build/writers/ui-web/{piece}-page"));
        std::fs::create_dir_all(&out).expect("the review directory");
        for f in &files {
            std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
        }
        let golden = root().join(format!("writers/ui-web/tests/golden/{piece}-page"));
        let pages: Vec<&str> = files.iter().map(|f| f.path()).collect();
        assert!(
            pages.contains(&format!("{piece}.html").as_str()),
            "{pages:?}"
        );
        for name in pages.into_iter().filter(|n| n.ends_with(".html")) {
            if std::env::var_os("UI_WEB_BLESS").is_some() {
                std::fs::create_dir_all(&golden).expect("the golden directory");
                std::fs::write(golden.join(name), file(&files, name)).expect("a golden file");
            }
            let expected = std::fs::read_to_string(golden.join(name)).unwrap_or_default();
            if file(&files, name) != expected {
                differ.push(name.to_string());
            }
        }
        // The pages of `depot` and `past` hold both modes, as the marks page does.
        let both = ["depot", "past"].contains(&piece);
        common::holds_style(&files, if both { "marks-page" } else { "console-kinds" });
    }
    assert_eq!(
        differ,
        Vec::<String>::new(),
        "pages differ from tests/golden; see build/writers/ui-web/<name>-page"
    );
}

/// A screen's Image (D177) shows the picture of the resource it names: the
/// SVG stands in the page, its strokes in the ink of their place, named by
/// its label or hidden from an assistive technology, and takes its variant.
#[test]
fn an_image_of_a_screen_shows_the_resource_it_names() {
    let page = page_of("pictures", &same);
    let mark = element(&page, "pictures.mark", "</span>");
    assert!(
        mark.starts_with(
            "<span id=\"pictures.mark\" aria-label=\"A ring\" class=\"Image\" role=\"img\"><svg "
        ),
        "{mark}"
    );
    assert!(mark.contains("stroke=\"currentColor\""), "{mark}");
    let ornament = element(&page, "pictures.line.ornament", "</span>");
    assert!(
        ornament.starts_with(
            "<span id=\"pictures.line.ornament\" aria-hidden=\"true\" class=\"Image kit-icon\"><svg "
        ),
        "{ornament}"
    );
    assert_eq!(page.matches("<rect ").count(), 2, "one tile per shape");
}

/// A table and a code block scroll in their own box, so each has a place in
/// the tab order, named there by its label, a table without one by its
/// caption (D228).
#[test]
fn a_box_that_scrolls_has_a_name_and_a_place_in_the_tab_order() {
    let files = rendered(&model("harbour", &same)).unwrap_or_else(|r| panic!("{}", r.message));
    for (page, id, attributes) in [
        (
            "harbour.html",
            "site.main.lights",
            "aria-labelledby=\"site.main.lights.caption\"",
        ),
        (
            "command.html",
            "site.main.options",
            "aria-label=\"Options of the command\"",
        ),
        (
            "command.html",
            "site.main.command",
            "aria-label=\"The command that lights the harbour\" role=\"group\"",
        ),
    ] {
        let start = element(file(&files, page), id, ">");
        assert!(
            start.ends_with(&format!(" id=\"{id}\" {attributes} tabindex=\"0\">")),
            "{start}"
        );
    }
    assert!(!file(&files, "ships.html").contains("tabindex"));
}

/// The link to the page itself is the current page (D180): the one to an
/// anchor of the page is not.
#[test]
fn the_link_to_the_page_itself_is_the_current_page() {
    let page = page_of("tally", &same);
    assert!(element(&page, "tally.pages.here", "</a>").contains(" aria-current=\"page\""));
    assert!(!element(&page, "tally.pages.stock", "</a>").contains("aria-current"));
    assert_eq!(page.matches("aria-current=\"page\"").count(), 1);
}

/// `count(path, value)` (D178) of the model's records is folded when the page
/// is built: over a field of the items of a list, a member, a text and a
/// record; the live one stands in the program with its value.
#[test]
fn a_count_of_a_value_is_folded_or_live() {
    let page = page_of("tally", &same);
    assert!(element(&page, "tally.built", "</p>").ends_with(">2 of 4 built</p>"));
    assert!(
        element(&page, "tally.frame.part.head.needed", "</p>").ends_with(">1 of this name</p>")
    );
    let program = serde_json::to_string(&live(&page)).expect("JSON");
    assert!(
        program.contains(r#"{"count":[{"p":["v1","data","status"]},{"m":"Built"}]}"#),
        "{program}"
    );
}

/// An Each whose child stands in an If (D179) shows the items the test is
/// true for: the parts that need a part, none for the one nothing needs, and
/// no empty item for one it skips; live, the runtime chooses in each item.
#[test]
fn an_each_skips_the_items_its_test_is_not_true_for() {
    let page = page_of("tally", &same);
    let users = |part: &str| {
        element(&page, &format!("tally.{part}.part.users"), "</ul>")
            .split("<li")
            .skip(1)
            .map(|li| {
                let start = li.find('>').expect("the item's tag") + 1;
                li[start..li.find("</li>").expect("its end")].to_string()
            })
            .collect::<Vec<_>>()
    };
    assert_eq!(users("frame"), ["Engine", "Cart"]);
    assert_eq!(users("engine"), ["Cart"]);
    assert_eq!(users("cart"), Vec::<String>::new());
    let program = serde_json::to_string(&live(&page)).expect("JSON");
    assert!(program.contains(r#""eq":[{"p":["#), "{program}");
}

/// A ring (D181) of parts known when the page is built holds its arcs, each
/// as long as its value's share of the sum, the sum and the list of its
/// parts, each with its value; one the page fills holds its track alone and
/// is marked for the runtime.
#[test]
fn a_ring_is_drawn_when_known_and_marked_when_live() {
    let page = page_of("rings", &same);
    let known = element(&page, "rings.status", "</ul>");
    assert!(
        known.starts_with(
            "<div id=\"rings.status\" aria-label=\"parts\" class=\"ui-ring kit-ring\" role=\"group\">"
        ),
        "{known}"
    );
    let arcs: Vec<&str> = known
        .split("<circle ")
        .filter(|c| c.contains("ui-ring-arc"))
        .collect();
    assert_eq!(arcs.len(), 3, "{known}");
    for (arc, (length, start, tone)) in arcs.iter().zip([
        ("25.00", "0.00", Some("warn")),
        ("75.00", "25.00", Some("ok")),
        ("0.00", "100.00", Some("neutral")),
    ]) {
        assert!(
            arc.contains(&format!("stroke-dasharray=\"{length} 100\"")),
            "{arc}"
        );
        assert!(
            arc.contains(&format!("stroke-dashoffset=\"-{start}\"")),
            "{arc}"
        );
        assert_eq!(
            arc.split("data-tone=\"")
                .nth(1)
                .and_then(|t| t.split('"').next()),
            tone,
            "{arc}"
        );
    }
    assert!(
        known.contains("<span class=\"ui-ring-sum\">4</span>"),
        "{known}"
    );
    assert!(
        known.contains("<span class=\"ui-ring-unit\">parts</span>"),
        "{known}"
    );
    assert!(
        known.contains(
            "<span class=\"ui-ring-label\">Built</span> <span class=\"ui-ring-value\">3</span>"
        ),
        "{known}"
    );
    let program = serde_json::to_string(&live(&page)).expect("JSON");
    assert_eq!(program.matches("\"ring\":true").count(), 2, "{program}");
}

/// A strip (D238) is the ring of the same parts along one bar: the same shares
/// in the same order, the same sum and the same list, on a line instead of a
/// circle. One the page fills holds its track alone, as a ring does.
#[test]
fn a_strip_is_a_ring_along_one_bar() {
    let page = page_of("rings", &same);
    let of = |id: &str| element(&page, id, "</ul>").to_string();
    let (ring, strip) = (of("rings.status"), of("rings.statusBar"));
    assert!(
        strip.starts_with(
            "<div id=\"rings.statusBar\" aria-label=\"parts\" \
             class=\"ui-ring ui-strip kit-parts-bar\" role=\"group\">"
        ),
        "{strip}"
    );
    assert!(!strip.contains("<circle "), "{strip}");
    let shares = |drawn: &str, mark: &str| -> Vec<Vec<String>> {
        drawn
            .split(mark)
            .filter(|m| m.contains("ui-ring-arc"))
            .map(|m| {
                ["stroke-dasharray", "stroke-dashoffset", "data-tone"]
                    .map(|name| {
                        let from = m.split(&format!("{name}=\"")).nth(1).unwrap_or_default();
                        from.split('"').next().unwrap_or_default().to_string()
                    })
                    .to_vec()
            })
            .collect()
    };
    assert_eq!(shares(&strip, "<path ").len(), 3, "{strip}");
    assert_eq!(shares(&strip, "<path "), shares(&ring, "<circle "));
    let texts = |drawn: &str| {
        let from = drawn.find("<p class=\"ui-ring-total\">").expect("the sum");
        drawn[from..].replace("rings.statusBar.", "rings.status.")
    };
    assert_eq!(texts(&strip), texts(&ring));
    let live = element(&page, "rings.answer.visitsBar", "</ul>");
    assert_eq!(live.matches("<path ").count(), 1, "{live}");
    assert!(live.contains("class=\"ui-ring-track\""), "{live}");
}

/// The names in a text from the data (D237) are code. A text that is known
/// when the page is built holds them, and the runtime writes the others: the
/// binding is the whole text.
#[test]
fn the_names_in_a_text_are_code() {
    let files = rendered(&model("past", &same)).expect("the pages");
    let page = file(&files, "names.html");
    assert_eq!(
        element(page, "names.known", "</p>"),
        "<p id=\"names.known\">Run <code>spec fmt</code> before <code>spec check</code>, not \
         &lt;b&gt;after&lt;/b&gt;.</p>"
    );
    let live = live(page);
    let names: Vec<_> = live["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter_map(|b| b.get("names"))
        .collect();
    assert_eq!(names.len(), 1, "{names:?}");
    assert_eq!(names[0][0]["x"]["p"][1], "name", "{names:?}");
}

/// Only a run that reads a value has names in it: a text the author writes
/// says itself what is code.
#[test]
#[should_panic(expected = "inline == Names implies form == Binding")]
fn a_literal_run_has_no_names_in_it() {
    model("past", &|name, text| match name {
        "names.spec" => replaced(
            text,
            "    literal = \": \"\n",
            "    literal = \": \"\n    inline = Names\n",
        ),
        _ => text,
    });
}

/// The past of a figure (D219) known when the page is built holds its path
/// and says its values: a gap breaks the line, one point is a dash, equal
/// points a level line, and a figure without a value of its past stands
/// alone. One the page reads is marked for the runtime.
#[test]
fn the_past_of_a_figure_is_a_line_behind_it() {
    let page = page_of("past", &same);
    let line = |figure: &str| element(&page, &format!("past.known.{figure}.line"), "</div>");
    let load = line("load");
    assert!(load.contains("class=\"ui-line kit-kpi-line\""), "{load}");
    assert!(load.contains("role=\"img\""), "{load}");
    assert!(load.contains("<svg aria-hidden=\"true\""), "{load}");
    let says = |figure: &str| {
        let line = line(figure);
        let at = line.find("aria-label=\"").expect("a text") + 12;
        line[at..at + line[at..].find('"').expect("its end")].to_string()
    };
    assert_eq!(says("load"), "First 310, last 412, lowest 310, highest 412");
    assert_eq!(says("gaps"), "First 80, last 96, lowest 60, highest 120");
    assert_eq!(says("single"), "First 7, last 7, lowest 7, highest 7");
    assert_eq!(says("balance"), "Von 2.0 bis -3.5, zwischen -8.0 und 2.0");
    let path = |figure: &str| {
        let line = line(figure);
        let at = line.find(" d=\"").expect("a path") + 4;
        line[at..at + line[at..].find('"').expect("its end")].to_string()
    };
    assert_eq!(path("gaps"), "M0 667L40 0M160 1000L200 400");
    assert_eq!(path("single"), "M194 500h6");
    assert_eq!(path("level"), "M0 500L100 500L200 500");
    assert_eq!(path("balance"), "M0 0L67 325L133 1000L200 550");
    let none = line("none");
    assert!(none.contains(" hidden=\"\""), "{none}");
    assert!(
        !none.contains("aria-label") && !none.contains("<path"),
        "{none}"
    );
    let program = serde_json::to_string(&live(&page)).expect("JSON");
    assert_eq!(program.matches("\"line\":{").count(), 1, "{program}");
}

/// A unit names the scope of a Query, the points a component takes and a
/// system of the model as text alone, so spec leaves these types out of what
/// it gives the writer of a page on an installed package. The page is the same without them, and a type of
/// one of these names with other fields is refused.
#[test]
fn the_types_the_writer_names_itself_need_no_declaration() {
    let whole = page_of("past", &same);
    let own = [
        "ui::Loaded",
        "ui::Point",
        "ui::System",
        "ui::DeclaredParameter",
        "ui::Quantity",
    ];
    let mut m = model("past", &same);
    let held = m.types.len();
    m.types.retain(|t| !own.contains(&t.name.as_str()));
    assert_eq!(m.types.len(), held - own.len());
    let files = rendered(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert!(file(&files, "past.html") == whole, "the page differs");
    for (name, field) in [
        ("ui::Loaded", "data"),
        ("ui::Point", "at"),
        ("ui::System", "parameters"),
        ("ui::DeclaredParameter", "value"),
        ("ui::Quantity", "text"),
    ] {
        let mut m = model("past", &same);
        let decl = m.types.iter_mut().find(|t| t.name == name);
        let fields = &mut decl.expect("a type of the IR").fields;
        fields.retain(|f| f.name != field);
        let refused = rendered(&m).expect_err("another type of that name");
        assert_eq!(refused.code, "ui-web-invalid");
        assert!(
            refused
                .message
                .contains(&format!("the type {name} of this unit"))
                && refused.message.contains(&format!("`{field}`")),
            "{}",
            refused.message
        );
    }
}

/// A path that the declared type of an answer does not have is refused with
/// the path, the type and the name it lacks: the page would show an empty text
/// in its place, draw no line or hold no row (records/console-design.md D226).
#[test]
fn a_path_that_the_answer_does_not_have_is_refused_by_name() {
    for (from, to, why) in [
        (
            "visits.data.now",
            "visits.data.later",
            "`visits.data` is a shop::Visits, which declares no field `later`",
        ),
        (
            "visits.data.past",
            "visits.data.gone",
            "`visits.data` is a shop::Visits, which declares no field `gone`",
        ),
        (
            "visits.data.pages",
            "visits.data.sites",
            "`visits.data` is a shop::Visits, which declares no field `sites`",
        ),
        (
            "page.visits",
            "page.reads",
            "`page` is a shop::Loaded, which declares no field `reads`",
        ),
        (
            "page.visits",
            "page.visits.first",
            "`page.visits` is a Natural, which is no record, so it has no field `first`",
        ),
        (
            "visits.data.now",
            "visits.data.pages.visits",
            "`visits.data.pages` is a List<shop::Loaded>, which is no record, so it has no field \
             `visits`",
        ),
        (
            "visits.data.now",
            "visits.answer",
            "`visits` is a ui::Loaded<shop::Visits>, which declares no field `answer`",
        ),
    ] {
        let [from, held] = [from, to].map(|path| format!("\"{path}\""));
        let refused = refusal("past", &move |name, text| {
            if name == "Past.spec" {
                assert!(text.contains(&from), "{from}");
                text.replace(&from, &held)
            } else {
                text
            }
        });
        assert!(
            refused.contains(&format!("`{to}`: {why}")) && refused.starts_with("ui-web-invalid"),
            "{refused}"
        );
    }
}

/// Points of a type no line can be drawn of are refused by the field.
#[test]
fn points_without_a_time_or_a_number_are_refused_by_name() {
    let refused = |from: &'static str, to: &'static str| {
        refusal("past", &move |name, text| {
            if name == "model.spec" && text.contains(from) {
                text.replacen(from, to, 1)
            } else {
                text
            }
        })
    };
    let truth = refused(
        "type Visit {\n    at : Text\n    value : Option<Natural>",
        "type Visit {\n    at : Text\n    value : Bool",
    );
    assert!(
        truth.contains(
            "the field `value` of shop::Visit is a Bool: a line takes a Text, a Natural, a Decimal, a Duration, a Value"
        ),
        "{truth}"
    );
    let none = refused(
        "type Visit {\n    at : Text\n    value : Option<Natural>",
        "type Visit {\n    day : Text\n    value : Option<Natural>",
    );
    assert!(
        none.contains("shop::Visit declares no field `at` of ui::Point"),
        "{none}"
    );
    let time = refused("at = \"2026-03-01\"", "at = \"yesterday\"");
    assert!(
        time.contains("the point's time \"yesterday\" is no number, no duration, no date and no time with its zone"),
        "{time}"
    );
}

/// A line has its points and its message, and only a line has points.
#[test]
fn a_line_without_its_parts_and_points_of_another_kind_are_refused_by_name() {
    for (from, to, why) in [
        (
            "    points = kitKpiLine_n0_points\n",
            "",
            "a Line needs its points (`points`)",
        ),
        (
            "    kind = Line\n",
            "    kind = Column\n",
            "points belong to a Line",
        ),
        (
            "    messages = [kitKpiLine_n0_pastMessage]\n",
            "    messages = []\n",
            "`past`",
        ),
    ] {
        let refused = refusal("past", &move |name, text| {
            if name == "KpiLine.spec" {
                replaced(text, from, to)
            } else {
                text
            }
        });
        assert!(refused.contains(why), "{refused}");
    }
}

/// The texts of a figure stand on the line of its past at 4.5:1 in each mode
/// (D219): a theme below that is refused by its two tokens.
#[test]
fn a_line_too_strong_for_the_texts_on_it_is_refused() {
    for (from, to, mode) in [
        (
            "red = 48\n    green = 65\n    blue = 92",
            "red = 54\n    green = 73\n    blue = 102",
            "dark",
        ),
        (
            "red = 207\n    green = 216\n    blue = 228",
            "red = 202\n    green = 212\n    blue = 225",
            "light",
        ),
    ] {
        let why = refusal("past", &move |name, text| {
            if name == "theme.spec" {
                replaced(text, from, to)
            } else {
                text
            }
        });
        assert!(why.contains("figure-line") && why.contains(mode), "{why}");
    }
}

/// A part stands in a ring, and a ring is named.
#[test]
fn a_part_of_no_ring_and_a_ring_without_a_name_are_refused_by_name() {
    let with = |unit: &'static str, from: &'static str, to: &'static str| {
        refusal("rings", &move |name, text| {
            if name == unit {
                replaced(text, from, to)
            } else {
                text
            }
        })
    };
    let alone = with("RingChart.spec", "    kind = Ring\n", "    kind = Column\n");
    assert!(
        alone.contains("a RingPart is a child of a Ring or a Strip"),
        "{alone}"
    );
    let bar = with(
        "RingSlice.spec",
        "    kind = RingPart\n",
        "    kind = Bar\n",
    );
    assert!(
        bar.contains("a Bar in a ring or a strip, which holds elements of the kind RingPart"),
        "{bar}"
    );
}

/// The views of a map (D183) and their hubs (D182): each part has a view
/// whose anchor its links name, the nodes before its center are the parts it
/// needs and the ones after it those that need it, and a side without nodes
/// holds an empty list, which the style sheet hides.
#[test]
fn each_view_is_the_target_of_the_links_that_name_it() {
    let page = page_of("hub", &same);
    let nodes = |part: &str, side: &str| {
        element(
            &page,
            &format!("neighbours.body.map.parts.{part}.part.hub.{side}.nodes"),
            "</ul>",
        )
        .split("<a ")
        .skip(1)
        .map(|a| {
            let href = a.split("href=\"#").nth(1).and_then(|h| h.split('"').next());
            let href = href.expect("the anchor of a node").to_string();
            assert!(page.contains(&format!(" id=\"{href}\"")), "{href}");
            a[a.find('>').expect("its tag") + 1..a.find("</a>").expect("its end")].to_string()
        })
        .collect::<Vec<_>>()
    };
    assert_eq!(nodes("engine", "needs"), ["Frame", "Tank"]);
    assert_eq!(nodes("engine", "users"), ["Cart"]);
    assert_eq!(nodes("frame", "needs"), Vec::<String>::new());
    assert_eq!(nodes("frame", "users"), ["Engine", "Tank", "Cart"]);
    assert_eq!(page.matches("class=\"Column kit-view\"").count(), 5);
}

/// A menu (D183) is what its control says, whatever its look: the mark the
/// runtime closes it by stands on a component of any variant, a disclosure
/// that is no menu has none, and a menu without a label is refused by name.
#[test]
fn a_menu_is_marked_by_its_control() {
    let with = |from: &'static str, to: &'static str| {
        move |name: &str, text: String| {
            if name == "Menu.spec" {
                replaced(text, from, to)
            } else {
                text
            }
        }
    };
    let look = "    literal = \"kit-menu\"\n";
    let page = page_of("hub", &with(look, "    literal = \"own-look\"\n"));
    assert_eq!(
        page.matches("class=\"Column ui-disclosure ui-menu own-look\"")
            .count(),
        1,
        "{page}"
    );
    let control = "    control = Menu\n";
    let page = page_of("hub", &with(control, "    control = Disclosure\n"));
    assert!(!page.contains("ui-menu"), "{page}");
    let unnamed = refusal("hub", &with("    label = kitMenu_n0_label\n", ""));
    assert!(unnamed.contains("a Menu needs a label"), "{unnamed}");
}

/// The banner of a site's page (D184) holds the brand as the page's first
/// heading's sibling, the links, the page's own marked, and a pill with its
/// icon.
#[test]
fn the_banner_of_a_site_marks_the_page_it_stands_on() {
    let page = page_of("site", &same);
    let top = element(&page, "front.top", "</header>");
    assert!(
        element(top, "front.top.nav.front", "</a>").contains(" aria-current=\"page\""),
        "{top}"
    );
    assert!(!element(top, "front.top.nav.shelves", "</a>").contains("aria-current"));
    let pill = element(top, "front.top.access", "</p>");
    assert!(pill.contains("class=\"Row kit-pill\""), "{pill}");
    assert!(pill.contains("<svg "), "{pill}");
}

/// A row that opens (D186): its head is the summary, whose texts are phrases,
/// and what follows it is the body.
#[test]
fn a_row_opens_by_its_head() {
    let page = page_of("rows", &same);
    let row = element(&page, "site.body.loans.rows.grammar.loan", "</details>");
    assert!(row.contains("<summary"), "{row}");
    let head = element(
        &page,
        "site.body.loans.rows.grammar.loan.head",
        "</summary>",
    );
    assert!(!head.contains("<p") && !head.contains("<div"), "{head}");
    assert!(head.contains(">A short grammar</span>"), "{head}");
    assert!(head.contains("data-tone=\"error\""), "{head}");
    let body = row.split("</summary>").nth(1).expect("the body");
    assert!(
        body.starts_with("<div class=\"ui-disclosure-body\">"),
        "{body}"
    );
    assert!(body.contains(">Kept as grammar</p>"), "{body}");
    assert_eq!(
        page.matches("<details").count(),
        4,
        "each loan and the help"
    );
}

/// A Disclosure is open at first where the page says so (D241), and closed
/// else; from then on it is the person's.
#[test]
fn a_fold_is_open_at_first_where_the_page_says_so() {
    let page = page_of("rows", &same);
    let folds: Vec<&str> = page
        .split("<details ")
        .skip(1)
        .map(|rest| &rest[..rest.find('>').expect("the end of the tag")])
        .collect();
    let open: Vec<&&str> = folds.iter().filter(|t| t.ends_with(" open")).collect();
    assert_eq!((folds.len(), open.len()), (4, 1), "{folds:?}");
    assert!(open[0].contains("id=\"site.body.loans.help\""), "{open:?}");

    let with = |unit: &str, from: &str, to: &str| {
        refusal("rows", &|name, text| {
            if name == unit {
                replaced(text, from, to)
            } else {
                text
            }
        })
    };
    let elsewhere = with("Disclosure.spec", "    control = Disclosure\n", "");
    assert!(
        elsewhere.contains("open at first (`opened`) belongs to a Disclosure"),
        "{elsewhere}"
    );
    let words = with(
        "Disclosure.spec",
        "    expression = \"opened\"\n    dependencies = [\"opened\"]\n",
        "    expression = \"label\"\n    dependencies = [\"label\"]\n",
    );
    assert!(words.contains("is open at first (`opened`) is"), "{words}");
}

/// A Disclosure has one summary, its label or the first part it holds, and
/// nothing in a summary answers a press of its own.
#[test]
fn a_summary_out_of_place_is_refused_by_name() {
    let with = |unit: &str, from: &str, to: &str| {
        refusal("rows", &|name, text| {
            if name == unit {
                replaced(text, from, to)
            } else {
                text
            }
        })
    };
    let none = with("RowHead.spec", "    control = Summary\n", "");
    assert!(
        none.contains("a Disclosure needs a label or a Summary as its first part"),
        "{none}"
    );
    let alone = with("OpenRow.spec", "    control = Disclosure\n", "");
    assert!(
        alone.contains("a Summary is the first part of a Disclosure"),
        "{alone}"
    );
    let status = with(
        "Badge.spec",
        "    role = Paragraph\n",
        "    role = Status\n",
    );
    assert!(
        status.contains("a Summary holds texts, headings and pictures, no control, status or code"),
        "{status}"
    );
}

/// Rows and their filters (D187): a filter is a group of radios, the first
/// one chosen, a row's texts carry their facet, and the live program holds the
/// message of the count, which the runtime fills.
#[test]
fn a_filter_chooses_rows_by_the_texts_they_show() {
    let page = page_of("filter", &same);
    let floor = element(&page, "site.body.books.list.floor", "</fieldset>");
    assert!(floor.contains(" data-filter=\"floor\""), "{floor}");
    assert!(floor.contains("<legend>Floor</legend>"), "{floor}");
    assert_eq!(floor.matches("type=\"radio\"").count(), 3, "{floor}");
    assert_eq!(floor.matches(" checked").count(), 1, "{floor}");
    assert!(floor.contains("value=\"\""), "{floor}");
    assert!(floor.contains("value=\"Lower\""), "{floor}");
    let row = element(&page, "site.body.books.list.rows.atlas.book", "</details>");
    assert_eq!(row.matches("data-facet=\"floor\"").count(), 1, "{row}");
    assert_eq!(row.matches("data-facet=\"subject\"").count(), 2, "{row}");
    let program = serde_json::to_string(&live(&page)).expect("JSON");
    assert_eq!(program.matches("\"filtered\":true").count(), 1, "{program}");
    assert!(
        program.contains("\"shown\":[{\"ph\":\"shown\"},\" of \",{\"ph\":\"total\"},\" books\"]"),
        "{program}"
    );
}

/// A button copies a text and says so beside it (D239): the text and the two
/// messages stand in the live program, the place of what it says is empty.
#[test]
fn a_button_copies_its_text_and_says_so() {
    let page = page_of("filter", &same);
    let copy = element(
        &page,
        "site.body.books.list.rows.atlas.book.copy",
        "</span></span>",
    );
    assert!(copy.contains("class=\"ui-copy kit-copy\""), "{copy}");
    assert!(
        copy.contains("<button type=\"button\">Copy the name</button>"),
        "{copy}"
    );
    assert!(
        copy.contains("<span class=\"ui-copy-note\" role=\"status\"></span>"),
        "{copy}"
    );
    let program = live(&page);
    let copies: Vec<&serde_json::Value> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("copy").is_some())
        .collect();
    assert_eq!(copies.len(), 4, "one for each book");
    assert_eq!(copies[0]["copy"], serde_json::json!("atlas"));
    assert_eq!(
        copies[0]["messages"],
        serde_json::json!({
            "copied": ["Copied"],
            "refused": ["Not copied: ", { "ph": "text" }],
        })
    );
}

/// The options of a build that names `given`, with the resources of `m`.
fn options_of(m: &Model, given: &[(&str, &str)]) -> Options {
    let given = given
        .iter()
        .map(|(name, value)| (name.to_string(), value.to_string()))
        .collect();
    Options {
        resources: common::resources(m),
        ..Options::of(&given).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
    }
}

/// The page of `piece` written as a single file (D104) with the options
/// `given`, held byte for byte to the file `name` of
/// tests/golden/single-file/, whose files the browser tests open.
fn held_as_a_single_file(piece: &str, name: &str, given: &[(&str, &str)]) -> String {
    let m = model(piece, &same);
    let options = Options {
        output: ui_web::Output::SingleFile,
        ..options_of(&m, given)
    };
    let files =
        ui_web::render_with(&m, &options).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let page = format!("{piece}.html");
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, [page.as_str()]);
    let single = file(&files, &page);
    let out = root().join("build/writers/ui-web/single-file");
    std::fs::create_dir_all(&out).expect("the review directory");
    std::fs::write(out.join(name), single).expect("a file written for review");
    let golden = root()
        .join("writers/ui-web/tests/golden/single-file")
        .join(name);
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::write(&golden, single).expect("the golden file");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden single file");
    assert!(
        *single == expected,
        "the single file differs from tests/golden/single-file; see build/writers/ui-web/single-file"
    );
    single.to_string()
}

/// Filters read the rows the page shows and call nothing, so a page whose
/// only live parts they are is written as a single file.
#[test]
fn a_page_with_filters_is_written_as_a_single_file() {
    let single = held_as_a_single_file("filter", "filter.html", &[]);
    assert_eq!(live(&single), live(&page_of("filter", &same)));
}

/// A page that calls its service is written as a single file with the
/// answers recorded for it (D211): its program is the site's and the answers,
/// each by the method and the path of its request.
#[test]
fn a_page_with_recorded_answers_is_written_as_a_single_file() {
    let recording = [("recorded", "recorded::parcelAnswers")];
    let single = held_as_a_single_file("recorded", "recorded.html", &recording);
    let mut program = live(&single);
    let answers = program["recorded"].take();
    let requests: Vec<&String> = answers.as_object().expect("the answers").keys().collect();
    assert_eq!(
        requests,
        [
            "GET api/parcels",
            "GET api/parcels/P%201/note",
            "POST api/parcels/close"
        ]
    );
    assert_eq!(answers["GET api/parcels"][0], 200);
    assert_eq!(answers["POST api/parcels/close"][0], 409);
    let mut site = live(&page_of("recorded", &same));
    site["recorded"] = serde_json::Value::Null;
    assert_eq!(program, site);
}

/// The page of `piece` with the options `given`, written as a site.
fn page_with(piece: &str, given: &[(&str, &str)]) -> String {
    let m = model(piece, &same);
    let files = ui_web::render_with(&m, &options_of(&m, given))
        .unwrap_or_else(|r| panic!("{piece}: {}: {}", r.code, r.message));
    file(&files, &format!("{piece}.html")).to_string()
}

/// A page served below a folder names the address its data is read from
/// (D216): its live program holds the address and nothing else of the page
/// changes. A page of one file does the same, which the browser test
/// recorded.spec.mjs serves. A page that sends no request holds no address.
#[test]
fn a_page_names_the_address_its_data_is_read_from() {
    let without = page_with("recorded", &[]);
    assert!(live(&without).get("data").is_none());
    for address in ["/", "/svc/", "/a-b/v1.2/~me_/"] {
        let named = page_with("recorded", &[("data", address)]);
        let stated = format!("\"data\":\"{address}\",");
        assert_eq!(named.matches(&stated).count(), 1, "{address}");
        assert_eq!(named.replacen(&stated, "", 1), without, "{address}");
    }
    let single = held_as_a_single_file("recorded", "below.html", &[("data", "/")]);
    let mut site = live(&without);
    site["data"] = "/".into();
    assert_eq!(live(&single), site);
    let recording = ("recorded", "recorded::parcelAnswers");
    for (piece, given) in [("filter", vec![]), ("recorded", vec![recording])] {
        let mut named = given.clone();
        named.push(("data", "/"));
        assert_eq!(
            page_with(piece, &named),
            page_with(piece, &given),
            "{piece}"
        );
    }
}

/// The address is one of the server that serves the page, whole segments
/// from its root on: another server's, a relative one and one that goes up
/// are refused by name.
#[test]
fn an_address_of_the_data_that_is_none_of_the_pages_server_is_refused_by_name() {
    for address in [
        "",
        "api/",
        "../",
        "/svc",
        "//host/",
        "https://example.org/",
        "/a/../b/",
        "/./",
        "/a//b/",
        "/a b/",
        "/a%2Fb/",
        "/a/?b/",
    ] {
        let given = [("data".to_string(), address.to_string())].into();
        let refused = Options::of(&given).expect_err(address);
        assert_eq!(refused.code, "ui-web-invalid");
        assert!(
            refused.message.contains(&format!(
                "the option `data` is `{address}`: it is an address on the server of the page"
            )),
            "{address}: {}",
            refused.message
        );
    }
}

/// The page answers the query of its own times (D212) by itself, so nothing
/// of a request stands beside it.
#[test]
fn the_times_of_a_page_take_nothing_of_a_request() {
    for beside in ["after = [parcelCloseUse]", "refresh = 2s", "timeout = 2s"] {
        let refused = refusal("recorded", &|name, text| {
            if name == "transport.spec" {
                let answer = "    answer = \"ui::PageTimes\"\n";
                replaced(text, answer, &format!("{answer}    {beside}\n"))
            } else {
                text
            }
        });
        assert!(
            refused.contains("beside the times a page measures"),
            "{beside}: {refused}"
        );
    }
}

/// A filter names its facet and stands beside its rows.
#[test]
fn a_filter_without_its_facet_or_its_rows_is_refused_by_name() {
    let with = |unit: &str, from: &str, to: &str| {
        refusal("filter", &|name, text| {
            if name == unit {
                replaced(text, from, to)
            } else {
                text
            }
        })
    };
    let alone = with("Filtered.spec", "    control = Filtered\n", "");
    assert!(
        alone.contains("a Filter stands in a Filtered, beside the rows it is about"),
        "{alone}"
    );
    let unnamed = with(
        "Bookshelf.spec",
        "bookshelf_n9_a_facet : Argument {\n    parameter = \"facet\"\n    form = Literal\n    literal = \"subject\"",
        "bookshelf_n9_a_facet : Argument {\n    parameter = \"facet\"\n    form = Literal\n    literal = \"a subject\"",
    );
    assert!(
        unnamed.contains("a facet is named by letters, digits and `-`"),
        "{unnamed}"
    );
}

/// Rows have one filter for each facet (D187): the choice of a second one
/// would replace the first one's, so the writer refuses it by the facet, be
/// the two written one by one, by a repetition of the model's records or by
/// one the page fills when it runs.
#[test]
fn a_second_filter_of_a_facet_is_refused_by_name() {
    type Edit = fn(String) -> String;
    let cases: [(&str, &str, &str, Edit); 3] = [
        ("filter", "Bookshelf.spec", "floor", |text| {
            let facet = "bookshelf_n9_a_facet : Argument {\n    parameter = \"facet\"\n    form = Literal\n    literal = \"subject\"";
            replaced(text, facet, &facet.replace("subject", "floor"))
        }),
        ("filter", "Bookshelf.spec", "subject", |text| {
            let content = "    content = [bookshelf_n5, bookshelf_n9, ";
            replaced(text, content, &content.replace("n9", "each"))
                + "\nbookshelf_each : Body {\n    form = Repeat\n    repeat = bookshelf_each_repeat\n}\n\n\
                   bookshelf_each_repeat : Repeat {\n    collection = bookshelf_n16_of\n    \
                   item = \"b\"\n    key = bookshelf_key_r\n    body = bookshelf_n9\n}\n"
        }),
        ("runs", "Runs.spec", "state", |text| {
            let text = replaced(
                text,
                "    component = ui::kit::kitFieldTable\n    arguments = [runs_n22_a_id, runs_n22_a_label]",
                "    component = ui::kit::kitFiltered\n    arguments = [runs_n22_a_id]",
            );
            replaced(
                text,
                "    component = ui::kit::kitInline\n    arguments = [runs_n24_a_id]",
                "    component = ui::kit::kitFilter\n    arguments = [runs_n24_a_id, runs_facet, runs_label]",
            ) + "\nruns_facet : Argument {\n    parameter = \"facet\"\n    form = Literal\n    \
                 literal = \"state\"\n}\n\nruns_label : Argument {\n    parameter = \"label\"\n    \
                 form = Literal\n    literal = \"State\"\n}\n"
        }),
    ];
    for (piece, unit, facet, edit) in cases {
        let refused = refusal(piece, &|name, text| {
            if name == unit { edit(text) } else { text }
        });
        assert!(refused.starts_with("ui-web-invalid: "), "{refused}");
        assert!(
            refused.contains(&format!(
                "a second Filter of the facet `{facet}` in a Filtered"
            )),
            "{refused}"
        );
    }
}

/// A list the model asks for has no default, so the writer refuses a record
/// that leaves it out, by the field, and shows no empty text in its place
/// (D198).
#[test]
fn a_text_without_its_runs_is_refused_by_name() {
    let refused = refusal("filter", &|name, text| {
        if name != "Bookshelf.spec" {
            return text;
        }
        let start = text.find(" : TextRuns {\n    runs = [").expect("a text");
        let runs = start + " : TextRuns {\n".len();
        let end = runs + text[runs..].find("]\n").expect("its runs") + 2;
        format!("{}{}", &text[..runs], &text[end..])
    });
    assert!(refused.starts_with("ui-web-invalid: "), "{refused}");
    assert!(refused.contains("ui::TextRuns `"), "{refused}");
    assert!(refused.contains("field `runs` is absent"), "{refused}");
}

/// The keys of an order: an expression and whether it descends.
type Keys = &'static [(&'static str, bool)];

/// The bookshelf's page whose argument `books` is in order by `keys`.
fn ordered(keys: Keys) -> impl Fn(&str, String) -> String {
    move |_: &str, text: String| {
        let from = "    parameter = \"books\"\n    form = Instances\n";
        if !text.contains(from) {
            return text;
        }
        let names: Vec<String> = (0..keys.len()).map(|i| format!("key{i}")).collect();
        let to = format!("{from}    order = [{}]\n", names.join(", "));
        let mut out = replaced(
            replaced(text, from, &to),
            "use ui::{Argument, Page}",
            "use ui::{Argument, Binding, OrderKey, Page}",
        );
        for (name, (expression, descending)) in names.iter().zip(keys) {
            out.push_str(&format!(
                "\n{name} : OrderKey {{\n    by = {name}_v\n    descending = {descending}\n}}\n\n\
                 {name}_v : Binding {{\n    expression = \"{expression}\"\n    \
                 dependencies = [\"record\"]\n}}\n"
            ));
        }
        out
    }
}

/// The keys of an argument put its records in order (D189), whatever the
/// records are about: a key is a field of one record or a test of it. The
/// first key decides, the next one among the records equal by it, and the
/// model's order among the rest, also where a key descends.
#[test]
fn the_keys_of_an_argument_put_its_records_in_order() {
    let cases: [(Keys, [&str; 4]); 5] = [
        (
            &[("record.title", true)],
            ["streets", "songs", "ferries", "atlas"],
        ),
        (
            &[("record.floor == Upper", true)],
            ["ferries", "songs", "streets", "atlas"],
        ),
        (
            &[("record.floor == Upper", false), ("record.title", true)],
            ["atlas", "streets", "songs", "ferries"],
        ),
        (
            &[("count(record.subjects)", false)],
            ["ferries", "songs", "streets", "atlas"],
        ),
        (
            &[("count(record.subjects)", true), ("record.title", false)],
            ["atlas", "ferries", "songs", "streets"],
        ),
    ];
    for (keys, rows) in cases {
        let page = page_of("filter", &ordered(keys));
        let at = rows.map(|id| {
            page.find(&format!(" id=\"site.body.books.list.rows.{id}.book\""))
                .unwrap_or_else(|| panic!("{keys:?}: no row {id}"))
        });
        assert!(at.is_sorted(), "{keys:?}: {rows:?} at {at:?}");
    }
}

/// A key that puts no record in order is refused by name (D189): a member
/// of a closed set, a list, and a member the field's type does not declare.
#[test]
fn a_key_that_orders_nothing_is_refused_by_name() {
    let nothing = "is no Boolean, text, natural, decimal or duration, so it puts no record of the \
                   argument `books` in order";
    let cases: [(Keys, &str); 3] = [
        (&[("record.floor", false)], nothing),
        (
            &[("record.title", false), ("record.subjects", true)],
            nothing,
        ),
        (
            &[("record.floor == Uper", false)],
            "`Uper` is no member of library::Floor, the type of `record.floor`: Lower, Upper",
        ),
    ];
    for (keys, says) in cases {
        let refused = refusal("filter", &ordered(keys));
        assert!(refused.starts_with("ui-web-invalid: "), "{refused}");
        assert!(refused.contains(says), "{says}\n{refused}");
    }
}

/// Only an argument of the form Instances has records to put in order
/// (D189): on another form the writer refuses the order, as the model's check
/// does. No checked source holds one there, so the argument is given its
/// order, and the page's its form, after the check.
#[test]
fn an_order_on_an_argument_without_records_is_refused_by_name() {
    for (argument, form) in [
        ("filter::bookshelf_n9_a_label", "Literal"),
        ("filter::bookshelfPage_books", "Record"),
    ] {
        let mut m = model("filter", &ordered(&[("record.title", false)]));
        let argument = m
            .instances
            .iter_mut()
            .find(|i| i.name == argument)
            .unwrap_or_else(|| panic!("no instance {argument}"));
        argument
            .values
            .retain(|a| a.field != "form" && a.field != "order");
        argument.values.push(Assignment {
            field: "form".into(),
            value: Value::Member { name: form.into() },
        });
        argument.values.push(Assignment {
            field: "order".into(),
            value: Value::List {
                items: vec![Value::Ref {
                    name: "filter::key0".into(),
                }],
            },
        });
        match rendered(&m) {
            Ok(_) => panic!("{form}: written"),
            Err(r) => {
                assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
                assert!(
                    r.message
                        .contains(&format!("an argument of form {form} holds `order`")),
                    "{}",
                    r.message
                );
            }
        }
    }
}

/// A button in no form (D188) is a button of the type `button` that carries
/// its action and its arguments, named by the label of its row; the page
/// holds no form.
#[test]
fn a_button_outside_a_form_carries_its_action() {
    let page = page_of("runs", &same);
    assert!(!page.contains("<form"), "{page}");
    let program = serde_json::to_string(&live(&page)).expect("JSON");
    assert_eq!(program.matches("\"press\":").count(), 1, "{program}");
    assert_eq!(page.matches("<button ").count(), 1, "{page}");
    assert!(page.contains(" type=\"button\""), "{page}");
    assert!(!program.contains("\"submit\":"), "{program}");
}

/// The last value of a row takes the grey of a value through a rule that
/// yields to any color of its own, so a badge keeps the ink of its tone.
#[test]
fn a_badge_at_the_end_of_a_row_keeps_its_tone() {
    let page = page_of("runs", &same);
    for tone in ["ok", "info", "warn", "error"] {
        let badge = element(&page, &format!("runs.tones.{tone}.value"), "</p>");
        assert!(badge.contains(&format!("data-tone=\"{tone}\"")), "{badge}");
    }
    for (selector, body) in ui_web::STYLE
        .split('}')
        .filter_map(|rule| rule.rsplit_once('{'))
    {
        let selector = selector.rsplit("*/").next().unwrap_or(selector).trim();
        assert!(
            !(selector.contains(".kit-rows > li > .kit-inline > :")
                && body.split(';').any(|d| d.trim().starts_with("color:")))
                || selector.starts_with(":where("),
            "{selector} colors a value over its own color"
        );
    }
}
