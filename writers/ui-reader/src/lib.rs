//! The reader `jsx` of entaxis-ui (records/console-design.md §3): `.jsx`
//! component files read into source units of the entaxis-ui IR. Published
//! requests use Spec 0.1 and draft /4 uses Spec 0.3 (Spec
//! `docs/plugins.md` §6.2, §6.5) with the provenance of every declaration
//! and the coverage of every construct.
//!
//! The slice reads the constructs of §3.2 and the kit's of §3.6 (crate
//! `jsx_syntax`) and refuses every other one with a diagnostic
//! `jsx-<class>` naming its corpus row or class; an error writes nothing
//! (D9). The request carries the model the units join (S-4, D62:
//! `ReaderRequest.model`, the `--with` sources checked by themselves), and
//! the reader resolves a component's names against it, reporting what does
//! not resolve at the JSX position (module `resolve`): a tag names an input
//! component or a component of the model, an attribute a parameter of it,
//! a Query's source a use, an event's action an action, a typed path the
//! fields of its types, a member the closed set of the other side. A
//! request without a model is refused by `jsx-model` where a construct
//! needs one. A parameter's type is written as authored, a plain value
//! (`Text`) as well as an IR type (`ui::Service`), once it resolves; a
//! component without `args` has no parameters: nothing is inferred. A
//! one-name operand of `==` or `!=` is a field path when it names a name in
//! scope (a parameter, the slot, an enclosing Each item, Query or form
//! scope), and a closed-set member otherwise (D21, D45).
//!
//! Package (D73): every unit declares the package the request's one
//! option, `package`, names (`spec read jsx kit --option package=ui::kit`),
//! so `spec install` takes it (spec `docs/manifest.md` §11, `root-package`);
//! a request without it is refused. The units name each other bare, a
//! component of the model in another package by its qualified name, and an
//! action or a use as written, which spec resolves in the units' package and
//! then in the root package, as the reader does.
//!
//! Names (§3.1, D14, D20, D26): `X.jsx` is the Component `x` with symbol
//! `X`, and a kit component's file `kit/X.jsx` the Component `kitX`; every
//! other instance is `<component>_<role>`, with `_n<k>` the Body of the
//! k-th node in preorder (an Else is no node, `{children}` is) and `_p_`,
//! `_s_children` (the SlotDecl), `_call`, `_repeat`, `_choose`, `_query`,
//! `_program` (the ProgramScope of a `<Program>`, records/run-host-design.md),
//! `_el`, `_sem`, `_app`, `_children`, `_text` (the Body of a call's text
//! body), `_runs` (the TextRuns of a call's text body or of a Text),
//! `_r<i>`, `_slot` (a SlotRef), `_a_<attr>`, `_x_<name>`, `_v`, `_test`,
//! `_of`, `_key_<letters>` (the key of a repetition of the k-th node, k in
//! letters, D196), `_<attr>` (the TextRuns or Binding of a portable kind's
//! attribute, `_id` the Binding of a bound id), `_<event>` (an
//! EventBinding), `_<code>Message` (the MessageText of a message attribute
//! of an element or a Query) with `_text`, its TextRuns, and `_message`
//! (the Message an argument of a call gives, D83).

pub mod old;
mod resolve;
mod types;
pub mod v4;

use std::collections::{BTreeMap, BTreeSet};

use jsx_syntax::{
    Attribute, Call, CallBody, Class, CompareOp, Component, Each, Element, Expr, GRAPH_BINDINGS,
    If, Inline, Key, LINK_DESTINATIONS, Node, PortableKind, Program, Query, Refusal,
    STAGE_BINDINGS, STAGE_TEXTS, Span, TextBody, TextRun, Value, is_message, message_code,
};
use spec_model::{BinOp, Expr as SpecExpr, Value as SpecValue};
use spec_protocol::{
    CoverageEntry, Diagnostic, File, Location, Provenance, ReaderAnswer, ReaderRequest,
    RefusalClass, Severity,
};

/// The reader's name in a plugin declaration (`spec read jsx`).
pub const READER: &str = "jsx";

/// The kit components a template may call: the components of `kit/`. An
/// input of one of these names is that kit component, written as the
/// instance `kit<Name>` (D18, IR-8), so `spec read jsx kit` writes the kit
/// and every call of it resolves without the kit among the inputs.
pub const KIT: [&str; 119] = [
    "AccessNotice",
    "ActionButton",
    "ActionRow",
    "Age",
    "AppShell",
    "Available",
    "Badge",
    "Brand",
    "BulletList",
    "Card",
    "CardGrid",
    "Checkbox",
    "ChipRow",
    "Choice",
    "ClockTime",
    "Code",
    "CodeEditor",
    "CodeView",
    "Collection",
    "CopyButton",
    "DataTable",
    "DecimalField",
    "DeclaredTable",
    "DerivedTable",
    "Disclosure",
    "DurationCell",
    "DurationField",
    "EmptyCell",
    "ExternalLink",
    "FieldTable",
    "FigureCell",
    "Filter",
    "FilterCount",
    "FilterOption",
    "Filtered",
    "Form",
    "Heading",
    "Hub",
    "HubAfter",
    "HubBefore",
    "HubCenter",
    "HubNode",
    "HubNodes",
    "Inline",
    "IntegerField",
    "Item",
    "Kpi",
    "KpiHead",
    "KpiLabel",
    "KpiLine",
    "KpiRow",
    "KpiTrend",
    "KpiUnit",
    "KpiValue",
    "Label",
    "LargestCell",
    "LevelList",
    "ListField",
    "MachineGraph",
    "MapField",
    "Menu",
    "Meter",
    "NaturalField",
    "NumberedList",
    "OpenRow",
    "Option",
    "OptionalField",
    "PageFooter",
    "PageHeader",
    "PageMain",
    "PageNav",
    "Panel",
    "PanelFooter",
    "PanelGrid",
    "PanelHeader",
    "Paragraph",
    "PartsBar",
    "Pill",
    "Properties",
    "Property",
    "PropertyChip",
    "PropertyName",
    "PropertyNote",
    "PropertyValue",
    "Quotation",
    "RankedBar",
    "RankedBars",
    "RingChart",
    "RingSlice",
    "RollUpTable",
    "RowHead",
    "RowList",
    "RunLine",
    "RunLog",
    "RunStatus",
    "SectionHeading",
    "SegmentedTabs",
    "SiteShell",
    "SortHeader",
    "Split",
    "Stack",
    "StatTile",
    "Status",
    "Step",
    "StepTrack",
    "Subheading",
    "SubmitButton",
    "SumCell",
    "Tab",
    "TableCaption",
    "TableCell",
    "TableHeader",
    "Tabs",
    "TextField",
    "TextLink",
    "Toolbar",
    "Unavailable",
    "View",
    "Views",
];

/// The attributes of a meter's numbers, each the field of its name
/// (records/console-design.md D105): its range, its low and high part and
/// its best value.
const METER: [&str; 5] = ["min", "max", "low", "high", "optimum"];

/// The attributes of a code editor and a code view, each a binding on its
/// Text, the lines of a text field (D240), a line's points (D219), the times of a Time (D221) and the figure of a
/// Cell (D222), written as the Element's field of its name (D129, D131, D134 to
/// D136).
const BOUND_ATTRIBUTES: [&str; 14] = [
    "number",
    "duration",
    "digits",
    "points",
    "since",
    "until",
    "asOf",
    "at",
    "markers",
    "tabIndents",
    "lines",
    "file",
    "initial",
    "rows",
];

/// The reader's one option: the package every unit of the request declares
/// (D73), `--option package=<name>` of `spec read`.
pub const PACKAGE: &str = "package";

/// The answer to a request of the reader [`READER`].
pub fn read(request: &ReaderRequest) -> ReaderAnswer {
    let types = request.model.as_ref().map(types::Types::of_v1);
    read_with(
        &request.options,
        &request.inputs,
        types.as_ref(),
        SourceSyntax::Spec01,
    )
}

/// The protocol selects the grammar for the same resolved declarations.
/// Keep field values, coverage and source locations common to both.
#[derive(Clone, Copy)]
enum SourceSyntax {
    Spec01,
    Spec03,
}

impl SourceSyntax {
    fn reference(self, mut name: String, roots: &BTreeSet<String>) -> String {
        if matches!(self, Self::Spec03) && roots.contains(&name) {
            name.insert_str(0, "::");
        }
        name
    }
}

