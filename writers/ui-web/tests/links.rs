//! Links of an authored page (records/page-values-design.md §5.1;
//! records/console-design.md D172): the synthetic screens
//! writers/fixtures/jsx/links/Links.jsx and About.jsx as the reader writes
//! them (writers/fixtures/links, captured from the reader), the model the
//! first reads (model.spec, package `tracker`), the kit's units of
//! writers/fixtures/kit and the screens' pages. The pages are rendered to
//! tests/golden/links-page/ (`UI_WEB_BLESS=1` writes them anew) and to
//! build/writers/ui-web/links-page/ for review; the browser test follows
//! their links. `links.html` links to an anchor of itself, to the page
//! `guide/about.html`, to the file `files/issues.csv`, which the page's
//! unit declares as a resource the build ships, and, in a table of the
//! model's issues, from each issue's row to an external address, which the
//! page's argument `tracker` gives whole (a data cell holds kit elements,
//! D143); the text of each of those links is the stored `title` of its
//! issue. `guide/about.html`, one directory below the site's root, links
//! back from its own directory. Every address is held to the rule of its
//! kind where it is known (rules localPageLink and externalLink, D56,
//! D108): an address of another scheme and a file the build does not ship
//! are refused by name, none written as it stands.
//!
//! An external address is literal text for now: the screen whose external
//! address holds the stored `id` of an issue
//! (`address={tracker(id: i.id)}`, the units [`COMPOSED`] in place of
//! [`WHOLE`]) is refused as not built, by the page and the argument that
//! gives the records, since the form in which a value enters an external
//! address is not decided. An `href` may hold such a value.

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

const UNITS: &str = "writers/fixtures/links";
const SCREEN: &str = "writers/fixtures/links/Links.spec";
const MODEL: &str = "writers/fixtures/jsx/links/model.spec";
const PAGE: &str = "writers/fixtures/jsx/links/page.spec";
const SHIPPED: &str = "writers/fixtures/jsx/links/files/issues.csv";
const KIT_EXTERNAL_LINK: &str = "writers/fixtures/kit/ExternalLink.spec";

/// The address of the link in an issue's row as the screen's unit gives it:
/// the entry's parameter `tracker`, whole (`address={tracker}`).
const WHOLE: &str = "links_n15_a_address : Argument {
    parameter = \"address\"
    form = Binding
    value = links_n15_a_address_v
}

links_n15_a_address_v : Binding {
    expression = \"tracker\"
    dependencies = [\"tracker\"]
}
";

/// The address as a message: its text is the entry's parameter `tracker`
/// and its placeholder `{id}` takes the stored `id` of the row's issue, as
/// the reader writes `address={tracker(id: i.id)}`.
const COMPOSED: &str = "links_n15_a_address : Argument {
    parameter = \"address\"
    form = Message
    message = links_n15_a_address_message
}

links_n15_a_address_message : Message {
    key = \"tracker\"
    arguments = [links_n15_a_address_message_id]
}

links_n15_a_address_message_id : Argument {
    parameter = \"id\"
    form = Binding
    value = links_n15_a_address_message_id_v
}

links_n15_a_address_message_id_v : Binding {
    expression = \"i.id\"
    dependencies = [\"i.id\"]
}
";

/// The refusal of a screen whose external address holds a value of the
/// model's records, which the page's argument `issues` gives.
const NOT_BUILT: &str = "ui::Destination `ui::kit::kitExternalLink_n0_destination`: an external \
     address that holds a value of the model's records, which the argument `issues` of the page \
     `links::linksPage` gives: an external address is literal text for now, the screen's or its \
     page's, and the form in which a value of a record enters one is not decided";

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

/// The checked model of `writers/fixtures/model-01/`, the read units, the model the screen
/// reads, the pages and the kit's units, each text through `edit` (name,
/// text). The pages' unit is named by its path, against whose directory
/// the checker resolves the resource it declares (spec docs/resources.md
/// §2).
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files(UNITS));
    names.push(MODEL.into());
    names.push(PAGE.into());
    names.extend(spec_files("writers/fixtures/kit"));
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: edit(&name, text(&name)),
            name: if name == PAGE {
                root().join(PAGE).display().to_string()
            } else {
                name
            },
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

