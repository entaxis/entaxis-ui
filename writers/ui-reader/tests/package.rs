//! The package of the units (records/console-design.md D73): every unit
//! declares the package the request's one option `package` names, so
//! `spec install` takes it (spec docs/manifest.md §11, `root-package`). A
//! request without the option, or with a name that is no package of its own,
//! is refused and writes nothing. The units name a component of their own
//! package bare and one of another package by its qualified name, and the
//! provenance names each declaration as the model does, qualified.

mod common;

use common::{answer, instances, package_in, request};
use spec_protocol::Severity;

#[test]
fn every_unit_declares_the_package_of_the_option() {
    for dir in [
        "kit",
        "console/screens",
        "writers/fixtures/jsx/trace",
        "writers/fixtures/jsx/document",
    ] {
        let (_, answer) = answer(dir);
        let package = common::package_of(dir);
        assert!(!answer.units.is_empty(), "{dir}");
        for unit in &answer.units {
            assert!(
                unit.text
                    .starts_with(&format!("spec 0.1\n\npackage {package}\n\nuse ui::{{")),
                "{dir}/{}",
                unit.path
            );
            assert_eq!(package_in(&unit.text), package);
        }
        assert!(
            answer
                .provenance
                .iter()
                .all(|p| p.node.starts_with(&format!("instance:{package}::"))),
            "{dir}"
        );
    }
}

/// The console's screens call each other bare, in their package
/// `ui::console`, and the kit's components by their qualified names in
/// `ui::kit`, which the model of the `--with` sources gives.
#[test]
fn a_call_names_its_own_package_bare_and_another_qualified() {
    let (_, answer) = answer("console/screens");
    let mut own = 0;
    let mut kit = 0;
    for unit in &answer.units {
        for (name, (ty, fields)) in instances(&unit.text) {
            if ty != "Call" {
                continue;
            }
            let component = &fields["component"];
            match component.strip_prefix("ui::kit::") {
                Some(bare) => {
                    assert!(ui_reader::KIT.contains(&&bare[3..]), "{name}: {component}");
                    kit += 1;
                }
                None => {
                    assert!(!component.contains("::"), "{name}: {component}");
                    own += 1;
                }
            }
        }
    }
    assert!(
        own > 0 && kit > 0,
        "{own} calls of screens, {kit} of the kit"
    );
}

/// A source and an action resolve as spec resolves them in the units: in
/// their package, then in the root package. The console's transport lies in
/// `ui::console`, so screens read into another package do not see it.
#[test]
fn a_source_and_an_action_resolve_in_the_units_package_then_the_root() {
    let mut request = request("console/screens");
    request
        .options
        .insert(ui_reader::PACKAGE.into(), "elsewhere".into());
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    let messages: Vec<&str> = answer
        .diagnostics
        .iter()
        .map(|d| d.message.as_str())
        .collect();
    assert!(
        messages.contains(&"source: the model has no ui::HttpUse `instances`"),
        "{messages:#?}"
    );
    assert!(
        messages.contains(&"action: the model has no ui::Action `fireEvent`"),
        "{messages:#?}"
    );
}

#[test]
fn a_request_without_the_option_is_refused() {
    let mut request = request("console/screens");
    request.options.clear();
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty() && answer.provenance.is_empty());
    assert_eq!(answer.diagnostics.len(), 1, "{:#?}", answer.diagnostics);
    let d = &answer.diagnostics[0];
    assert_eq!(
        (d.code.as_str(), d.severity),
        ("jsx-invalid", Severity::Error)
    );
    assert!(
        d.message
            .starts_with("option: the reader jsx needs the option `package`"),
        "{}",
        d.message
    );
}

#[test]
fn a_name_that_is_no_package_of_the_units_is_refused() {
    for (name, why) in [
        ("", "is no package name"),
        ("a b", "is no package name"),
        ("ui::", "is no package name"),
        ("ui::kit::1", "is no package name"),
        ("type", "is no package name"),
        ("std", "is a package of spec's standard library"),
        ("std::build", "is a package of spec's standard library"),
        ("ui", "is the IR's package"),
    ] {
        let mut request = request("kit");
        request
            .options
            .insert(ui_reader::PACKAGE.into(), name.into());
        let answer = ui_reader::read(&request);
        assert!(answer.units.is_empty(), "{name:?}");
        assert_eq!(
            answer.diagnostics.len(),
            1,
            "{name:?}: {:#?}",
            answer.diagnostics
        );
        let message = &answer.diagnostics[0].message;
        assert!(
            message.starts_with(&format!("option: the package `{name}` {why}")),
            "{name:?}: {message}"
        );
    }
}