/// The answer to the inputs `inputs` with the options `options`, names
/// resolved against `types`, the model the request carries in either
/// version (module `types`).
fn read_with(
    options: &BTreeMap<String, String>,
    inputs_given: &[File],
    types: Option<&types::Types<'_>>,
    syntax: SourceSyntax,
) -> ReaderAnswer {
    let mut answer = ReaderAnswer::new(Vec::new());
    let package = package_of(options, &[], &mut answer);
    struct Input<'r> {
        file: &'r str,
        stem: &'r str,
        component: Option<Component>,
    }
    let mut inputs: Vec<Input<'_>> = Vec::new();
    let mut stems: BTreeMap<&str, &str> = BTreeMap::new();
    for input in inputs_given {
        let (file, text) = (input.path.as_str(), input.text.as_str());
        let whole =
            |class, kind: &str, reason: String| Refusal::new(kind, class, reason, 0, text.len());
        let Some(stem) = file
            .strip_suffix(".jsx")
            .map(|p| p.rsplit('/').next().unwrap_or(p))
        else {
            refuse(
                &mut answer,
                file,
                &whole(
                    Class::OutOfScope,
                    "file",
                    "the reader reads `.jsx` files".into(),
                ),
            );
            continue;
        };
        let kit = KIT.contains(&stem);
        let refused = if !valid_stem(stem) {
            Some(format!(
                "a component file is named [A-Z][A-Za-z0-9]*.jsx, not `{stem}.jsx`"
            ))
        } else if kit && !in_kit(file) {
            Some(format!("the kit has a component named {stem}"))
        } else if !kit && in_kit(file) {
            Some(format!("the kit has no component named {stem}"))
        } else {
            stems
                .get(stem)
                .map(|first| format!("a component named {stem} is read from {first}"))
        };
        if let Some(reason) = refused {
            refuse(&mut answer, file, &whole(Class::Invalid, "file", reason));
            continue;
        }
        stems.insert(stem, file);
        let parsed = jsx_syntax::parse(text);
        for r in &parsed.refusals {
            refuse(&mut answer, file, r);
        }
        inputs.push(Input {
            file,
            stem,
            component: parsed.component,
        });
    }

    // The components a template may call among the inputs, with the
    // parameters each declares.
    let callable: resolve::Inputs = inputs
        .iter()
        .filter_map(|i| {
            let c = i.component.as_ref()?;
            let params = c
                .parameters()
                .iter()
                .map(|p| (p.name.clone(), p.value_type.clone()))
                .collect();
            Some((i.stem.to_string(), (component_ref(i.stem), params)))
        })
        .collect();
    let mut names = BTreeMap::new();
    for input in &mut inputs {
        let Some(component) = &input.component else {
            continue;
        };
        if package.is_empty() {
            continue;
        }
        // Names resolve against the model the units join (S-4); a request
        // without one is refused where a construct needs it.
        match types {
            Some(types) => {
                let (problems, resolved) =
                    resolve::Resolver::new(types, &callable, package).component(component);
                for p in &problems {
                    let r = Refusal::new(p.kind, Class::Invalid, p.reason.clone(), 0, 0);
                    refuse(&mut answer, input.file, &Refusal { span: p.span, ..r });
                }
                if !problems.is_empty() {
                    input.component = None;
                }
                names.insert(input.file, resolved);
            }
            None => {
                if let Some((span, what)) = resolve::needs_model(component, &callable) {
                    answer.diagnostics.push(Diagnostic::error(
                        "jsx-model",
                        format!(
                            "model: {what} resolves against the model the units join, and the \
                             request carries none (ReaderRequest.model): read with --with .model and the \
                             sources the inputs name"
                        ),
                        Some(spec_protocol::Span {
                            file: input.file.to_string(),
                            start: span.start,
                            end: span.end,
                        }),
                    ));
                    input.component = None;
                }
            }
        }
    }

    let failed = answer
        .diagnostics
        .iter()
        .any(|d| d.severity == Severity::Error);
    for input in &inputs {
        let Some(component) = &input.component else {
            continue;
        };
        let mut resolved: resolve::References = names.remove(input.file).unwrap_or_default();
        if matches!(syntax, SourceSyntax::Spec03) {
            // Calls among inputs belong to the unit's own package. A bare
            // model identity instead names a component at the root.
            for (tag, name) in &mut resolved.calls {
                if !callable.contains_key(tag) && !name.contains("::") {
                    name.insert_str(0, "::");
                }
            }
        }
        let unit =
            Lower::new(input.file, input.stem, package, resolved, syntax).component(component);
        give(&mut answer, package, input.file, unit, failed);
    }
    answer
}

/// The package the units declare, the option [`PACKAGE`], or none with what is
/// wrong with it. Beside it the reader takes the options `others`.
fn package_of<'o>(
    options: &'o BTreeMap<String, String>,
    others: &[&str],
    answer: &mut ReaderAnswer,
) -> &'o str {
    let others: String = others.iter().map(|o| format!(" and `{o}`")).collect();
    for name in options.keys() {
        if name != PACKAGE && !others.contains(&format!("`{name}`")) {
            let alone = if others.is_empty() { " alone" } else { "" };
            answer.diagnostics.push(Diagnostic::error(
                "jsx-invalid",
                format!(
                    "option: the reader jsx reads the option `{PACKAGE}`{others}{alone}; `{name}` \
                     is refused"
                ),
                None,
            ));
        }
    }
    // Without a package no name resolves as spec would resolve it in the
    // units, so the reader resolves none and writes nothing.
    match options.get(PACKAGE) {
        Some(name) => match package_problem(name) {
            None => name.as_str(),
            Some(why) => {
                answer.diagnostics.push(Diagnostic::error(
                    "jsx-invalid",
                    format!("option: the package `{name}` {why}"),
                    None,
                ));
                ""
            }
        },
        None => {
            answer.diagnostics.push(Diagnostic::error(
                "jsx-invalid",
                format!(
                    "option: the reader jsx needs the option `{PACKAGE}`, the package every unit \
                     declares (`--option {PACKAGE}=<name>`): spec install refuses a unit without \
                     one (root-package)"
                ),
                None,
            ));
            ""
        }
    }
}

/// Adds the unit that `file` gives to the answer, its coverage alone when the
/// request `failed`.
fn give(answer: &mut ReaderAnswer, package: &str, file: &str, unit: Unit, failed: bool) {
    answer.coverage.entries.extend(unit.coverage);
    if failed {
        return;
    }
    // A declaration's node is its qualified name, as the model's spans name it
    // (`instance:ui::kit::kitStack`).
    let node = |name: &str| format!("instance:{package}::{name}");
    let provenance = |node: String, span: Span| Provenance {
        unit: unit.path.clone(),
        node,
        source: Location::range(file, span.start, span.end),
    };
    let instances = unit.instances.iter();
    let instances = instances.map(|(name, span)| provenance(node(name), *span));
    answer.provenance.extend(instances);
    // A literal attribute in a plain field has the provenance of its value
    // (S-3, spec-plugin/2), so a diagnostic of that value maps to the
    // attribute.
    let values = unit
        .values
        .iter()
        .map(|(name, field, span)| provenance(format!("{}/value:{field}", node(name)), *span));
    answer.provenance.extend(values);
    answer.units.push(File {
        path: unit.path,
        text: unit.text,
    });
}

/// Whether `file` is in a directory named `kit`, as the kit's own files
/// `kit/<Name>.jsx` are.
fn in_kit(file: &str) -> bool {
    let mut parts = file.rsplit('/');
    parts.next();
    parts.next() == Some("kit")
}

fn valid_stem(stem: &str) -> bool {
    let mut chars = stem.chars();
    chars.next().is_some_and(|c| c.is_ascii_uppercase()) && chars.all(|c| c.is_ascii_alphanumeric())
}

/// Why `name` is no package the units may declare, if it is not (D73): a
/// package name of spec's grammar (identifiers joined by `::`, spec
/// `docs/grammar.md`), outside the standard library, which every unit pins,
/// and other than the IR's own package `ui`, which holds the IR alone.
fn package_problem(name: &str) -> Option<&'static str> {
    const KEYWORDS: [&str; 11] = [
        "type", "connect", "require", "on", "when", "implies", "and", "or", "not", "true", "false",
    ];
    let identifier = |s: &str| {
        let mut chars = s.chars();
        chars
            .next()
            .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
            && chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
            && !KEYWORDS.contains(&s)
    };
    let segments: Vec<&str> = name.split("::").collect();
    if !segments.iter().all(|s| identifier(s)) {
        Some("is no package name: identifiers joined by `::`")
    } else if segments[0] == "std" {
        Some("is a package of spec's standard library")
    } else if name == "ui" {
        Some("is the IR's package, which holds the IR alone")
    } else {
        None
    }
}