fn same(_: &str, text: String) -> String {
    text
}

fn page<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

fn render(m: &Model) -> Vec<WrittenFile> {
    ui_web::render(m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

/// The refusal of `model`: its code and its message, which has a span.
fn refusal(model: &Model) -> (&'static str, String) {
    match ui_web::render(model) {
        Ok(files) => panic!(
            "written: {:?}",
            files.iter().map(|f| f.path()).collect::<Vec<_>>()
        ),
        Err(r) => {
            assert!(r.span.is_some(), "{}", r.message);
            (r.code, r.message)
        }
    }
}

/// The start tag of the element `id` of `html`.
fn tag<'t>(html: &'t str, id: &str) -> &'t str {
    let open = format!("<a id=\"{id}\"");
    let start = html
        .find(&open)
        .unwrap_or_else(|| panic!("no link {id}\n{html}"));
    let end = start + html[start..].find('>').expect("the tag's end");
    &html[start..=end]
}

/// `text` with `from` replaced by `to`, once; `from` must stand in it.
fn replaced(text: String, from: &str, to: &str) -> String {
    assert!(text.contains(from), "{from}");
    text.replacen(from, to, 1)
}

/// `text` as the inside of a spec 0.1 text literal (`\"` and `\\`).
fn spec_literal(text: &str) -> String {
    text.replace('\\', "\\\\").replace('"', "\\\"")
}

/// `page.spec` with the argument `tracker` of `links.html` given the
/// literal `address`, the text of the external address.
fn with_tracker(address: &'static str) -> impl Fn(&str, String) -> String {
    move |name: &str, t: String| {
        if name != PAGE {
            return t;
        }
        format!(
            "{}\nlinksPage_tracker : Argument {{\n    parameter = \"tracker\"\n    form = \
             Literal\n    literal = {address:?}\n}}\n",
            replaced(
                t,
                "arguments = [linksPage_issues, linksPage_chapter]",
                "arguments = [linksPage_issues, linksPage_chapter, linksPage_tracker]"
            )
        )
    }
}

/// The screen's unit with the address of the link in an issue's row as a
/// message of the text of the entry's parameter `tracker` and the stored
/// `id` of the issue ([`COMPOSED`]).
fn composed(name: &str, t: String) -> String {
    if name != SCREEN {
        return t;
    }
    let t = replaced(t, "Element, Parameter,", "Element, Message, Parameter,");
    replaced(t, WHOLE, COMPOSED)
}

/// The model's unit with the stored `id` of the issue `loops` replaced by
/// `id`.
fn with_id(id: &'static str) -> impl Fn(&str, String) -> String {
    move |name: &str, t: String| {
        if name != MODEL {
            return t;
        }
        replaced(
            t,
            "id = \"loops\"",
            &format!("id = \"{}\"", spec_literal(id)),
        )
    }
}

/// The pages are their golden pages byte for byte, and the golden pages
/// hold each address: the anchor, the page, the file and the external
/// address of the two rows in `links.html`, the page one directory up with
/// its anchor in `guide/about.html`.
#[test]
fn the_pages_are_their_golden_pages() {
    let files = render(&model(&same));
    let mut paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    paths.sort();
    assert_eq!(
        paths,
        ["app.css", "app.js", "guide/about.html", "links.html"]
    );
    let out = root().join("build/writers/ui-web/links-page");
    let golden = root().join("writers/ui-web/tests/golden/links-page");
    for f in &files {
        let to = out.join(f.path());
        std::fs::create_dir_all(to.parent().expect("a directory")).expect("the review directory");
        std::fs::write(to, f.bytes()).expect("a file written for review");
    }
    for (path, addresses) in [
        (
            "links.html",
            &[
                "href=\"#links.issues\"",
                "href=\"guide/about.html\"",
                "href=\"files/issues.csv\"",
                "href=\"https://example.org/issues\" rel=\"noopener\">Collections in a type<",
                "href=\"https://example.org/issues\" rel=\"noopener\">Loops over a list<",
            ][..],
        ),
        (
            "guide/about.html",
            &["href=\"../links.html#links.issues\""][..],
        ),
    ] {
        let file = golden.join(path);
        if std::env::var_os("UI_WEB_BLESS").is_some() {
            std::fs::create_dir_all(file.parent().expect("a directory"))
                .expect("the golden directory");
            std::fs::write(&file, page(&files, path)).expect("a golden file");
        }
        let expected =
            std::fs::read_to_string(&file).unwrap_or_else(|e| panic!("golden {path}: {e}"));
        assert!(
            page(&files, path) == expected,
            "{path} differs from tests/golden/links-page; see build/writers/ui-web/links-page"
        );
        for address in addresses {
            assert!(expected.contains(address), "golden {path}: {address}");
        }
    }
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/marks-page/app.css"))
            .expect("the app.css of the marks page");
    assert_eq!(
        page(&files, "app.css"),
        &css,
        "one app.css for every page of the kit's theme in both modes"
    );
}

