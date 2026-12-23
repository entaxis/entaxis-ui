//! The component files of UI 0.6.x (records/old-page-reader.md): the pages of
//! an invented lending library, writers/fixtures/old/, read into units that
//! check with the functions they call and the data they show.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use serde_json::json;
use spec_check::{SourceFile, check_sources};
use spec_model::v2::Model;
use spec_protocol::{File, ReaderAnswer, Status};
use ui_reader::v4::{PROTOCOL, ReaderRequest};

const OLD: &str = "writers/fixtures/old";
const LEAVE: &str = "Star,datetime,script,title";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The files of `dir` whose names end with `end`.
fn files(dir: &str, end: &str) -> Vec<File> {
    let entries = std::fs::read_dir(root().join(dir)).unwrap_or_else(|e| panic!("{dir}: {e}"));
    let mut out: Vec<File> = entries
        .map(|e| e.expect("an entry").path())
        .filter(|p| {
            p.to_str()
                .is_some_and(|p| p.ends_with(end) && !p.ends_with("/.spec"))
        })
        .map(|p| File {
            path: format!(
                "{dir}/{}",
                p.file_name().expect("a name").to_str().expect("UTF-8")
            ),
            text: std::fs::read_to_string(&p).expect("a text"),
        })
        .collect();
    out.sort_by(|a, b| a.path.cmp(&b.path));
    out
}

fn file(path: &str) -> File {
    let text = std::fs::read_to_string(root().join(path)).expect("a text");
    let path = path.to_string();
    File { path, text }
}

fn check(units: &[File]) -> Model {
    let sources: Vec<SourceFile> = units
        .iter()
        .map(|f| SourceFile {
            name: f.path.clone(),
            text: f.text.clone(),
        })
        .collect();
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{d:?}"))
        .collect();
    assert!(errors.is_empty(), "{errors:#?}");
    checked.systems.expect("a model of systems/2")
}

fn read(inputs: Vec<File>, leave: &str) -> ReaderAnswer {
    let mut options = BTreeMap::from([("package".to_string(), "shelf".to_string())]);
    if !leave.is_empty() {
        options.insert("leave".to_string(), leave.to_string());
    }
    let texts = file(&format!("{OLD}/shelf-texts.spec"));
    ui_reader::v4::read(&ReaderRequest {
        protocol: PROTOCOL.to_string(),
        contribution: "reader".to_string(),
        plugin: "jsx".to_string(),
        options,
        inputs,
        model: Some(check(&[texts])),
    })
}

/// One component file `Card.jsx` of the package `shelf`, its arguments and its
/// markup.
fn card(args: &str, markup: &str) -> File {
    let args: String = args
        .split_whitespace()
        .map(|name| match name {
            "children" => "  children: html\n".to_string(),
            name => format!("  {name}: any\n"),
        })
        .collect();
    let args = match args.as_str() {
        "" => args,
        _ => format!("args:\n{args}"),
    };
    File {
        path: "Card.jsx".to_string(),
        text: format!("---\npackage: shelf\nsummary: A card.\n{args}---\n{markup}\n"),
    }
}

fn unit<'a>(answer: &'a ReaderAnswer, path: &str) -> &'a str {
    let problems: Vec<_> = answer.diagnostics.iter().map(|d| &d.message).collect();
    let unit = answer.units.iter().find(|u| u.path == path);
    &unit
        .unwrap_or_else(|| panic!("no {path}: {problems:#?}"))
        .text
}

/// The lines of the function `cardView` and of its struct.
fn view(args: &str, markup: &str) -> String {
    let answer = read(vec![card(args, markup)], "");
    let text = unit(&answer, "view.spec");
    let at = text.find("struct Card").expect("the struct of the card");
    text[at..].to_string()
}

fn refused(args: &str, markup: &str) -> Vec<String> {
    let answer = read(vec![card(args, markup)], "");
    assert!(answer.units.is_empty(), "a refused file gives no unit");
    answer.diagnostics.into_iter().map(|d| d.message).collect()
}

