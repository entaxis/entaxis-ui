//! The reader over the ten console screens (records/console-design.md
//! §1.2, §5.2): its units are the expected units of writers/fixtures/console
//! byte for byte; they check with `.model/`, `writers/fixtures/console-01/console.spec`,
//! `writers/fixtures/console-01/page.spec` and the kit's units as the reader writes them from
//! `kit/`, no stub; every
//! declaration has its provenance and every construct its coverage, at the
//! bytes its kind says. The answer is also written to
//! build/writers/console-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, files, request, text};
use spec_protocol::File;

#[test]
fn the_screens_read_into_the_expected_units() {
    let (request, answer) = answer("console/screens");
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/console",
        "build/writers/console-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_every_declaration_has_its_provenance() {
    let (_, screens) = answer("console/screens");
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_eq!(kit.units.len(), ui_reader::KIT.len());
    assert_check(
        &[("console", &screens), ("kit", &kit)],
        &[
            "writers/fixtures/console-01/console.spec",
            "writers/fixtures/console-01/page.spec",
        ],
    );
}

/// The transport checks with `.model/` alone, without the units the reader
/// writes: so `--with .model --with console/console.spec` is a model of its
/// own (spec gap S-4), and only `writers/fixtures/console-01/page.spec` names the read `console`.
#[test]
fn the_transport_checks_without_the_units() {
    assert_check(&[], &["writers/fixtures/console-01/console.spec"]);
}

#[test]
fn coverage_maps_every_construct_and_keeps_summaries_as_comments() {
    let (_, answer) = answer("console/screens");
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, 10);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    println!("{}", common::summary(&answer));
    assert!(answer.coverage.entries.iter().all(|c| c.kind.is_some()));
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer("console/screens");
    assert_spans(&request, &answer);
}

#[test]
fn typeview_has_the_provenance_of_the_design() {
    let (_, answer) = answer("console/screens");
    let of = |node: &str| {
        answer
            .provenance
            .iter()
            .find(|p| p.unit == "TypeView.spec" && p.node == common::node("ui::console", node))
            .map(|p| {
                (
                    p.source.file.as_str(),
                    p.source.start.unwrap(),
                    p.source.end.unwrap(),
                )
            })
            .unwrap_or_else(|| panic!("no provenance of {node}"))
    };
    let file = "console/screens/TypeView.jsx";
    for (node, start, end) in [
        ("typeView", 0, 3240),
        ("typeView_p_type", 391, 412),
        ("typeView_n0", 417, 3239),
        ("typeView_n0_a_id", 424, 440),
        ("typeView_n6_of", 682, 693),
        ("typeView_n24_r0", 1719, 1731),
        ("typeView_n24_r0_v", 1720, 1730),
        ("typeView_n24_r1", 1731, 1733),
        ("typeView_n11", 926, 1017),
        ("typeView_n11_test", 936, 947),
    ] {
        assert_eq!(of(node), (file, start, end), "{node}");
    }
    // A literal attribute in a plain field: the value's own entry, at the
    // text between the quotes (S-3).
    for (node, start, end) in [
        ("typeView_n6_repeat/value:item", 699, 704),
        ("typeView_n30_repeat/value:item", 2150, 2155),
        ("typeView_n40_repeat/value:item", 2824, 2828),
    ] {
        assert_eq!(of(node), (file, start, end), "{node}");
    }
}