/// Each link holds its address: the anchor as it is, beside the table it
/// names; the page and the file from the site's root directory, where
/// `links.html` lies; the external address the page's argument gives, in a
/// link in the cell of each issue's row, in the model's order, opened with
/// `rel="noopener"` and no target; and from `guide/about.html` the page one
/// directory up, with its anchor. A link's text is the text of its call,
/// here also a stored field: a value of the model's records is the text of
/// an external link, never a part of its address. Nothing is live.
#[test]
fn each_link_holds_its_address() {
    let files = render(&model(&same));
    let links = page(&files, "links.html");
    for (id, href, text) in [
        ("links.local.anchor", "#links.issues", "The issues below"),
        ("links.local.page", "guide/about.html", "About this page"),
        (
            "links.local.file",
            "files/issues.csv",
            "The issues as a file",
        ),
    ] {
        let a = tag(links, id);
        assert!(a.contains(&format!(" href=\"{href}\"")), "{a}");
        assert!(!a.contains(" rel=") && !a.contains(" target="), "{a}");
        assert!(links.contains(&format!("{a}{text}</a>")), "{id}\n{links}");
    }
    assert!(links.contains("<table id=\"links.issues\""), "{links}");
    let issues = [
        ("collections", "Collections in a type"),
        ("loops", "Loops over a list"),
    ];
    let mut at = Vec::new();
    for (id, title) in issues {
        let a = tag(links, &format!("links.issues.{id}.issue.title.link"));
        assert!(a.contains(" href=\"https://example.org/issues\""), "{a}");
        assert!(
            a.contains(" rel=\"noopener\"") && !a.contains(" target="),
            "{a}"
        );
        assert!(
            links.contains(&format!(
                "<td id=\"links.issues.{id}.issue.id\">{id}</td><td \
                 id=\"links.issues.{id}.issue.title\">{a}{title}</a></td>"
            )),
            "{id}\n{links}"
        );
        at.push(links.find(a).expect("the link"));
    }
    assert!(at.is_sorted(), "the issues in the model's order: {at:?}");
    assert!(links.contains("\"bindings\":[]"), "{links}");
    let about = page(&files, "guide/about.html");
    let back = tag(about, "about.back");
    assert!(
        back.contains(" href=\"../links.html#links.issues\""),
        "{back}"
    );
    assert!(about.contains(&format!("{back}Back to the issues</a>")));
}

/// The file a link names is one the build ships: the pages' unit declares
/// it a `std::core::Resource` of placement Product, whose bytes are the
/// file beside the unit. Without the declaration the page is refused by the
/// file's name, at the link's destination.
#[test]
fn a_link_to_a_file_is_held_to_the_files_the_build_ships() {
    let m = model(&same);
    let shipped = common::resources(&m);
    let paths: Vec<&str> = shipped.iter().map(|f| f.path.as_str()).collect();
    assert_eq!(paths, ["files/issues.csv"]);
    assert_eq!(
        shipped[0].bytes,
        std::fs::read(root().join(SHIPPED)).expect("the shipped file")
    );
    let undeclared = model(&|name, t| {
        if name != PAGE {
            return t;
        }
        let start = t.find("issuesFile : Resource {").expect("the resource");
        let end = start + t[start..].find("}\n").expect("its end") + 2;
        format!("{}{}", &t[..start], &t[end..])
    });
    assert_eq!(
        refusal(&undeclared),
        (
            "ui-web-invalid",
            "ui::Destination `ui::kit::kitTextLink_n0_destination`: the href \
             `files/issues.csv` names a file beside the site's documents that the build does \
             not ship: no std::core::Resource of placement Product the model declares has the \
             path `files/issues.csv`"
                .to_string()
        )
    );
}