#[test]
fn the_pages_of_the_old_line_become_units_that_check() {
    let answer = read(files(OLD, ".jsx"), LEAVE);
    let problems: Vec<_> = answer.diagnostics.iter().map(|d| &d.message).collect();
    assert!(problems.is_empty(), "{problems:#?}");
    let paths: Vec<&str> = answer.units.iter().map(|u| u.path.as_str()).collect();
    let named = [
        "BookCard.spec",
        "Figure.spec",
        "Mark.spec",
        "Nothing.spec",
        "ShelfPage.spec",
        "SiteNav.spec",
        "SiteNews.spec",
        "SitePage.spec",
        "Fragment.spec",
        "view.spec",
    ];
    assert_eq!(paths, named);
    let mut units = files(".model", ".spec");
    units.extend(files(OLD, ".spec"));
    units.extend(answer.units.iter().cloned());
    let model = check(&units);
    let problems = answer.provenance_problems_v2(&model, str::to_string);
    assert!(problems.is_empty(), "{problems:#?}");
    for unit in &answer.units {
        let formatted = spec_syntax::format(&unit.path, &unit.text).expect("a unit that parses");
        assert_eq!(formatted, unit.text, "{} is in canonical form", unit.path);
    }
    // What the pages leave out stands in the coverage: by name what the option
    // names.
    let refused: Vec<&str> = answer
        .coverage
        .entries
        .iter()
        .filter(|e| e.status == Status::Refused)
        .filter_map(|e| e.kind.as_deref())
        .collect();
    assert_eq!(
        refused,
        [
            "component:Star",
            "attribute:title",
            "component:Star",
            "attribute:datetime",
            "element:script",
        ]
    );
}

#[test]
fn what_a_page_shows_is_a_field_of_its_values() {
    let view = view(
        "book",
        "<article id={`b-${sh_slug(book.title)}`}>\n  <h2>{book.title}</h2>\n  <If test={book.lent}>\n    \
         <p>{\"Lent to \"}{join_with(book.lent_to, \", \")}</p>\n    <Else>\n      <p>At \
         home</p>\n    </Else>\n  </If>\n</article>",
    );
    assert_eq!(
        view,
        "struct CardView {\n    anchor1: String,\n    title2: String,\n    test3: Bool,\n    \
         lent_to4: String,\n}\n\n/// What the component Card shows.\nfn cardView(book: Any) -> \
         CardView {\n    let test3 = truth(book.lent);\n    CardView {\n        anchor1: \"b-\" + \
         sh_slug(default(book.title, null)),\n        title2: textOf(book.title),\n        test3: test3,\n        \
         lent_to4: if test3 { join_with(default(book.lent_to, null), \", \") } else { \"\" },\n    }\n}\n"
    );
}

#[test]
fn an_item_of_a_repetition_has_values_of_its_own() {
    let view = view(
        "books",
        "<ul>\n  <Each of={books} as=\"b\">\n    <li>{b.title}</li>\n  </Each>\n</ul>",
    );
    assert_eq!(
        view,
        "struct CardRow1 {\n    title2: String,\n}\n\nstruct CardView {\n    list3: \
         List<CardRow1>,\n}\n\n/// What the component Card shows.\nfn cardView(books: Any) -> \
         CardView {\n    CardView {\n        list3: map(itemsOf(books), |b| CardRow1 {\n            \
         title2: textOf(b.title),\n        }),\n    }\n}\n"
    );
}

#[test]
fn what_holds_nothing_goes_and_a_cell_stays() {
    let picture = File {
        path: "Picture.jsx".to_string(),
        text: "---\npackage: shelf\nsummary: A picture.\n---\n<div><svg /></div>\n".to_string(),
    };
    let markup = "<section>\n  <Picture />\n  <table>\n    <tr>\n      <th></th>\n      \
                  <th>Days</th>\n    </tr>\n    <tr>\n      <td><svg /></td>\n      \
                  <td>{book.days}</td>\n    </tr>\n  </table>\n</section>";
    let answer = read(vec![card("book", markup), picture], "svg");
    let card = unit(&answer, "Card.spec");
    assert!(!card.contains("Call "), "{card}");
    assert_eq!(
        card.matches("ui::ElementKind.HeaderCell;").count(),
        2,
        "{card}"
    );
    assert_eq!(card.matches("ui::ElementKind.Cell;").count(), 2, "{card}");
    let mut units = files(".model", ".spec");
    units.push(file(&format!("{OLD}/shelf-texts.spec")));
    units.extend(answer.units.iter().cloned());
    check(&units);
}