fn class(c: Class) -> RefusalClass {
    match c {
        Class::Unsupported => RefusalClass::Unsupported,
        Class::Inexpressible => RefusalClass::Inexpressible,
        Class::OutOfScope => RefusalClass::OutOfScope,
        Class::Invalid => RefusalClass::Invalid,
    }
}

/// A refused construct: a coverage entry and a diagnostic `jsx-<class>`,
/// an error but for out-of-scope, which is a note (§3.5).
fn refuse(answer: &mut ReaderAnswer, file: &str, r: &Refusal) {
    let c = class(r.class);
    let (start, end) = (r.span.start, r.span.end);
    answer.coverage.entries.push(CoverageEntry::refused(
        Location::range(file, start, end),
        &r.kind,
        c,
        r.reason.clone(),
    ));
    let severity = if r.class == Class::OutOfScope {
        Severity::Note
    } else {
        Severity::Error
    };
    answer.diagnostics.push(Diagnostic {
        severity,
        ..Diagnostic::error(
            format!("jsx-{}", c.name()),
            format!("{}: {}", r.kind, r.reason),
            Some(spec_protocol::Span {
                file: file.to_string(),
                start,
                end,
            }),
        )
    });
}

/// The instance name of the component a tag names.
fn component_ref(name: &str) -> String {
    if KIT.contains(&name) {
        format!("kit{name}")
    } else {
        lower_first(name)
    }
}

fn lower_first(name: &str) -> String {
    let mut chars = name.chars();
    chars
        .next()
        .map(|c| c.to_ascii_lowercase().to_string() + chars.as_str())
        .unwrap_or_default()
}

fn upper_first(name: &str) -> String {
    let mut chars = name.chars();
    chars
        .next()
        .map(|c| c.to_ascii_uppercase().to_string() + chars.as_str())
        .unwrap_or_default()
}

/// A spec 0.1 text literal.
fn text(s: &str) -> String {
    SpecValue::Text {
        value: s.to_string(),
    }
    .canonical()
}

fn list(items: &[String]) -> String {
    format!("[{}]", items.join(", "))
}

/// Whether the operand `e` of `==` or `!=` is a bare name the writer
/// resolves as a closed-set member: one name that names nothing in `scope`
/// (D21, D45). A name in scope is a field path, whatever it is compared
/// with: the scope comes first. The name `absent` is spec's literal of the
/// absent value before both (D191), whose canonical text is a member's.
fn is_member(e: &Expr, scope: &[String]) -> bool {
    resolve::is_absent(e)
        || matches!(e, Expr::Path { segments, .. } if segments.len() == 1 && !scope.contains(&segments[0]))
}

/// The spec 0.1 expression of a slice expression. A one-name operand of
/// `==` or `!=` and the one-name value of a count (D178) is a member unless
/// it names a name in `scope`; a one-name expression standing alone and an
/// operand of an ordering are field paths.
fn spec_expr(e: &Expr, whole: bool, scope: &[String]) -> SpecExpr {
    match e {
        Expr::Path { segments, .. } if !whole && is_member(e, scope) => SpecExpr::Member {
            name: segments[0].clone(),
        },
        Expr::Path { segments, .. } => SpecExpr::Field {
            path: segments.join("."),
        },
        Expr::Text { value, .. } => SpecExpr::Lit {
            value: SpecValue::Text {
                value: value.clone(),
            },
        },
        Expr::Bool { value, .. } => SpecExpr::Lit {
            value: SpecValue::Bool { value: *value },
        },
        Expr::Nat { value, .. } => SpecExpr::Lit {
            value: SpecValue::Nat { value: *value },
        },
        // A decimal is the member its canonical numeral names, a duration its
        // milliseconds (contracts §1, Values; D148): `1.5`, `1500ms`.
        Expr::Decimal { numeral, .. } => SpecExpr::Lit {
            value: SpecValue::Member {
                name: numeral.clone(),
            },
        },
        Expr::Duration { ms, .. } => SpecExpr::Lit {
            value: SpecValue::Duration { ms: *ms },
        },
        Expr::Count { of, value, .. } => SpecExpr::Call {
            func: "count".into(),
            args: std::iter::once(spec_expr(of, true, scope))
                .chain(value.iter().map(|v| spec_expr(v, false, scope)))
                .collect(),
        },
        Expr::Presence { absent, of, .. } => SpecExpr::Call {
            func: if *absent { "absent" } else { "present" }.into(),
            args: vec![spec_expr(of, true, scope)],
        },
        Expr::Compare {
            op, left, right, ..
        } => SpecExpr::Binary {
            op: match op {
                CompareOp::Eq => BinOp::Eq,
                CompareOp::Ne => BinOp::Ne,
                CompareOp::Lt => BinOp::Lt,
                CompareOp::Le => BinOp::Le,
                CompareOp::Gt => BinOp::Gt,
                CompareOp::Ge => BinOp::Ge,
            },
            // An ordering's operands are values, never members (D141).
            left: Box::new(spec_expr(left, op.orders(), scope)),
            right: Box::new(spec_expr(right, op.orders(), scope)),
        },
    }
}

/// The field paths an expression reads: every path but a member operand,
/// each once, in reading order.
fn dependencies(e: &Expr, scope: &[String]) -> Vec<String> {
    let mut out: Vec<String> = Vec::new();
    reads(e, true, scope, &mut out);
    out
}

fn reads(e: &Expr, whole: bool, scope: &[String], out: &mut Vec<String>) {
    match e {
        Expr::Path { .. } if !whole && is_member(e, scope) => {}
        Expr::Path { segments, .. } => {
            let path = segments.join(".");
            if !out.contains(&path) {
                out.push(path);
            }
        }
        Expr::Count { of, value, .. } => {
            reads(of, true, scope, out);
            if let Some(value) = value {
                reads(value, false, scope, out);
            }
        }
        Expr::Presence { of, .. } => reads(of, true, scope, out),
        Expr::Compare {
            op, left, right, ..
        } => {
            reads(left, op.orders(), scope, out);
            reads(right, op.orders(), scope, out);
        }
        Expr::Text { .. }
        | Expr::Bool { .. }
        | Expr::Nat { .. }
        | Expr::Decimal { .. }
        | Expr::Duration { .. } => {}
    }
}

fn count(n: &Node) -> usize {
    n.preorder().len()
}

/// Whether a Text of the template shows the slot as a run.
fn inline_slot(root: &Node) -> bool {
    fn shows(run: &TextRun) -> bool {
        match run {
            TextRun::Children { .. } => true,
            TextRun::Inline { run, .. } => shows(run),
            TextRun::Literal { .. } | TextRun::Expr { .. } => false,
        }
    }
    root.preorder().into_iter().any(
        |n| matches!(n, Node::Element(Element { text: Some(t), .. }) if t.runs.iter().any(shows)),
    )
}

struct Instance {
    name: String,
    ty: &'static str,
    fields: Vec<(&'static str, String)>,
    comment: Option<String>,
    span: Span,
}

impl Instance {
    /// Spec 0.3 spells an enum member with its declaring type. These are
    /// the enum fields emitted by the JSX reader, including for a standalone
    /// component with no context. Keep values of other fields literal.
    fn draft_value(&self, field: &str, value: &str) -> String {
        let kind = match (self.ty, field) {
            ("SlotDecl", "content") | ("Component", "result") => "ResultKind",
            ("SlotDecl", "cardinality") => "Cardinality",
            ("Body", "form") => "BodyForm",
            ("Run", "form") => "RunForm",
            ("Run", "inline") => "InlineForm",
            ("Element", "kind") => "ElementKind",
            ("Semantics", "role") => "Role",
            ("Element", "total") => "Total",
            ("Semantics", "control") => "Control",
            ("Argument", "form") => "ArgumentForm",
            ("EventBinding", "event") => "UiEvent",
            ("EventBinding", "concurrency") => "Concurrency",
            ("Repeat", "keyBy") => "RepeatKey",
            _ => return value.to_owned(),
        };
        format!("ui::{kind}.{value}")
    }
}

/// One unit: its path, text, the source range of each instance, and the
/// coverage of its input.
struct Unit {
    path: String,
    text: String,
    instances: Vec<(String, Span)>,
    /// The literal attributes that land in a plain field (S-3): the
    /// instance, the field and the text between the quotes.
    values: Vec<(String, &'static str, Span)>,
    coverage: Vec<CoverageEntry>,
}

struct Lower<'a> {
    file: &'a str,
    stem: &'a str,
    /// The package the unit declares (D73).
    package: &'a str,
    comp: String,
    instances: Vec<Instance>,
    coverage: Vec<CoverageEntry>,
    uses: BTreeSet<&'static str>,
    /// The names in scope where a binding stands (D45): the component's
    /// parameters and slot, then each enclosing Each item, Query `as` and
    /// form scope `as`, innermost last.
    scope: Vec<String>,
    /// The component instance each tag names, as the model resolves it
    /// (S-4); a tag of an input is the input's.
    refs: resolve::References,
    syntax: SourceSyntax,
    /// The literal attributes that land in a plain field of an instance
    /// (`id`, `as`, `source`; S-3), each with the field and its range.
    values: Vec<(String, &'static str, Span)>,
}

impl<'a> Lower<'a> {
    fn new(
        file: &'a str,
        stem: &'a str,
        package: &'a str,
        refs: resolve::References,
        syntax: SourceSyntax,
    ) -> Lower<'a> {
        Lower {
            file,
            stem,
            package,
            comp: component_ref(stem),
            instances: Vec::new(),
            coverage: Vec::new(),
            uses: BTreeSet::new(),
            scope: Vec::new(),
            refs,
            syntax,
            values: Vec::new(),
        }
    }