/// An external address is an absolute http or https URL: an address of
/// another scheme, one without a scheme and one whose scheme is written in
/// capitals are refused by name.
#[test]
fn an_address_of_another_scheme_is_refused_by_name() {
    for address in [
        "ftp://example.org/issues",
        "mailto:issues@example.org",
        "javascript:open(1)",
        "file:///srv/issues.txt",
        "//example.org/issues",
        "HTTPS://example.org/issues",
    ] {
        assert_eq!(
            refusal(&model(&with_tracker(address))),
            (
                "ui-web-invalid",
                format!(
                    "ui::Destination `ui::kit::kitExternalLink_n0_destination`: the external \
                     address `{address}`: an external address is an absolute http or https URL \
                     (rule externalLink)"
                )
            ),
            "{address}"
        );
    }
}

/// The page's argument gives the text of the address, so another site
/// takes the same screen: an http address with a port, a query of two
/// parts and a fragment is written as it stands, its `&` escaped as the
/// text of an attribute is. The page's unit holds such an address; a
/// literal of a screen does not, since the slice refuses `&` in a literal
/// attribute's text.
#[test]
fn the_text_of_the_address_is_an_argument_of_the_page() {
    let files = render(&model(&with_tracker(
        "http://localhost:7431/issues?view=full&from=links#top",
    )));
    let links = page(&files, "links.html");
    for id in ["collections", "loops"] {
        let a = tag(links, &format!("links.issues.{id}.issue.title.link"));
        assert!(
            a.contains(" href=\"http://localhost:7431/issues?view=full&amp;from=links#top\""),
            "{a}"
        );
    }
}

/// An address that is a message of the text of the page's argument and a
/// text of the screen, no value of the model's records, is written: the
/// placeholder `{id}` of `https://example.org/issues/{id}` with the screen's
/// literal `"all"` (`address={tracker(id: "all")}`). Where the page's text
/// is of another scheme the page is refused by name.
#[test]
fn an_address_composed_without_a_value_of_a_record_is_written() {
    let of_the_screen = |name: &str, t: String| {
        let t = composed(name, t);
        if name != SCREEN {
            return t;
        }
        replaced(
            t,
            "    expression = \"i.id\"\n    dependencies = [\"i.id\"]\n}\n\nlinks_n15_children",
            "    expression = \"\\\"all\\\"\"\n}\n\nlinks_n15_children",
        )
    };
    let template = with_tracker("https://example.org/issues/{id}");
    let files = render(&model(&|name, t| template(name, of_the_screen(name, t))));
    let links = page(&files, "links.html");
    for id in ["collections", "loops"] {
        let a = tag(links, &format!("links.issues.{id}.issue.title.link"));
        assert!(
            a.contains(" href=\"https://example.org/issues/all\""),
            "{a}"
        );
    }
    let other = with_tracker("ftp://example.org/issues/{id}");
    assert_eq!(
        refusal(&model(&|name, t| other(name, of_the_screen(name, t)))),
        (
            "ui-web-invalid",
            "ui::Destination `ui::kit::kitExternalLink_n0_destination`: the external address \
             `ftp://example.org/issues/all`: an external address is an absolute http or https \
             URL (rule externalLink)"
                .to_string()
        )
    );
}