#[test]
fn a_component_in_a_sentence_stands_at_its_call() {
    let count = File {
        path: "Count.jsx".to_string(),
        text: format!(
            "---\npackage: shelf\nsummary: {}\nargs:\n  n: any\n---\n<span>There are \
             <b>{{n}}</b> books</span>\n",
            "A count in a sentence. ".repeat(20)
        ),
    };
    let files = vec![card("books", "<p>{Count(len(books))}</p>"), count];
    let ends: BTreeMap<String, usize> = files
        .iter()
        .map(|f| (f.path.clone(), f.text.len()))
        .collect();
    let answer = read(files, "");
    let of_units = answer.provenance.iter().map(|p| &p.source);
    for at in of_units.chain(answer.coverage.entries.iter().map(|e| &e.source)) {
        let end = at.end.expect("a range") as usize;
        assert!(end <= ends[&at.file], "{at}");
    }
    assert!(unit(&answer, "Card.spec").contains("inline: ui::InlineForm.Strong"));
}

#[test]
fn what_the_model_has_no_form_for_is_refused_by_name() {
    let cases = [
        (
            "",
            "<svg><path /></svg>",
            "element:svg: the model has no kind for it; `--option leave=svg` leaves it out",
        ),
        (
            "",
            "<p title=\"more\">A text</p>",
            "attribute:title: no element of the model takes it; `--option leave=title` leaves it out",
        ),
        (
            "",
            "<p><span role=\"img\" aria-label=\"new\" /> A</p>",
            "element:span: an empty element with a name is a picture that nothing shows; `--option leave=span` leaves it out",
        ),
        (
            "",
            "<p>One<br />two</p>",
            "element:br: it stands inside a sentence, which holds texts and links; `--option leave=br` leaves it out",
        ),
        (
            "",
            "<p>One <Other /></p>",
            "component:Other: no file of the request draws it; `--option leave=Other` leaves it out",
        ),
        (
            "",
            "<div id=\"a_b\"><p>A</p></div>",
            "attribute:id: the ID `a_b` holds another character than a letter, a digit and `-`",
        ),
        (
            "",
            "<p><a href=\"#gone\">A</a></p>",
            "attribute:href: `#gone` is no ID of this file that stands outside every call and repetition",
        ),
        (
            "",
            "<details><p>A</p></details>",
            "element:details: it has no summary, which is its name",
        ),
        (
            "xs",
            "<p>{len(map(xs, x => Card(x)))}</p>",
            "expression: the component Card is read as a value",
        ),
    ];
    for (args, markup, message) in cases {
        assert_eq!(refused(args, markup), [message], "{markup}");
    }
}

#[test]
fn the_option_that_leaves_out_names_what_the_files_have() {
    let answer = read(vec![card("", "<p>A text</p>")], "svg");
    let messages: Vec<_> = answer.diagnostics.iter().map(|d| &d.message).collect();
    assert_eq!(
        messages,
        ["option: `leave` names `svg`, and no file has what it leaves out"]
    );
}

#[test]
fn files_of_both_lines_are_read_apart() {
    let new = File {
        path: "Other.jsx".to_string(),
        text: "---\nsummary: A card.\n---\n<Heading id=\"t\">Overview</Heading>\n".to_string(),
    };
    let answer = read(vec![card("", "<p>A text</p>"), new], "");
    let messages: Vec<_> = answer.diagnostics.iter().map(|d| &d.message).collect();
    assert_eq!(
        messages,
        ["file: it is no component of UI 0.6.x and the others are: read them apart"]
    );
    assert_eq!(json!(answer.units), json!([]));
}