    fn location(&self, span: Span) -> Location {
        Location::range(self.file, span.start, span.end)
    }

    fn cover(&mut self, span: Span, kind: &str) {
        let entry = CoverageEntry::mapped(self.location(span), kind);
        self.coverage.push(entry);
    }

    fn inst(
        &mut self,
        name: String,
        ty: &'static str,
        fields: Vec<(&'static str, String)>,
        span: Span,
    ) {
        self.uses.insert(ty);
        self.instances.push(Instance {
            name,
            ty,
            fields,
            comment: None,
            span,
        });
    }

    fn nk(&self, k: usize) -> String {
        format!("{}_n{k}", self.comp)
    }

    /// The name of the key the `k`-th node has in a repetition, without a
    /// digit: a unit holds `key = <name>`, and a scan for secrets takes a
    /// name of many letters and a digit there for one
    /// (records/console-design.md D196). `k` is written in letters, a digit
    /// of the component's name as `_` and its word: a component's name holds
    /// no `_`, so `Row1` and `RowOne` keep names of their own.
    fn key_name(&self, k: usize) -> String {
        const WORDS: [&str; 10] = [
            "_zero", "_one", "_two", "_three", "_four", "_five", "_six", "_seven", "_eight",
            "_nine",
        ];
        let mut name = String::new();
        for c in self.comp.chars() {
            match c.to_digit(10) {
                Some(d) => name.push_str(WORDS[d as usize]),
                None => name.push(c),
            }
        }
        name.push_str("_key_");
        name.push_str(&letters(k));
        name
    }

    fn component(mut self, c: &Component) -> Unit {
        if let Some(s) = &c.summary {
            let entry = CoverageEntry::comment(self.location(s.span), "field-block:summary");
            self.coverage.push(entry);
        }
        // A component without `args` has no parameters (row 72): its
        // Component states none, and no construct is covered for them.
        if let Some(args) = &c.args {
            self.cover(args.span, "field-block:args");
        }
        let params: Vec<String> = c
            .parameters()
            .iter()
            .map(|p| format!("{}_p_{}", self.comp, p.name))
            .collect();
        let slot = c.slot().map(|s| (format!("{}_s_{}", self.comp, s.name), s));
        let mut fields = vec![("symbol", text(self.stem))];
        if !params.is_empty() {
            fields.push(("parameters", list(&params)));
        }
        if let Some((name, _)) = &slot {
            fields.push(("slots", list(std::slice::from_ref(name))));
        }
        fields.push(("body", self.nk(0)));
        self.inst(self.comp.clone(), "Component", fields, c.span);
        if let Some(s) = &c.summary {
            self.instances.last_mut().expect("the component").comment = Some(s.text.clone());
        }
        for (p, name) in c.parameters().iter().zip(params) {
            self.cover(p.span, "parameter");
            let mut fields = vec![("name", text(&p.name)), ("valueType", text(&p.value_type))];
            // A Text parameter's default (D80): a literal in a plain field,
            // placed as a literal attribute is (S-3).
            if let Some(d) = &p.default {
                self.cover(d.span, "literal");
                self.values.push((name.clone(), "default", d.span));
                fields.push(("default", text(&d.text)));
            }
            self.inst(name, "Parameter", fields, p.span);
        }
        if let Some((name, s)) = slot {
            // A Text or a list item shows the slot as a run (Inline), a kind
            // that holds nodes as a body (Block); jsx_syntax admits one
            // `{children}`.
            let content = if inline_slot(&c.root) {
                "Inline"
            } else {
                "Block"
            };
            self.cover(s.span, "slot");
            self.inst(
                name,
                "SlotDecl",
                vec![("name", text(&s.name)), ("content", content.into())],
                s.span,
            );
        }
        self.scope = c
            .parameters()
            .iter()
            .map(|p| p.name.clone())
            .chain(c.slot().map(|s| s.name.clone()))
            .collect();
        self.node(&c.root, 0);
        self.unit()
    }

    /// Lower `f` with `name` in scope (D45).
    fn scoped(&mut self, name: Option<String>, f: impl FnOnce(&mut Self)) {
        let pushed = name.is_some();
        self.scope.extend(name);
        f(self);
        if pushed {
            self.scope.pop();
        }
    }

    fn unit(self) -> Unit {
        let syntax = self.syntax;
        let uses: Vec<&str> = self.uses.iter().copied().collect();
        let package = self.package;
        let uses = uses.join(", ");
        let mut out = match syntax {
            SourceSyntax::Spec01 => {
                format!("spec 0.1\n\npackage {package}\n\nuse ui::{{{uses}}}\n")
            }
            SourceSyntax::Spec03 => {
                format!("spec 0.3\n\npackage {package};\n\nuse ui;\n")
            }
        };
        for i in &self.instances {
            out.push('\n');
            if let Some(c) = &i.comment {
                let marker = match syntax {
                    SourceSyntax::Spec01 => "#",
                    SourceSyntax::Spec03 => "//",
                };
                out.push_str(&format!("{marker} {c}\n"));
            }
            match syntax {
                SourceSyntax::Spec01 => {
                    out.push_str(&format!("{} : {} {{\n", i.name, i.ty));
                    for (k, v) in &i.fields {
                        out.push_str(&format!("    {k} = {v}\n"));
                    }
                }
                SourceSyntax::Spec03 => {
                    out.push_str(&format!("{} {} {{\n", i.ty, i.name));
                    for (k, v) in &i.fields {
                        out.push_str(&format!("    {k}: {};\n", i.draft_value(k, v)));
                    }
                }
            }
            out.push_str("}\n");
        }
        Unit {
            path: format!("{}.spec", self.stem),
            text: out,
            instances: self
                .instances
                .into_iter()
                .map(|i| (i.name, i.span))
                .collect(),
            values: self.values,
            coverage: self.coverage,
        }
    }

    /// The literal attribute `a` lands in the field `field` of the instance
    /// `name` (S-3): its range, the text between the quotes, is the place of
    /// the value `instance:<name>/value:<field>`.
    fn value(&mut self, name: &str, field: &'static str, a: Option<&Attribute>) {
        if let Some(Attribute {
            value: Value::Text { span, .. },
            ..
        }) = a
        {
            self.values.push((name.to_string(), field, *span));
        }
    }

    fn node(&mut self, n: &Node, k: usize) {
        match n {
            Node::Element(e) => self.element(e, k),
            Node::Call(c) => self.call(c, k),
            Node::If(i) => self.choose(i, k),
            Node::Each(e) => self.repeat(e, k),
            Node::Query(q) => self.query(q, k),
            Node::Program(p) => self.program(p, k),
            Node::Insertion(i) => self.insertion(i.span, k),
        }
    }

    /// `{children}` in a kind that holds nodes: a Body of form SlotRef.
    fn insertion(&mut self, span: Span, k: usize) {
        let n = self.nk(k);
        self.cover(span, "insertion");
        self.body(&n, "SlotRef", "slot", span);
        self.slot_ref(format!("{n}_slot"), span);
    }

    fn slot_ref(&mut self, name: String, span: Span) {
        self.inst(name, "SlotRef", vec![("name", text("children"))], span);
    }

    /// The numbers of `children`, the first being `first`.
    fn numbers(children: &[&Node], first: usize) -> Vec<usize> {
        let mut out = Vec::new();
        let mut k = first;
        for c in children {
            out.push(k);
            k += count(c);
        }
        out
    }

    fn body(&mut self, n: &str, form: &str, field: &'static str, span: Span) {
        let record = format!(
            "{n}_{}",
            match field {
                "element" => "el",
                other => other,
            }
        );
        self.inst(
            n.to_string(),
            "Body",
            vec![("form", form.to_string()), (field, record)],
            span,
        );
    }

    fn binding(&mut self, name: String, e: &Expr, result: Option<&str>) {
        let mut fields = vec![(
            "expression",
            text(&spec_expr(e, true, &self.scope).canonical()),
        )];
        if let Some(t) = result {
            fields.push(("resultType", text(t)));
        }
        let deps: Vec<String> = dependencies(e, &self.scope)
            .iter()
            .map(|d| text(d))
            .collect();
        if !deps.is_empty() {
            fields.push(("dependencies", list(&deps)));
        }
        self.inst(name, "Binding", fields, e.span());
    }

    fn attribute_coverage(&mut self, a: &Attribute) {
        match &a.value {
            Value::Text { span, .. } => {
                self.cover(a.span, "attribute:text");
                self.cover(*span, "literal");
            }
            Value::Expr { expr, .. } => {
                self.cover(a.span, "attribute:expression");
                self.cover(expr.span(), &format!("expression:{}", expr.form()));
            }
            Value::Action { call, .. } => {
                self.cover(a.span, "attribute:event");
                self.cover(call.span, "expression:call");
                for arg in &call.arguments {
                    self.cover(arg.span, "argument:named");
                    self.cover(
                        arg.value.span(),
                        &format!("expression:{}", arg.value.form()),
                    );
                }
            }
            Value::Message { call, .. } => {
                self.cover(a.span, "attribute:message");
                self.cover(call.span, "expression:message");
                for arg in &call.arguments {
                    self.cover(arg.span, "argument:named");
                    self.cover(
                        arg.value.span(),
                        &format!("expression:{}", arg.value.form()),
                    );
                }
            }
        }
    }

    /// The MessageTexts of the message attributes `<code>Message` of an
    /// element or a Query (records/console-design.md D83), named
    /// `<n>_<code>Message`, in source order.
    fn messages(&mut self, n: &str, attributes: &[&Attribute]) -> Vec<String> {
        let mut names = Vec::new();
        for a in attributes {
            let Some(code) = message_code(&a.name) else {
                continue;
            };
            let name = format!("{n}_{}", a.name);
            let runs = format!("{name}_text");
            self.inst(
                name.clone(),
                "MessageText",
                vec![("code", text(code)), ("text", runs.clone())],
                a.span,
            );
            self.attribute_runs(runs, a);
            names.push(name);
        }
        names
    }

    /// The Diagram `<n>_diagram` of a Graph (records/console-design.md D121):
    /// the Bindings `<n>_graph`, `<n>_current`, `<n>_enabled` and `<n>_taken`
    /// of the attributes it gives, and the MessageTexts of its message
    /// attributes, in source order.
    fn diagram(&mut self, n: &str, e: &Element, messages: &[&Attribute]) {
        let mut fields = Vec::new();
        let mut bound = Vec::new();
        for name in GRAPH_BINDINGS {
            if let Some(Attribute {
                value: Value::Expr { expr, .. },
                ..
            }) = e.attribute(name)
            {
                fields.push((name, format!("{n}_{name}")));
                bound.push((format!("{n}_{name}"), expr));
            }
        }
        let names: Vec<String> = messages.iter().map(|a| format!("{n}_{}", a.name)).collect();
        if !names.is_empty() {
            fields.push(("messages", list(&names)));
        }
        self.inst(format!("{n}_diagram"), "Diagram", fields, e.tag.start_tag);
        for (name, expr) in bound {
            self.binding(name, expr, None);
        }
        self.messages(n, messages);
    }

    /// The Drawing `<n>_drawing` of a Stage (records/console-design.md D236):
    /// the resource of its script, the Bindings `<n>_value` and `<n>_entries`
    /// and the texts `<n>_about`, `<n>_stop` and `<n>_within`.
    fn drawing(&mut self, n: &str, e: &Element) {
        let name = format!("{n}_drawing");
        let mut fields = Vec::new();
        if let Some(Attribute {
            value: Value::Text { text, .. },
            ..
        }) = e.attribute("script")
        {
            fields.push(("script", text.clone()));
        }
        for field in STAGE_BINDINGS.into_iter().chain(STAGE_TEXTS) {
            if e.attribute(field).is_some() {
                fields.push((field, format!("{n}_{field}")));
            }
        }
        self.inst(name.clone(), "Drawing", fields, e.tag.start_tag);
        self.value(&name, "script", e.attribute("script"));
        for field in STAGE_BINDINGS {
            if let Some(Attribute {
                value: Value::Expr { expr, .. },
                ..
            }) = e.attribute(field)
            {
                self.binding(format!("{n}_{field}"), expr, None);
            }
        }
        for field in STAGE_TEXTS {
            if let Some(a) = e.attribute(field) {
                self.attribute_runs(format!("{n}_{field}"), a);
            }
        }
    }

    fn key_coverage(&mut self, key: Option<&Key>) {
        if let Some(k) = key {
            self.cover(k.span, "attribute:key");
            self.cover(k.expr.span(), &format!("expression:{}", k.expr.form()));
        }
    }

    /// The TextRuns `name` of a portable kind's attribute: one run, literal
    /// or bound.
    fn attribute_runs(&mut self, name: String, a: &Attribute) {
        let run = format!("{name}_r0");
        self.inst(
            name,
            "TextRuns",
            vec![("runs", list(std::slice::from_ref(&run)))],
            a.value.span(),
        );
        match &a.value {
            Value::Text { text: t, span, .. } => self.inst(
                run,
                "Run",
                vec![("form", "Literal".into()), ("literal", text(t))],
                *span,
            ),
            Value::Expr { expr, braces } => {
                let v = format!("{run}_v");
                self.inst(
                    run,
                    "Run",
                    vec![("form", "Binding".into()), ("binding", v.clone())],
                    *braces,
                );
                self.binding(v, expr, None);
            }
            Value::Action { .. } | Value::Message { .. } => {}
        }
    }

    /// An argument of a call or a query: literal or bound (IR-9).
    fn argument(&mut self, name: String, a: &Attribute) {
        match &a.value {
            Value::Text { text: t, .. } => self.inst(
                name,
                "Argument",
                vec![
                    ("parameter", text(&a.name)),
                    ("form", "Literal".into()),
                    ("literal", text(t)),
                ],
                a.span,
            ),
            Value::Expr { expr, .. } => {
                let v = format!("{name}_v");
                self.inst(
                    name,
                    "Argument",
                    vec![
                        ("parameter", text(&a.name)),
                        ("form", "Binding".into()),
                        ("value", v.clone()),
                    ],
                    a.span,
                );
                self.binding(v, expr, None);
            }
            // A message filled when the page is built (D83): `key` names the
            // Text that holds its text, each argument a placeholder.
            Value::Message { call, .. } => {
                let m = format!("{name}_message");
                self.inst(
                    name,
                    "Argument",
                    vec![
                        ("parameter", text(&a.name)),
                        ("form", "Message".into()),
                        ("message", m.clone()),
                    ],
                    a.span,
                );
                let args: Vec<String> = call
                    .arguments
                    .iter()
                    .map(|arg| format!("{m}_{}", arg.name))
                    .collect();
                let mut fields = vec![("key", text(&call.action))];
                if !args.is_empty() {
                    fields.push(("arguments", list(&args)));
                }
                self.inst(m, "Message", fields, call.span);
                for (arg, name) in call.arguments.iter().zip(args) {
                    let v = format!("{name}_v");
                    self.inst(
                        name,
                        "Argument",
                        vec![
                            ("parameter", text(&arg.name)),
                            ("form", "Binding".into()),
                            ("value", v.clone()),
                        ],
                        arg.span,
                    );
                    self.binding(v, &arg.value, None);
                }
            }
            Value::Action { .. } => {}
        }
    }

    /// A portable kind; its form scope `as` is in scope in its own
    /// attributes, whose events submit it, and in its body (D45).
    fn element(&mut self, e: &Element, k: usize) {
        let scope = match e.attribute("as").map(|a| &a.value) {
            Some(Value::Text { text, .. }) => Some(text.clone()),
            _ => None,
        };
        self.scoped(scope, |l| l.element_in_scope(e, k));
    }

    fn element_in_scope(&mut self, e: &Element, k: usize) {
        let n = self.nk(k);
        let span = e.tag.span;
        self.cover(span, "element:portable");
        for a in &e.attributes {
            self.attribute_coverage(a);
        }
        self.key_coverage(e.key.as_ref());
        self.body(&n, "Element", "element", span);

        let get = |name: &str| e.attribute(name);
        let literal = |name: &str| match get(name).map(|a| &a.value) {
            Some(Value::Text { text, .. }) => Some(text.clone()),
            _ => None,
        };
        let children: Vec<&Node> = e.children.iter().collect();
        let numbers = Self::numbers(&children, k + 1);
        let events: Vec<(&Attribute, &jsx_syntax::ActionCall)> = e
            .attributes
            .iter()
            .filter_map(|a| match &a.value {
                Value::Action { call, .. } => Some((a, call)),
                _ => None,
            })
            .collect();
        // The messages of the cases the control meets (D83), or of a Graph's
        // nodes and edges, which its Diagram holds (D121).
        let message_attributes: Vec<&Attribute> = e
            .attributes
            .iter()
            .filter(|a| is_message(&a.name))
            .collect();
        let graph = e.kind == PortableKind::Graph;
        let (graph_messages, message_attributes) = if graph {
            (message_attributes, Vec::new())
        } else {
            (Vec::new(), message_attributes)
        };
        // A Link's destination, its `href` or its `external` address, and
        // its role, which its kind is (rule linkHasLinkRole; D172).
        let destination = match e.kind {
            PortableKind::Link => LINK_DESTINATIONS
                .iter()
                .find_map(|d| get(d).map(|a| (*d, a))),
            _ => None,
        };
        let link = e.kind == PortableKind::Link;
        // An Image that is no part of what the page says (D177).
        let decorative = get("decorative").is_some();
        let semantics = [
            "role",
            "control",
            "label",
            "addLabel",
            "removeLabel",
            "accessibleName",
            "level",
        ]
        .iter()
        .any(|a| get(a).is_some())
            || !message_attributes.is_empty()
            || link
            || decorative;

        // A bound id is the anchor a caller supplies; the local ID beside it
        // is the node's own name `n<k>`, unique in the definition (D26).
        let anchor = match get("id").map(|a| &a.value) {
            Some(Value::Expr { expr, .. }) => Some(expr),
            _ => None,
        };
        let local = literal("id").unwrap_or_else(|| format!("n{k}"));
        let mut fields = vec![("id", text(&local)), ("kind", e.kind.name().to_string())];
        if anchor.is_some() {
            fields.push(("anchor", format!("{n}_id")));
        }
        // The ID of a page of UI 0.6.x as it was written (D218).
        if get("fragment").is_some() {
            fields.push(("fragment", format!("{n}_fragment")));
        }
        if e.text.is_some() {
            fields.push(("text", format!("{n}_runs")));
        }
        if destination.is_some() {
            fields.push(("destination", format!("{n}_destination")));
        }
        // The resource of an Image's picture, by the name the screen gives,
        // which the resolver found (D177).
        if let Some(resource) = literal("source") {
            fields.push(("source", resource));
        }
        if let Some(scope) = literal("as") {
            fields.push(("as", text(&scope)));
        }
        if get("name").is_some() {
            fields.push(("field", format!("{n}_name")));
        }
        if get("required").is_some() {
            fields.push(("required", format!("{n}_required")));
        }
        // A Disclosure's availability (records/console-design.md D173).
        if get("available").is_some() {
            fields.push(("available", format!("{n}_available")));
        }
        // Whether it is open at first (records/console-design.md D241).
        if get("opened").is_some() {
            fields.push(("opened", format!("{n}_opened")));
        }
        // Whether what a button chose holds now (records/page-decisions.md D245).
        if get("pressed").is_some() {
            fields.push(("pressed", format!("{n}_pressed")));
        }
        // The value of a Stage goes to its script (records/console-design.md D236).
        let stage = e.kind == PortableKind::Stage;
        if get("value").is_some() && !stage {
            fields.push(("value", format!("{n}_value")));
        }
        if get("language").is_some() {
            fields.push(("language", format!("{n}_language")));
        }
        // The closed set of a Choice's members (records/console-design.md D150).
        if get("closedSet").is_some() {
            fields.push(("closedSet", format!("{n}_closedSet")));
        }
        // The facet a Filter chooses by and a row's text is the value of (D187).
        if get("facet").is_some() {
            fields.push(("facet", format!("{n}_facet")));
        }
        // The unit of a Cell's figure, what the total of a column says, and
        // whether its reader may sort by it (D222).
        if get("unit").is_some() {
            fields.push(("unit", format!("{n}_unit")));
        }
        if let Some(total) = literal("total") {
            fields.push(("total", upper_first(&total)));
        }
        if get("sorts").is_some() {
            fields.push(("sorts", "true".to_string()));
        }
        // A meter's numbers (records/console-design.md D105).
        for number in METER {
            if get(number).is_some() {
                fields.push((number, format!("{n}_{number}")));
            }
        }
        if graph {
            fields.push(("diagram", format!("{n}_diagram")));
        }
        if stage {
            fields.push(("drawing", format!("{n}_drawing")));
        }
        // A line's points (D219) and the times of a Time (D221); a code
        // editor's and a code view's markers,
        // lines and file, the Tab key's indentation and a draft's first text
        // (D129, D131, D134 to D136).
        for attr in BOUND_ATTRIBUTES {
            if get(attr).is_some() {
                fields.push((attr, format!("{n}_{attr}")));
            }
        }
        if get("variant").is_some()
            || get("tone").is_some()
            || get("tones").is_some()
            || get("emphasis").is_some()
        {
            fields.push(("appearance", format!("{n}_app")));
        }
        if semantics {
            fields.push(("semantics", format!("{n}_sem")));
        }
        if !events.is_empty() {
            let names: Vec<String> = events
                .iter()
                .map(|(a, _)| format!("{n}_{}", lower_first(&a.name[2..])))
                .collect();
            fields.push(("events", list(&names)));
        }
        if !children.is_empty() {
            let names: Vec<String> = numbers.iter().map(|&c| self.nk(c)).collect();
            fields.push(("children", list(&names)));
        }
        self.inst(format!("{n}_el"), "Element", fields, span);
        self.value(&format!("{n}_el"), "id", get("id"));
        self.value(&format!("{n}_el"), "as", get("as"));
        self.value(&format!("{n}_el"), "source", get("source"));

        if let Some(expr) = anchor {
            self.binding(format!("{n}_id"), expr, None);
        }
        if let Some(a) = get("fragment") {
            self.attribute_runs(format!("{n}_fragment"), a);
        }
        if let Some(body) = &e.text {
            self.text_runs(&n, body);
        }
        if let Some((field, a)) = destination {
            self.destination(&n, field, a);
        }
        if let Some(a) = get("name") {
            self.attribute_runs(format!("{n}_name"), a);
        }
        if let Some(Attribute {
            value: Value::Expr { expr, .. },
            ..
        }) = get("required")
        {
            self.binding(format!("{n}_required"), expr, None);
        }
        if let Some(Attribute {
            value: Value::Expr { expr, .. },
            ..
        }) = get("available")
        {
            self.binding(format!("{n}_available"), expr, None);
        }
        if let Some(Attribute {
            value: Value::Expr { expr, .. },
            ..
        }) = get("opened")
        {
            self.binding(format!("{n}_opened"), expr, None);
        }
        if let Some(Attribute {
            value: Value::Expr { expr, .. },
            ..
        }) = get("pressed")
        {
            self.binding(format!("{n}_pressed"), expr, None);
        }
        if let Some(a) = get("value").filter(|_| !stage) {
            self.attribute_runs(format!("{n}_value"), a);
        }
        if let Some(a) = get("language") {
            self.attribute_runs(format!("{n}_language"), a);
        }
        if let Some(a) = get("closedSet") {
            self.attribute_runs(format!("{n}_closedSet"), a);
        }
        if let Some(a) = get("facet") {
            self.attribute_runs(format!("{n}_facet"), a);
        }
        if let Some(a) = get("unit") {
            self.attribute_runs(format!("{n}_unit"), a);
        }
        for number in METER {
            if let Some(a) = get(number) {
                self.attribute_runs(format!("{n}_{number}"), a);
            }
        }
        if graph {
            self.diagram(&n, e, &graph_messages);
        }
        if stage {
            self.drawing(&n, e);
        }
        for attr in BOUND_ATTRIBUTES {
            if let Some(Attribute {
                value: Value::Expr { expr, .. },
                ..
            }) = get(attr)
            {
                self.binding(format!("{n}_{attr}"), expr, None);
            }
        }
        // The variant and the tone of a badge or a trend (D100), and the
        // mapping of a value to its tone (D101).
        if get("variant").is_some()
            || get("tone").is_some()
            || get("tones").is_some()
            || get("emphasis").is_some()
        {
            let mut app = Vec::new();
            if get("variant").is_some() {
                app.push(("variant", format!("{n}_variant")));
            }
            if get("tone").is_some() {
                app.push(("tone", format!("{n}_tone")));
            }
            if get("tones").is_some() {
                app.push(("tones", format!("{n}_tones")));
            }
            // The emphasis of a button (D142).
            if get("emphasis").is_some() {
                app.push(("emphasis", format!("{n}_emphasis")));
            }
            self.inst(format!("{n}_app"), "Appearance", app, e.tag.start_tag);
        }
        if let Some(a) = get("variant") {
            self.attribute_runs(format!("{n}_variant"), a);
        }
        if let Some(a) = get("tone") {
            self.attribute_runs(format!("{n}_tone"), a);
        }
        if let Some(a) = get("tones") {
            self.attribute_runs(format!("{n}_tones"), a);
        }
        if let Some(a) = get("emphasis") {
            self.attribute_runs(format!("{n}_emphasis"), a);
        }
        if semantics {
            let mut sem = Vec::new();
            if let Some(role) = literal("role") {
                sem.push(("role", upper_first(&role)));
            }
            if link {
                sem.push(("role", "Link".to_string()));
            }
            if let Some(control) = literal("control") {
                sem.push(("control", control));
            }
            if get("label").is_some() {
                sem.push(("label", format!("{n}_label")));
            }
            if decorative {
                sem.push(("decorative", "true".to_string()));
            }
            // The texts of the buttons that add and remove an entry of a
            // list or a map (D80).
            if get("addLabel").is_some() {
                sem.push(("addLabel", format!("{n}_addLabel")));
            }
            if get("removeLabel").is_some() {
                sem.push(("removeLabel", format!("{n}_removeLabel")));
            }
            // A Disclosure's accessible name apart from its label (D152).
            if get("accessibleName").is_some() {
                sem.push(("accessibleName", format!("{n}_accessibleName")));
            }
            let messages: Vec<String> = message_attributes
                .iter()
                .map(|a| format!("{n}_{}", a.name))
                .collect();
            if !messages.is_empty() {
                sem.push(("messages", list(&messages)));
            }
            if get("level").is_some() {
                sem.push(("level", format!("{n}_level")));
            }
            self.inst(format!("{n}_sem"), "Semantics", sem, e.tag.start_tag);
            self.messages(&n, &message_attributes);
            if let Some(a) = get("label") {
                self.attribute_runs(format!("{n}_label"), a);
            }
            if let Some(a) = get("addLabel") {
                self.attribute_runs(format!("{n}_addLabel"), a);
            }
            if let Some(a) = get("removeLabel") {
                self.attribute_runs(format!("{n}_removeLabel"), a);
            }
            if let Some(a) = get("accessibleName") {
                self.attribute_runs(format!("{n}_accessibleName"), a);
            }
            if let Some(Attribute {
                value: Value::Expr { expr, .. },
                ..
            }) = get("level")
            {
                self.binding(format!("{n}_level"), expr, None);
            }
        }
        self.event_bindings(&n, &events);
        for (child, c) in children.into_iter().zip(numbers) {
            self.node(child, c);
        }
    }

    /// The EventBinding `<n>_<event>` of each event attribute, and the
    /// Argument `<n>_x_<name>` of each named argument of its action call.
    fn event_bindings(&mut self, n: &str, events: &[(&Attribute, &jsx_syntax::ActionCall)]) {
        for (a, call) in events {
            let args: Vec<String> = call
                .arguments
                .iter()
                .map(|arg| format!("{n}_x_{}", arg.name))
                .collect();
            let mut fields = vec![
                ("event", a.name[2..].to_string()),
                (
                    "action",
                    self.syntax
                        .reference(call.action.clone(), &self.refs.root_actions),
                ),
            ];
            if !args.is_empty() {
                fields.push(("arguments", list(&args)));
            }
            fields.push(("concurrency", "Exclusive".to_string()));
            self.inst(
                format!("{n}_{}", lower_first(&a.name[2..])),
                "EventBinding",
                fields,
                a.span,
            );
            for (arg, name) in call.arguments.iter().zip(args) {
                let v = format!("{name}_v");
                self.inst(
                    name,
                    "Argument",
                    vec![
                        ("parameter", text(&arg.name)),
                        ("form", "Binding".into()),
                        ("value", v.clone()),
                    ],
                    arg.span,
                );
                self.binding(v, &arg.value, None);
            }
        }
    }

    /// A call: a call of a form names the scope its content and its
    /// submission see (D142).
    fn call(&mut self, call: &Call, k: usize) {
        let scope = call
            .attributes
            .iter()
            .find(|a| a.name == "as")
            .and_then(|a| match &a.value {
                Value::Text { text, .. } => Some(text.clone()),
                _ => None,
            });
        self.scoped(scope, |l| l.call_in_scope(call, k));
    }

    fn call_in_scope(&mut self, call: &Call, k: usize) {
        let n = self.nk(k);
        let span = call.tag.span;
        self.cover(span, "call");
        for a in &call.attributes {
            self.attribute_coverage(a);
        }
        self.key_coverage(call.key.as_ref());
        self.body(&n, "Call", "call", span);
        // The form scope and the submission a call of a form binds (D142)
        // are no arguments.
        let scope = call.attributes.iter().find(|a| a.name == "as");
        let events: Vec<(&Attribute, &jsx_syntax::ActionCall)> = call
            .attributes
            .iter()
            .filter_map(|a| match &a.value {
                Value::Action { call, .. } => Some((a, call)),
                _ => None,
            })
            .collect();
        let arguments: Vec<&Attribute> = call
            .attributes
            .iter()
            .filter(|a| a.name != "as" && !matches!(a.value, Value::Action { .. }))
            .collect();
        let args: Vec<String> = arguments
            .iter()
            .map(|a| format!("{n}_a_{}", a.name))
            .collect();
        // A component of the units' package is named bare, one of another
        // package of the model by its qualified name (D73).
        let own = format!("{}::", self.package);
        let component = match self.refs.calls.get(&call.tag.name) {
            Some(name) => match name.strip_prefix(&own) {
                Some(bare) if !bare.contains("::") => bare.to_string(),
                _ => name.clone(),
            },
            None => component_ref(&call.tag.name),
        };
        let mut fields = vec![("component", component)];
        if let Some(segment) = &call.segment {
            fields.push(("id", text(segment)));
        }
        if !args.is_empty() {
            fields.push(("arguments", list(&args)));
        }
        if !matches!(call.body, CallBody::None) {
            fields.push(("slots", list(&[format!("{n}_children")])));
        }
        if let Some(Attribute {
            value: Value::Text { text: name, .. },
            ..
        }) = scope
        {
            fields.push(("as", text(name)));
        }
        if !events.is_empty() {
            let names: Vec<String> = events
                .iter()
                .map(|(a, _)| format!("{n}_{}", lower_first(&a.name[2..])))
                .collect();
            fields.push(("events", list(&names)));
        }
        self.inst(format!("{n}_call"), "Call", fields, span);
        self.value(&format!("{n}_call"), "as", scope);
        for (a, name) in arguments.into_iter().zip(args) {
            self.argument(name, a);
        }
        self.event_bindings(&n, &events);
        match &call.body {
            CallBody::None => {}
            CallBody::Text(body) => {
                self.inst(
                    format!("{n}_children"),
                    "SlotFill",
                    vec![
                        ("slot", text("children")),
                        ("content", list(&[format!("{n}_text")])),
                    ],
                    body.span,
                );
                self.inst(
                    format!("{n}_text"),
                    "Body",
                    vec![("form", "TextRuns".into()), ("runs", format!("{n}_runs"))],
                    body.span,
                );
                self.text_runs(&n, body);
            }
            CallBody::Children { span: body, nodes } => {
                let children: Vec<&Node> = nodes.iter().collect();
                let numbers = Self::numbers(&children, k + 1);
                let names: Vec<String> = numbers.iter().map(|&c| self.nk(c)).collect();
                self.inst(
                    format!("{n}_children"),
                    "SlotFill",
                    vec![("slot", text("children")), ("content", list(&names))],
                    *body,
                );
                for (child, c) in children.into_iter().zip(numbers) {
                    self.node(child, c);
                }
            }
        }
    }

    fn text_runs(&mut self, n: &str, body: &TextBody) {
        let names: Vec<String> = (0..body.runs.len()).map(|i| format!("{n}_r{i}")).collect();
        self.inst(
            format!("{n}_runs"),
            "TextRuns",
            vec![("runs", list(&names))],
            body.span,
        );
        for (run, name) in body.runs.iter().zip(names) {
            self.run(name, run, Vec::new());
        }
    }

    /// The Run `name`; `form` holds the fields of its inline form.
    fn run(&mut self, name: String, run: &TextRun, form: Vec<(&'static str, String)>) {
        let fields = |of: Vec<(&'static str, String)>| of.into_iter().chain(form).collect();
        match run {
            TextRun::Literal { text: t, span } => {
                self.cover(*span, "text:literal");
                let of = vec![("form", "Literal".into()), ("literal", text(t))];
                self.inst(name, "Run", fields(of), *span);
            }
            TextRun::Expr { expr, braces } => {
                self.cover(*braces, "text:expression");
                self.cover(expr.span(), &format!("expression:{}", expr.form()));
                let v = format!("{name}_v");
                let of = vec![("form", "Binding".into()), ("binding", v.clone())];
                self.inst(name, "Run", fields(of), *braces);
                self.binding(v, expr, None);
            }
            TextRun::Children { span } => {
                self.cover(*span, "text:insertion");
                let slot = format!("{name}_slot");
                let of = vec![("form", "SlotRef".into()), ("slot", slot.clone())];
                self.inst(name, "Run", fields(of), *span);
                self.slot_ref(slot, *span);
            }
            TextRun::Inline { form, run, span } => {
                self.cover(*span, "element:inline");
                let (member, to) = match form {
                    Inline::Emphasis => ("Emphasis", None),
                    Inline::Strong => ("Strong", None),
                    Inline::Code => ("Code", None),
                    Inline::Link(to) => ("Link", Some(to)),
                };
                let mut fields = vec![("inline", member.to_string())];
                if to.is_some() {
                    fields.push(("destination", format!("{name}_destination")));
                }
                self.run(name.clone(), run, fields);
                if let Some(to) = to {
                    let field = if to.name == "external" {
                        "external"
                    } else {
                        "href"
                    };
                    self.destination(&name, field, to);
                }
            }
        }
    }

    /// The Destination `<n>_destination`, one address of text runs, a literal
    /// or a binding; the writer holds it to the rule of its kind where it is
    /// known (D172).
    fn destination(&mut self, n: &str, field: &'static str, a: &Attribute) {
        let address = format!("{n}_{field}");
        self.inst(
            format!("{n}_destination"),
            "Destination",
            vec![(field, address.clone())],
            a.span,
        );
        self.attribute_runs(address, a);
    }

    fn choose(&mut self, i: &If, k: usize) {
        let n = self.nk(k);
        let span = i.tag.span;
        self.cover(span, "control:if");
        self.attribute_coverage(&i.test);
        self.body(&n, "Choose", "choose", span);
        let then_k = k + 1;
        let else_k = then_k + count(&i.then);
        let mut fields = vec![
            ("predicate", format!("{n}_test")),
            ("thenBody", self.nk(then_k)),
        ];
        if i.otherwise.is_some() {
            fields.push(("elseBody", self.nk(else_k)));
        }
        self.inst(format!("{n}_choose"), "Choose", fields, span);
        if let Value::Expr { expr, .. } = &i.test.value {
            self.binding(format!("{n}_test"), expr, Some("Bool"));
        }
        self.node(&i.then, then_k);
        if let Some(e) = &i.otherwise {
            self.cover(e.tag.span, "control:else");
            self.node(&e.body, else_k);
        }
    }

    fn repeat(&mut self, e: &Each, k: usize) {
        let n = self.nk(k);
        let span = e.tag.span;
        self.cover(span, "control:each");
        self.attribute_coverage(&e.of);
        self.attribute_coverage(&e.item);
        if let Some(key_by) = &e.key_by {
            self.attribute_coverage(key_by);
        }
        self.body(&n, "Repeat", "repeat", span);
        let child = self.nk(k + 1);
        let item = match &e.item.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        // A key by position (`keyBy="index"`, D49) states `keyBy = Index` and
        // no key; a key by identity states the key's binding, and `keyBy`
        // keeps its default. The child of an If that skips items (D179)
        // carries the key, and the coverage of that child has it.
        let key = match &e.key_by {
            Some(_) => ("keyBy", "Index".to_string()),
            None => ("key", self.key_name(k + 1)),
        };
        self.value(&format!("{n}_repeat"), "item", Some(&e.item));
        self.inst(
            format!("{n}_repeat"),
            "Repeat",
            vec![
                ("collection", format!("{n}_of")),
                ("item", text(&item)),
                key,
                ("body", child.clone()),
            ],
            span,
        );
        if let Value::Expr { expr, .. } = &e.of.value {
            self.binding(format!("{n}_of"), expr, Some("List"));
        }
        // The item is in scope in the repeated child, its key included, and
        // not in `of`.
        self.scoped(Some(item), |l| {
            if let Some(key) = e.body.key() {
                l.binding(l.key_name(k + 1), &key.expr, None);
            }
            l.node(&e.body, k + 1);
        });
    }

    fn query(&mut self, q: &Query, k: usize) {
        let n = self.nk(k);
        let span = q.tag.span;
        self.cover(span, "control:query");
        self.attribute_coverage(&q.source);
        for a in &q.arguments {
            self.attribute_coverage(a);
        }
        self.attribute_coverage(&q.item);
        for a in &q.messages {
            self.attribute_coverage(a);
        }
        self.body(&n, "Query", "query", span);
        let literal = |a: &Attribute| match &a.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        let args: Vec<String> = q
            .arguments
            .iter()
            .map(|a| format!("{n}_a_{}", a.name))
            .collect();
        let mut fields = vec![(
            "source",
            self.syntax
                .reference(literal(&q.source), &self.refs.root_sources),
        )];
        if !args.is_empty() {
            fields.push(("arguments", list(&args)));
        }
        fields.push(("as", text(&literal(&q.item))));
        fields.push(("body", self.nk(k + 1)));
        // The messages of the scope's `error` (D83).
        let messages: Vec<&Attribute> = q.messages.iter().collect();
        let message_names: Vec<String> =
            messages.iter().map(|a| format!("{n}_{}", a.name)).collect();
        if !message_names.is_empty() {
            fields.push(("messages", list(&message_names)));
        }
        self.inst(format!("{n}_query"), "Query", fields, span);
        self.value(&format!("{n}_query"), "source", Some(&q.source));
        self.value(&format!("{n}_query"), "as", Some(&q.item));
        for (a, name) in q.arguments.iter().zip(args) {
            self.argument(name, a);
        }
        self.messages(&n, &messages);
        // The scope is in scope in the body, not in the arguments.
        self.scoped(Some(literal(&q.item)), |l| l.node(&q.body, k + 1));
    }

    /// A `<Program>`: the Body of form Program and its ProgramScope
    /// `<n>_program`, the run it names, its scope and the messages of the
    /// run's `error` (records/run-host-design.md §3.1).
    fn program(&mut self, p: &Program, k: usize) {
        let n = self.nk(k);
        let span = p.tag.span;
        self.cover(span, "control:program");
        self.attribute_coverage(&p.run);
        self.attribute_coverage(&p.item);
        for a in &p.messages {
            self.attribute_coverage(a);
        }
        self.body(&n, "Program", "program", span);
        let literal = |a: &Attribute| match &a.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        let mut fields = vec![
            ("run", literal(&p.run)),
            ("as", text(&literal(&p.item))),
            ("body", self.nk(k + 1)),
        ];
        let messages: Vec<&Attribute> = p.messages.iter().collect();
        let message_names: Vec<String> =
            messages.iter().map(|a| format!("{n}_{}", a.name)).collect();
        if !message_names.is_empty() {
            fields.push(("messages", list(&message_names)));
        }
        self.inst(format!("{n}_program"), "ProgramScope", fields, span);
        self.value(&format!("{n}_program"), "run", Some(&p.run));
        self.value(&format!("{n}_program"), "as", Some(&p.item));
        self.messages(&n, &messages);
        self.scoped(Some(literal(&p.item)), |l| l.node(&p.body, k + 1));
    }
}

/// `k` in letters: a to z, then aa to az, ba and on.
fn letters(mut k: usize) -> String {
    let mut out = Vec::new();
    loop {
        out.push(char::from(b'a' + (k % 26) as u8));
        if k < 26 {
            break;
        }
        k = k / 26 - 1;
    }
    out.iter().rev().collect()
}

#[test]
fn a_number_in_letters_names_one_number() {
    let first: Vec<String> = [0, 25, 26, 51, 52, 701, 702].map(letters).into();
    assert_eq!(first, ["a", "z", "aa", "az", "ba", "zz", "aaa"]);
    let all: BTreeSet<String> = (0..20_000).map(letters).collect();
    assert_eq!(all.len(), 20_000);
}