/// Each literal attribute that lands in a plain field has the provenance of
/// its value, `instance:<n>/value:<f>` (S-3, spec-plugin/2): an element's
/// literal `id` and its `as`, a call's `as` (a call of the kit's Form, D142,
/// such as the console's EventForm since D147), an Each's `as`
/// (`Repeat.item`), a Query's `source` and `as`; an id bound to an anchor
/// has none, its local ID is no text of the input.
#[test]
fn literal_attributes_in_plain_fields_have_the_provenance_of_their_value() {
    for dir in [
        "console/screens",
        "writers/fixtures/jsx/trace",
        "writers/fixtures/jsx/document",
    ] {
        let (_, answer) = answer(dir);
        let values: std::collections::BTreeSet<(String, String)> = answer
            .provenance
            .iter()
            .filter(|p| p.node.contains("/value:"))
            .map(|p| (p.unit.clone(), p.node.clone()))
            .collect();
        let mut expected = std::collections::BTreeSet::new();
        for unit in &answer.units {
            for (name, (ty, fields)) in common::instances(&unit.text) {
                let local = format!(
                    "\"n{}\"",
                    name.rsplit("_n")
                        .next()
                        .unwrap_or("")
                        .trim_end_matches("_el")
                );
                let mut wanted: Vec<&str> = Vec::new();
                match ty.as_str() {
                    "Element" if fields["id"] != local => wanted.push("id"),
                    _ => {}
                }
                match ty.as_str() {
                    "Element" | "Call" if fields.contains_key("as") => wanted.push("as"),
                    "Repeat" => wanted.push("item"),
                    "Query" => wanted.extend(["source", "as"]),
                    "Parameter" if fields.contains_key("default") => wanted.push("default"),
                    _ => {}
                }
                for f in wanted {
                    let node = common::node(common::package_in(&unit.text), &name);
                    expected.insert((unit.path.clone(), format!("{node}/value:{f}")));
                }
            }
        }
        assert!(!expected.is_empty(), "{dir}");
        assert_eq!(values, expected, "{dir}");
    }
}

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer("console/screens");
    assert_eq!(ui_reader::read(&request), first);
}

#[test]
fn the_kit_is_the_components_of_kit() {
    let mut names: Vec<String> = files("kit", ".jsx")
        .iter()
        .map(|p| {
            p.trim_start_matches("kit/")
                .trim_end_matches(".jsx")
                .to_string()
        })
        .collect();
    names.sort();
    assert_eq!(names, ui_reader::KIT);
}

#[test]
fn a_kit_name_outside_kit_and_another_name_in_kit_are_refused() {
    let inputs = files("kit", ".jsx")
        .into_iter()
        .map(|path| File {
            text: text(&path),
            path: path.replace("kit/", "console/screens/"),
        })
        .collect();
    let answer = ui_reader::read(&common::request_in(inputs, "ui::console"));
    assert!(answer.units.is_empty());
    let named: Vec<&str> = answer
        .diagnostics
        .iter()
        .filter(|d| d.message.starts_with("file: the kit has a component named"))
        .map(|d| d.span.as_ref().expect("a span").file.as_str())
        .collect();
    assert_eq!(
        named.len(),
        ui_reader::KIT.len(),
        "{:#?}",
        answer.diagnostics
    );
    assert_eq!(answer.diagnostics.len(), ui_reader::KIT.len());

    let request = common::request_in(
        vec![File {
            path: "kit/TypeView.jsx".into(),
            text: text("console/screens/TypeView.jsx"),
        }],
        "ui::kit",
    );
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-invalid");
    assert_eq!(
        answer.diagnostics[0].message,
        "file: the kit has no component named TypeView"
    );
}

#[test]
fn an_option_is_refused_and_another_file_is_a_note() {
    let mut request = request("console/screens");
    request.options.insert("theme".into(), "dark".into());
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-invalid");

    let mut request = common::request("console/screens");
    request.inputs.push(File {
        path: "console/screens/README.txt".into(),
        text: "Notes.\n".into(),
    });
    let answer = ui_reader::read(&request);
    assert_eq!(answer.units.len(), 10);
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-out-of-scope");
    assert_eq!(
        answer.diagnostics[0].severity,
        spec_protocol::Severity::Note
    );
    assert_eq!(answer.problems(&request), Vec::<String>::new());
}

