//! Names resolved against the request's model (S-4, records/console-design.md
//! D62): a request (spec-plugin/2 on) carries the model of the `--with`
//! sources, the reader resolves a component's names against it, and what
//! does not resolve is an error `jsx-invalid` at its JSX position, with a
//! refused coverage entry, and no unit. A request without a model is refused
//! by the reader's own diagnostic `jsx-model` where a construct needs one.

mod common;

use spec_protocol::{File, Status};

/// The package of the console's units (D73), where its transport lies.
const PACKAGE: &str = "ui::console";

/// The console's `--with` sources: `.model/`, its transport and the kit's
/// units.
fn with() -> &'static [&'static str] {
    common::with_of("console/screens")
}

fn probe_file(args: &str, template: &str) -> File {
    File {
        path: "Probe.jsx".into(),
        text: format!("---\nsummary: A probe.\nargs:\n{args}---\n{template}"),
    }
}

/// The one refusal of `Probe.jsx`: its message and the bytes of its span,
/// which the coverage entry names too.
fn refusal(args: &str, template: &str) -> (String, String) {
    let file = probe_file(args, template);
    let request = common::request_with(vec![file.clone()], with(), PACKAGE);
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty(), "{:#?}", answer.units);
    assert_eq!(answer.diagnostics.len(), 1, "{:#?}", answer.diagnostics);
    let d = &answer.diagnostics[0];
    assert_eq!(d.code, "jsx-invalid", "{}", d.message);
    let span = d.span.as_ref().expect("a span");
    assert_eq!(span.file, "Probe.jsx");
    let bytes = file.text[span.start as usize..span.end as usize].to_string();
    let refused: Vec<_> = answer
        .coverage
        .entries
        .iter()
        .filter(|c| c.status == Status::Refused)
        .collect();
    assert_eq!(refused.len(), 1);
    assert_eq!(
        (refused[0].source.start, refused[0].source.end),
        (Some(span.start), Some(span.end))
    );
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    (d.message.clone(), bytes)
}

const TYPE: &str = "  type: ui::ServiceType\n";
const INPUT: &str = "  input: ui::ServiceInput\n";

#[test]
fn misspelled_field_refused_path() {
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Each of={type.feilds} as=\"field\">\n    <Badge id=\"b\" key={field.name}>{field.name}</Badge>\n  </Each>\n</Stack>\n"
        ),
        (
            "path: `type.feilds`: `ui::ServiceType` has no field `feilds`".into(),
            "type.feilds".into()
        )
    );
}

#[test]
fn unknown_parameter_type_refused() {
    assert_eq!(
        refusal(
            "  type: ui::ServiceTyp\n",
            "<Stack id=\"s\">\n  <Heading id=\"h\">x</Heading>\n</Stack>\n"
        ),
        (
            "parameter: the type `ui::ServiceTyp` of `type`: the model has no type `ui::ServiceTyp`"
                .into(),
            "ui::ServiceTyp".into()
        )
    );
}

#[test]
fn unknown_member_refused() {
    assert_eq!(
        refusal(
            INPUT,
            "<Stack id=\"s\">\n  <If test={input.kind == Txt}>\n    <Badge id=\"b\">t</Badge>\n  </If>\n</Stack>\n"
        ),
        (
            "member: `Txt` is no member of ui::ValueKind, the type of `input.kind`: Text, Natural, \
             Int, Decimal, Duration, Bool, Member, Optional, List, Map, Other"
                .into(),
            "Txt".into()
        )
    );
}

#[test]
fn phase_member_checks_inline_enum() {
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Query source=\"instances\" path={type.listPath} as=\"list\">\n    <If test={list.phase == Failing}>\n      <Badge id=\"b\">f</Badge>\n    </If>\n  </Query>\n</Stack>\n"
        ),
        (
            "member: `Failing` is no member of Loading | Ready | Failed | Disposed, the type of \
             `list.phase`: Loading, Ready, Failed, Disposed"
                .into(),
            "Failing".into()
        )
    );
}

