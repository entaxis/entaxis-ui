//! The reader over the synthetic screens that link
//! (records/page-values-design.md §5.1; records/console-design.md D172):
//! writers/fixtures/jsx/links reads into the expected units of
//! writers/fixtures/links byte for byte, which check with `.model/`, the
//! kit's units as the reader writes them from `kit/`, the model the screen
//! reads (model.spec, package `tracker`) and the screens' pages. A Link is a
//! portable kind of the slice: it holds `{children}` as its runs, takes its
//! destination as `href` (a page of the site, an anchor of a page or a file
//! the build ships) or as `external` (an address outside the site), one of
//! them, and is written with the role its kind is. The kit's TextLink and
//! ExternalLink bind the two. A call gives an address as a literal, a
//! binding or a message filled when the page is built, here literals and,
//! for the external address, a binding of the entry's parameter, whose
//! text the page gives whole. The reader holds no address to a rule and
//! refuses no value in one: the writer does, where an address is known,
//! and it refuses an external address that holds a value of the model's
//! records (writers/ui-web/tests/links.rs). The answers are also written
//! to build/writers/links-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};

const DIR: &str = "writers/fixtures/jsx/links";
const MODEL: &str = "writers/fixtures/jsx/links/model.spec";
const PAGE: &str = "writers/fixtures/jsx/links/page.spec";

#[test]
fn the_screens_read_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    let paths: Vec<&str> = answer.units.iter().map(|u| u.path.as_str()).collect();
    assert_eq!(paths, ["About.spec", "Links.spec"]);
    assert_expected_units(
        &answer,
        "writers/fixtures/links",
        "build/writers/links-units",
    );
    println!("{}", common::summary(&answer));
}

/// The units, the model the screen reads and the pages, one of which
/// declares the file the build ships, check as one unit with `.model/` and
/// the kit as the reader writes it.
#[test]
fn the_units_check_with_the_read_kit_the_model_and_the_pages() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(&[("links", &units), ("kit", &kit)], &[MODEL, PAGE]);
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// The kit's two links: each root is a Link that holds the slot's runs,
/// has the role Link and a destination whose one address is bound to the
/// component's parameter, `href` for TextLink and `external` for
/// ExternalLink.
#[test]
fn the_kit_writes_a_link_with_its_role_and_its_destination() {
    let (_, kit) = answer("kit");
    for (name, field, parameter) in [
        ("TextLink", "href", "href"),
        ("ExternalLink", "external", "address"),
    ] {
        let unit = kit
            .units
            .iter()
            .find(|u| u.path == format!("{name}.spec"))
            .unwrap_or_else(|| panic!("no unit of {name}"));
        let all = instances(&unit.text);
        let n = format!("kit{name}_n0");
        let (ty, el) = &all[&format!("{n}_el")];
        assert_eq!(ty, "Element", "{name}");
        assert_eq!(el["kind"], "Link", "{name}");
        assert_eq!(el["text"], format!("{n}_runs"), "{name}");
        assert_eq!(el["destination"], format!("{n}_destination"), "{name}");
        assert_eq!(el["semantics"], format!("{n}_sem"), "{name}");
        assert!(!el.contains_key("children"), "{name}");
        let (ty, sem) = &all[&format!("{n}_sem")];
        assert_eq!((ty.as_str(), sem["role"].as_str()), ("Semantics", "Link"));
        let (ty, destination) = &all[&format!("{n}_destination")];
        assert_eq!(ty, "Destination", "{name}");
        let fields: Vec<&str> = destination.keys().map(String::as_str).collect();
        assert_eq!(fields, [field], "{name}");
        assert_eq!(destination[field], format!("{n}_{field}"), "{name}");
        let (ty, runs) = &all[&format!("{n}_{field}")];
        assert_eq!(ty, "TextRuns", "{name}");
        assert_eq!(runs["runs"], format!("[{n}_{field}_r0]"), "{name}");
        let (_, run) = &all[&format!("{n}_{field}_r0")];
        assert_eq!(run["form"], "Binding", "{name}");
        let (_, binding) = &all[&run["binding"]];
        assert_eq!(literal(&binding["expression"]), parameter, "{name}");
    }
}

/// The screen's calls give each link its address as authored: an anchor, a
/// page and a file as literals, and the external address as a binding of
/// the entry's parameter `tracker`, whose default is the address whole. No
/// address of the screen is composed.
#[test]
fn the_calls_give_each_link_its_address_as_authored() {
    let (_, answer) = answer(DIR);
    let unit = answer
        .units
        .iter()
        .find(|u| u.path == "Links.spec")
        .expect("Links.spec");
    let all = instances(&unit.text);
    let mut hrefs: Vec<String> = all
        .iter()
        .filter(|(name, (ty, f))| {
            ty == "Argument" && name.ends_with("_a_href") && f["form"] == "Literal"
        })
        .map(|(_, (_, f))| literal(&f["literal"]))
        .collect();
    hrefs.sort();
    // Three links of their own, then the one link of each chapter's card.
    assert_eq!(
        hrefs,
        [
            "#links.issues",
            "#links.issues",
            "#links.issues",
            "#links.issues",
            "files/issues.csv",
            "guide/about.html",
            "guide/about.html"
        ]
    );
    let (name, (_, address)) = all
        .iter()
        .find(|(name, (ty, _))| ty == "Argument" && name.ends_with("_a_address"))
        .expect("the address of the external link");
    assert_eq!(address["form"], "Binding");
    assert_eq!(address["value"], format!("{name}_v"));
    let (ty, binding) = &all[&address["value"]];
    assert_eq!(ty, "Binding");
    assert_eq!(literal(&binding["expression"]), "tracker");
    let (_, p) = &all["links_p_tracker"];
    assert_eq!(literal(&p["default"]), "https://example.org/issues");
    assert!(
        !all.values().any(|(ty, _)| ty == "Message"),
        "no address of the screen is composed"
    );
    let back = answer
        .units
        .iter()
        .find(|u| u.path == "About.spec")
        .expect("About.spec");
    let all = instances(&back.text);
    let hrefs: Vec<String> = all
        .iter()
        .filter(|(name, (ty, _))| ty == "Argument" && name.ends_with("_a_href"))
        .map(|(_, (_, f))| literal(&f["literal"]))
        .collect();
    assert_eq!(hrefs, ["links.html#links.issues"]);
}