/// An event's disclosure is named by its event and its instance (D152): the
/// kit's Disclosure takes an optional `accessibleName`, its Semantics'
/// `accessibleName`, and EventForm gives it the message `disclosureName`,
/// `{event} {instance}`, a Text parameter with its default authored in the
/// JSX, whose placeholders bind the event's and the instance's names.
#[test]
fn an_event_disclosure_is_named_by_a_message_of_its_event_and_instance() {
    let (_, kit) = answer("kit");
    let disclosure = &kit
        .units
        .iter()
        .find(|u| u.path == "Disclosure.spec")
        .expect("the unit")
        .text;
    for part in [
        "kitDisclosure_p_accessibleName : Parameter {\n    name = \"accessibleName\"\n    \
         valueType = \"Option<Text>\"\n}",
        "    label = kitDisclosure_n0_label\n    accessibleName = kitDisclosure_n0_accessibleName\n}",
    ] {
        assert!(disclosure.contains(part), "{part}: {disclosure}");
    }
    let (_, console) = answer("console/screens");
    let form = &console
        .units
        .iter()
        .find(|u| u.path == "EventForm.spec")
        .expect("the unit")
        .text;
    for part in [
        "eventForm_p_disclosureName : Parameter {\n    name = \"disclosureName\"\n    \
         valueType = \"Text\"\n    default = \"{event} {instance}\"\n}",
        "eventForm_n0_a_accessibleName : Argument {\n    parameter = \"accessibleName\"\n    \
         form = Message\n    message = eventForm_n0_a_accessibleName_message\n}",
        "    key = \"disclosureName\"\n",
        "    expression = \"event.name\"\n",
        "    expression = \"instance.name\"\n",
    ] {
        assert!(form.contains(part), "{part}: {form}");
    }
}

/// A disclosure's availability (D173): the kit's Disclosure takes an
/// optional `available`, an `Option<Bool>`, which its Column binds as the
/// Element's `available`; EventForm gives it the binding
/// `count(type.states) == 0`, so an event of a type without a machine is
/// available with no note, and holds the Available note of every state no
/// more; the workbench gives `true`, `false` and the live
/// `count(health.data.errors) == 0`.
#[test]
fn a_disclosure_takes_its_availability_as_a_binding() {
    let (_, kit) = answer("kit");
    let disclosure = &kit
        .units
        .iter()
        .find(|u| u.path == "Disclosure.spec")
        .expect("the unit")
        .text;
    for part in [
        "kitDisclosure_p_available : Parameter {\n    name = \"available\"\n    \
         valueType = \"Option<Bool>\"\n}",
        "    available = kitDisclosure_n0_available\n",
        "kitDisclosure_n0_available : Binding {\n    expression = \"available\"\n    \
         dependencies = [\"available\"]\n}",
    ] {
        assert!(disclosure.contains(part), "{part}: {disclosure}");
    }
    let (_, console) = answer("console/screens");
    let form = &console
        .units
        .iter()
        .find(|u| u.path == "EventForm.spec")
        .expect("the unit")
        .text;
    for part in [
        "eventForm_n0_a_available : Argument {\n    parameter = \"available\"\n    \
         form = Binding\n    value = eventForm_n0_a_available_v\n}",
        "eventForm_n0_a_available_v : Binding {\n    expression = \"count(type.states) == 0\"\n    \
         dependencies = [\"type.states\"]\n}",
    ] {
        assert!(form.contains(part), "{part}: {form}");
    }
    assert!(!form.contains("Available in every state"), "{form}");
    let (_, workbench) = answer("writers/fixtures/jsx/workbench");
    let unit = &workbench.units[0].text;
    for expression in [
        "    expression = \"true\"\n}",
        "    expression = \"false\"\n}",
        "    expression = \"count(health.data.errors) == 0\"\n    \
         dependencies = [\"health.data.errors\"]\n}",
    ] {
        assert!(unit.contains(expression), "{expression}: {unit}");
    }
    assert_eq!(unit.matches("    parameter = \"available\"\n").count(), 5);
}
