//! Bare names in scope (records/console-design.md D21, D45): a one-name
//! operand of `==` or `!=` that names a parameter, the slot, an enclosing
//! Each item, a Query scope or a form scope is a field path and a
//! dependency; any other one-name operand is a closed-set member.
//! writers/fixtures/jsx/scope reads into the expected units of
//! writers/fixtures/scope byte for byte, which check with `.model/` and the
//! kit's units; the answer is also written to build/writers/scope-units/
//! for review.

mod common;

use std::collections::BTreeMap;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};
use spec_protocol::{Diagnostic, File};

const DIR: &str = "writers/fixtures/jsx/scope";

#[test]
fn the_components_read_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/scope",
        "build/writers/scope-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_every_declaration_has_its_provenance() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_check(
        &[("scope", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/scope/machine.spec"],
    );
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// The expression and the dependencies of the binding `name` of `unit`.
fn binding(unit: &str, name: &str) -> (String, String) {
    let all = instances(unit);
    let (ty, fields) = all
        .get(name)
        .unwrap_or_else(|| panic!("no instance {name} in\n{unit}"));
    assert_eq!(ty, "Binding", "{name}");
    (
        literal(&fields["expression"]),
        fields.get("dependencies").cloned().unwrap_or_default(),
    )
}

fn units() -> BTreeMap<String, String> {
    let (_, answer) = answer(DIR);
    answer.units.into_iter().map(|u| (u.path, u.text)).collect()
}

/// An Each item compared with a field: the item is a path and a
/// dependency, as the key and the text that show it are.
#[test]
fn an_item_in_scope_is_a_path() {
    let units = units();
    let unit = &units["StateList.spec"];
    assert_eq!(
        binding(unit, "stateList_n4_test"),
        (
            "state == machine.initial".into(),
            r#"["state", "machine.initial"]"#.into()
        )
    );
    assert_eq!(binding(unit, "stateList_n2_key").1, r#"["state"]"#);
}

/// A bare name in no scope is a member, beside a path or a parameter.
#[test]
fn a_name_in_no_scope_is_a_member() {
    let units = units();
    assert_eq!(
        binding(&units["NaturalHint.spec"], "naturalHint_n1_test"),
        ("input.kind == Natural".into(), r#"["input.kind"]"#.into())
    );
    assert_eq!(
        binding(&units["KindBadge.spec"], "kindBadge_n1_test"),
        ("kind == Member".into(), r#"["kind"]"#.into())
    );
}

/// The answer of the reader to one component `Probe.jsx`, with the model
/// of `.model/`, the console's transport and the kit's units.
fn read_probe(args: &str, template: &str) -> spec_protocol::ReaderAnswer {
    let text = format!("---\nsummary: A probe.\nargs:\n{args}---\n{template}");
    let request = common::request_with(
        vec![File {
            path: "Probe.jsx".into(),
            text,
        }],
        common::with_of("console/screens"),
        common::package_of("console/screens"),
    );
    ui_reader::read(&request)
}

/// The unit the reader writes for one component `Probe.jsx`.
fn probe(args: &str, template: &str) -> String {
    let answer = read_probe(args, template);
    assert_eq!(answer.diagnostics, vec![]);
    answer.units[0].text.clone()
}

/// The one diagnostic the reader answers for `Probe.jsx`, which writes no
/// unit.
fn refused(args: &str, template: &str) -> Diagnostic {
    let answer = read_probe(args, template);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1, "{:#?}", answer.diagnostics);
    answer.diagnostics[0].clone()
}

/// An item is in scope in the repeated child only: after its Each the same
/// name is a member again, which the model holds to the type of the other
/// side, a Text without members (D45, D62).
#[test]
fn an_item_leaves_scope_with_its_each() {
    let template = "<Stack id=\"s\">\n  <Each of={type.states} as=\"state\">\n    <Badge id=\"b\" key={state}>{state}</Badge>\n  </Each>\n  <If test={type.name == state}>\n    <Badge id=\"c\">c</Badge>\n  </If>\n</Stack>\n";
    let d = refused("  type: ui::ServiceType\n", template);
    assert_eq!(d.code, "jsx-invalid");
    assert_eq!(
        d.message,
        "member: `state` names nothing in scope, and `type.name`, a Text, has no members"
    );
}

/// A name in scope is a path even where a member is spelled the same: the
/// scope comes first.
#[test]
fn the_scope_shadows_a_member() {
    let unit = probe(
        "  type: ui::ServiceType\n",
        "<Stack id=\"s\">\n  <Each of={type.states} as=\"Failed\">\n    <Stack id=\"t\" key={Failed}>\n      <If test={Failed == type.name}>\n        <Badge id=\"c\">c</Badge>\n      </If>\n    </Stack>\n  </Each>\n</Stack>\n",
    );
    assert_eq!(
        binding(&unit, "probe_n3_test"),
        (
            "Failed == type.name".into(),
            r#"["Failed", "type.name"]"#.into()
        )
    );
}

/// A Query scope is in scope in its body and a form scope in its element,
/// and neither outside them: inside, each is a path the model types
/// (`ui::Loaded<A>`, `ui::FormScope<A>`); outside, the name is a member
/// again, which a Text has none of.
#[test]
fn query_and_form_scopes_are_in_scope() {
    let form = "<Column id=\"f\" role=\"group\" control=\"Form\" label=\"Send\" as=\"form\" onSubmit={fireEvent(path: type.listPath, id: type.name, event: type.name, args: form.draft)}>\n      <If test={form.error != list.error}>\n        <Badge id=\"c\">c</Badge>\n      </If>\n    </Column>";
    let inside = format!(
        "<Stack id=\"s\">\n  <Query source=\"instances\" path={{type.listPath}} as=\"list\">\n    {form}\n  </Query>\n</Stack>\n"
    );
    let unit = probe("  type: ui::ServiceType\n", &inside);
    assert_eq!(
        binding(&unit, "probe_n3_test"),
        (
            "form.error != list.error".into(),
            r#"["form.error", "list.error"]"#.into()
        )
    );
    let outside = format!(
        "<Stack id=\"s\">\n  <Query source=\"instances\" path={{type.listPath}} as=\"list\">\n    {form}\n  </Query>\n  <If test={{type.name == list}}>\n    <Badge id=\"d\">d</Badge>\n  </If>\n</Stack>\n"
    );
    let d = refused("  type: ui::ServiceType\n", &outside);
    assert_eq!(
        d.message,
        "member: `list` names nothing in scope, and `type.name`, a Text, has no members"
    );
}

/// The slot is a name in scope.
#[test]
fn the_slot_is_in_scope() {
    let unit = probe(
        "  id: Text\n  children: html\n",
        "<Column id={id}>\n  <If test={id == children}>\n    <Badge id=\"c\">c</Badge>\n  </If>\n  <Column id=\"body\">{children}</Column>\n</Column>\n",
    );
    assert_eq!(
        binding(&unit, "probe_n1_test"),
        ("id == children".into(), r#"["id", "children"]"#.into())
    );
}

/// `present(path)` and `absent(path)` ask whether the value a path reads is
/// there, and so does a path beside the name `absent`, spec's literal of
/// the absent value (spec docs/contracts.md:227 at the writers' pin), which
/// is no member and no name in scope (D191). The path is of any type, one
/// whose members the reader does not know among them, and is the one
/// dependency of the binding, whose text is as authored.
#[test]
fn a_test_asks_whether_the_value_of_a_path_is_absent() {
    let template = |test: &str| {
        format!(
            "<Stack id=\"s\">\n  <If test={{{test}}}>\n    <Badge id=\"c\">c</Badge>\n  </If>\n</Stack>\n"
        )
    };
    let typed = "  type: ui::ServiceType\n";
    for (args, test, reads) in [
        (typed, "present(type.name)", "type.name"),
        (typed, "absent(type.name)", "type.name"),
        (typed, "type.name == absent", "type.name"),
        (typed, "absent != type.states", "type.states"),
        ("  x: Value\n", "x == absent", "x"),
        ("  x: Value\n", "absent(x)", "x"),
    ] {
        assert_eq!(
            binding(&probe(args, &template(test)), "probe_n1_test"),
            (test.into(), format!("[\"{reads}\"]")),
            "{test}"
        );
    }
    for (test, message) in [
        (
            "present(type.nothing)",
            "path: `type.nothing`: `ui::ServiceType` has no field `nothing`",
        ),
        (
            "type.nothing == absent",
            "path: `type.nothing`: `ui::ServiceType` has no field `nothing`",
        ),
        ("present(state)", "path: `state` names nothing in scope"),
        (
            "absent == absent",
            "comparison: `absent` beside `absent` asks of no value",
        ),
        (
            "count(type.states) < absent",
            "path: `absent` names nothing in scope",
        ),
    ] {
        let d = refused(typed, &template(test));
        assert_eq!(
            (d.code.as_str(), d.message.as_str()),
            ("jsx-invalid", message),
            "{test}"
        );
    }
}