#[test]
fn comparison_rejects_mixed_kinds() {
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Each of={type.fields} as=\"field\">\n    <Stack id=\"f\" key={field.name}>\n      <If test={field.name == field.scope}>\n        <Badge id=\"b\">x</Badge>\n      </If>\n    </Stack>\n  </Each>\n</Stack>\n"
        ),
        (
            "comparison: `field.name` is a Text and `field.scope` a Bool: values of different \
             kinds are unequal"
                .into(),
            "field.name == field.scope".into()
        )
    );
}

#[test]
fn test_requires_bool_each_list() {
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <If test={type.name}>\n    <Badge id=\"b\">x</Badge>\n  </If>\n</Stack>\n"
        ),
        (
            "test: `type.name` is a Text; a test is a Bool".into(),
            "type.name".into()
        )
    );
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Each of={type.name} as=\"c\">\n    <Badge id=\"b\" key={c}>x</Badge>\n  </Each>\n</Stack>\n"
        ),
        (
            "of: `type.name` is a Text; an Each repeats a list or a set".into(),
            "type.name".into()
        )
    );
}

#[test]
fn unknown_use_field_refused() {
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Query source=\"instance\" path={type.listPath} as=\"list\">\n    <Badge id=\"b\">x</Badge>\n  </Query>\n</Stack>\n"
        ),
        (
            "source: the model has no ui::HttpUse `instance`".into(),
            "source=\"instance\"".into()
        )
    );
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Query source=\"instances\" pathh={type.listPath} as=\"list\">\n    <Badge id=\"b\">x</Badge>\n  </Query>\n</Stack>\n"
        ),
        (
            "argument: the use `instances` has no field `pathh`; its fields are `path`".into(),
            "pathh={type.listPath}".into()
        )
    );
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Query source=\"fire\" path={type.listPath} as=\"list\">\n    <Badge id=\"b\">x</Badge>\n  </Query>\n</Stack>\n"
        ),
        (
            "source: the use `fire` is no query".into(),
            "source=\"fire\"".into()
        )
    );
}

#[test]
fn unknown_action_arguments_refused() {
    let form = |call: &str| {
        format!(
            "<Column id=\"f\" role=\"group\" control=\"Form\" label=\"Send\" as=\"form\" onSubmit={{{call}}}>\n  <SubmitButton id=\"go\">Go</SubmitButton>\n</Column>\n"
        )
    };
    assert_eq!(
        refusal(TYPE, &form("fireEvnt(path: type.listPath)")),
        (
            "action: the model has no ui::Action `fireEvnt`".into(),
            "fireEvnt".into()
        )
    );
    assert_eq!(
        refusal(
            TYPE,
            &form(
                "fireEvent(path: type.listPath, id: type.name, event: type.name, args: form.draft, extra: type.name)"
            )
        ),
        (
            "argument: the action `fireEvent` has no parameter `extra`; it takes `path`, \
             `id`, `event`, `args`"
                .into(),
            "extra".into()
        )
    );
    assert_eq!(
        refusal(
            TYPE,
            &form("fireEvent(path: type.listPath, id: type.name, args: form.draft)")
        ),
        (
            "argument: no argument for the parameter `event` of the action `fireEvent`".into(),
            "fireEvent(path: type.listPath, id: type.name, args: form.draft)".into()
        )
    );
}

#[test]
fn call_checks_component_parameters() {
    assert_eq!(
        refusal(
            TYPE,
            "<Stack id=\"s\">\n  <Paragraph id=\"b\" tone=\"warn\">x</Paragraph>\n</Stack>\n"
        ),
        (
            "argument: <Paragraph> declares no parameter `tone`; it takes `id`".into(),
            "tone=\"warn\"".into()
        )
    );
    assert_eq!(
        refusal(TYPE, "<Stack id=\"s\">\n  <Nope id=\"n\" />\n</Stack>\n"),
        (
            "call: no component of that name: <Nope>".into(),
            "<Nope id=\"n\" />".into()
        )
    );
}