/// The example URIs of RFC 3986 §1.1.2 ("The following example URIs
/// illustrate several URI schemes and variations in their common syntax
/// components"), each given as the text of the address: the one of the
/// scheme `http` is written as it stands, and each of another scheme,
/// `ftp`, `ldap`, `news`, `tel`, `telnet` and `urn`, is refused by name.
/// The rule is this repository's own (rule externalLink, D56, D108) and no
/// rule of the RFC; the cases are the RFC's, so that the other schemes are
/// no list chosen for the rule. Left out: the section's example of the
/// scheme `mailto`, whose address is written as a person's name; a case
/// above covers the scheme.
#[test]
fn the_example_uris_of_rfc_3986_of_another_scheme_are_refused_by_name() {
    let written = "http://www.ietf.org/rfc/rfc2396.txt";
    let files = render(&model(&with_tracker(written)));
    let links = page(&files, "links.html");
    for id in ["collections", "loops"] {
        let a = tag(links, &format!("links.issues.{id}.issue.title.link"));
        assert!(a.contains(&format!(" href=\"{written}\"")), "{a}");
    }
    for address in [
        "ftp://ftp.is.co.za/rfc/rfc1808.txt",
        "ldap://[2001:db8::7]/c=GB?objectClass?one",
        "news:comp.infosystems.www.servers.unix",
        "tel:+1-816-555-1212",
        "telnet://192.0.2.16:80/",
        "urn:oasis:names:specification:docbook:dtd:xml:4.1.2",
    ] {
        assert_eq!(
            refusal(&model(&with_tracker(address))),
            (
                "ui-web-invalid",
                format!(
                    "ui::Destination `ui::kit::kitExternalLink_n0_destination`: the external \
                     address `{address}`: an external address is an absolute http or https URL \
                     (rule externalLink)"
                )
            ),
            "{address}"
        );
    }
}

/// An external address that holds a value of the model's records is refused
/// as not built (records/console-design.md D172), since the form in which a
/// value enters an external address is not decided: an external address is
/// literal text for now. The screen whose address is a message of the text
/// of the page's argument and the stored `id` of the row's issue is refused
/// by the destination, the page and the argument that gives the records. So
/// are an address that is the stored `id` alone and one that is a number
/// counted from the records. The value reaches the address through a
/// repetition's item, a message and the parameter of the kit's
/// ExternalLink.
#[test]
fn a_value_of_a_record_in_an_external_address_is_refused_as_not_built() {
    let not_built = ("ui-web-unsupported", NOT_BUILT.to_string());
    assert_eq!(
        refusal(&model(&|name, t| {
            with_tracker("https://example.org/issues/{id}")(name, composed(name, t))
        })),
        not_built
    );
    for (expression, dependencies) in [("i.id", "i.id"), ("count(issues)", "issues")] {
        let read = format!(
            "    expression = \"{expression}\"\n    dependencies = [\"{dependencies}\"]\n}}\n\n\
             links_n15_children"
        );
        assert_eq!(
            refusal(&model(&|name, t| {
                if name != SCREEN {
                    return t;
                }
                replaced(
                    t,
                    "    expression = \"tracker\"\n    dependencies = [\"tracker\"]\n}\n\n\
                     links_n15_children",
                    &read,
                )
            })),
            not_built,
            "{expression}"
        );
    }
}

/// The other kind of destination: an `href`, a page of the site, that is a
/// message of the text of the page's argument and the stored `id` of an
/// issue (`{id}.html`) is written. The rule of an `href` refuses what is no
/// name of a page, an address above the site, one of another site and one
/// of another scheme: a stored `id` that makes such an href refuses the
/// page by name. The kit's ExternalLink is given an `href` here in place of
/// its `external`, so that the screen has one.
#[test]
fn an_href_that_holds_a_stored_value_is_a_page_of_the_site() {
    let template = with_tracker("{id}.html");
    let as_href = |name: &str, t: String| {
        let t = template(name, composed(name, t));
        if name != KIT_EXTERNAL_LINK {
            return t;
        }
        replaced(
            t,
            "    external = kitExternalLink_n0_external\n",
            "    href = kitExternalLink_n0_external\n",
        )
    };
    let files = render(&model(&as_href));
    let links = page(&files, "links.html");
    for id in ["collections", "loops"] {
        let a = tag(links, &format!("links.issues.{id}.issue.title.link"));
        assert!(a.contains(&format!(" href=\"{id}.html\"")), "{a}");
        assert!(!a.contains(" rel="), "{a}");
    }
    for id in [
        "two words",
        "../x",
        "//other.example/x",
        "https://other.example/x",
        "javascript:alert(1)",
    ] {
        let stored = with_id(id);
        let (code, message) = refusal(&model(&|name, t| stored(name, as_href(name, t))));
        assert_eq!(code, "ui-web-invalid", "{message}");
        assert!(
            message.contains(&format!("the href `{id}.html`"))
                && message.contains("(rule localPageLink)"),
            "{message}"
        );
    }
}