/// Without a model the reader refuses where a construct needs one, with its
/// own diagnostic at that construct; a component that needs none, without
/// parameters, calls, controls or events, reads as before.
#[test]
fn request_without_model_refused() {
    let inputs: Vec<File> = common::files("console/screens", ".jsx")
        .into_iter()
        .map(|path| File {
            text: common::text(&path),
            path,
        })
        .collect();
    let request = common::request_in(inputs.clone(), PACKAGE);
    assert_eq!(request.model, None);
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), inputs.len());
    for (d, input) in answer.diagnostics.iter().zip(&inputs) {
        assert_eq!(d.code, "jsx-model");
        assert!(
            d.message.starts_with(
                "model: a parameter's type resolves against the model the units join, and the \
                 request carries none"
            ),
            "{}",
            d.message
        );
        let span = d.span.as_ref().expect("a span");
        assert_eq!(span.file, input.path);
        let bytes = &input.text[span.start as usize..span.end as usize];
        assert!(bytes.starts_with("ui::"), "{bytes}");
    }

    let plain = File {
        path: "Plain.jsx".into(),
        text: "---\n---\n<Column id=\"plain\" role=\"group\" label=\"Read only\" />\n".into(),
    };
    let answer = ui_reader::read(&common::request_in(vec![plain], PACKAGE));
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.units.len(), 1);
}

const INSTANCE: &str = "  instance: ui::ServiceInstance\n";

/// With the values typed (S-2: `ValueEntry.value`, `FormScope.draft` and
/// the action's `args` are `Value`s), every path resolves: in a text run
/// and in an action's argument too, and one into a `Value` reads its `kind`
/// or its `items` only (records/console-design.md D117).
#[test]
fn value_path_reads_kind_items() {
    let entries = |run: &str| {
        format!(
            "<Stack id=\"s\">\n  <Each of={{instance.values}} as=\"entry\">\n    <Paragraph id=\"v\" key={{entry.field}}>{run}</Paragraph>\n  </Each>\n</Stack>\n"
        )
    };
    assert_eq!(
        refusal(INSTANCE, &entries("{entry.field} = {entry.valeu}")),
        (
            "path: `entry.valeu`: `ui::ValueEntry` has no field `valeu`".into(),
            "entry.valeu".into()
        )
    );
    assert_eq!(
        refusal(INSTANCE, &entries("{entry.value.kind} {entry.value.value}")),
        (
            "path: `entry.value.value`: a Value has no field `value`; a path reads its `kind` and its `items`".into(),
            "entry.value.value".into()
        )
    );
}

/// A value given for a parameter is of its kind: an action's argument and
/// a call's attribute.
#[test]
fn mismatched_argument_kind_refused() {
    assert_eq!(
        refusal(
            TYPE,
            "<Column id=\"f\" role=\"group\" control=\"Form\" label=\"Send\" as=\"form\" onSubmit={fireEvent(path: type.states, id: type.name, event: type.name, args: form.draft)}>\n  <SubmitButton id=\"go\">Go</SubmitButton>\n</Column>\n"
        ),
        (
            "argument: a List<Text> for the parameter `path` of the action `fireEvent`, a \
             Text"
                .into(),
            "path: type.states".into()
        )
    );
    assert_eq!(
        refusal(
            TYPE,
            "<Tabs id=\"t\" label=\"Types\">\n  <Tab id=\"type\" label={type.states}>\n    <Badge id=\"b\">x</Badge>\n  </Tab>\n</Tabs>\n"
        ),
        (
            "argument: a List<Text> for the parameter `label` of <Tab>, a Text".into(),
            "label={type.states}".into()
        )
    );
}
