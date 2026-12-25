//! The rules of the slice (records/console-design.md §3.2, §3.5) and its kit
//! extension (§3.6) over the markup of crate::markup: what each tag,
//! attribute and body may be, and the refusal of everything else, with the
//! corpus row it falls under.

use crate::expr::{self, Place};
use crate::header;
use crate::markup::{Markup, RawAttr, RawAttrKind, RawBody, RawItem, RawNode, RawValue, syntax};
use crate::{
    Attribute, Call, CallBody, Class, Component, Each, Element, Else, Expr, FIGURES,
    GRAPH_BINDINGS, GRAPH_MESSAGES, If, Insertion, Key, LINK_DESTINATIONS, Node, PortableKind,
    Program, Query, RUN_MESSAGES, Refusal, STAGE_BINDINGS, STAGE_TEXTS, Slot, Span, TIMES, TOTALS,
    Tag, TextBody, TextRun, Value, is_message, message_code, placeholder_problem,
};

const NOT_IN_SLICE: &str = "not in the slice";

/// Where `{children}` may stand (rows 31, 61; A:199-247).
const INSERTION: &str = "`{children}` is the one child of a portable kind";

/// The value of `keyBy` on an Each that keys its items by their position.
const BY_POSITION: &str = "index";

/// Where a node stands; some nodes are refused by their position.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Parent {
    /// The template's root.
    Root,
    /// The body of an element or a call.
    Body,
    /// A branch of an If.
    Branch,
    /// The repeated child of an Each, or the child of the If that skips
    /// items there (D179): it carries `key`.
    Each,
    /// The child of a Query.
    Query,
    /// The child of a Program.
    Program,
}

/// What may carry an event attribute: a Column binds events, a Text that is
/// a button (`control="ActionButton"`) the press of it (D188), another Text
/// and any other kind none in the slice.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Host {
    Portable,
    Button,
    Text,
    Plain,
    Call,
    Control,
}

fn refusal(kind: &str, class: Class, reason: impl Into<String>, span: Span) -> Refusal {
    Refusal {
        kind: kind.into(),
        class,
        reason: reason.into(),
        span,
    }
}

fn unsupported(kind: &str, what: &str, span: Span) -> Refusal {
    refusal(
        kind,
        Class::Unsupported,
        format!("{NOT_IN_SLICE}: {what}"),
        span,
    )
}

fn is_ident(s: &str) -> bool {
    let mut chars = s.chars();
    chars
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
        && chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
}

/// The component of `src`, or `None` with its refusals in `refusals`.
pub(crate) fn component(src: &str, refusals: &mut Vec<Refusal>) -> Option<Component> {
    let header = match header::read(src, refusals) {
        Ok(h) => h,
        Err(r) => {
            refusals.push(r);
            return None;
        }
    };
    // A component without `args` has no parameters (row 72). An `args`
    // entry declares at least one parameter: empty or with the slot alone,
    // it is refused, unless one of its lines is refused already.
    if let Some(a) = &header.args
        && a.parameters.is_empty()
        && !refusals
            .iter()
            .any(|r| r.span.start >= a.span.start && r.span.end <= a.span.end)
    {
        refusals.push(unsupported(
            "declaration",
            "an `args` entry without a parameter",
            a.span,
        ));
    }
    let root = template(src, header.template, refusals)?;
    let slot = header.args.as_ref().and_then(|a| a.children.as_ref());
    slot_rules(&root, slot, refusals);
    Some(Component {
        span: Span::new(0, src.len()),
        summary: header.summary,
        args: header.args,
        root,
    })
}

/// The ranges of the `{children}` of a template, in source order.
fn insertions(root: &Node) -> Vec<Span> {
    let mut out = Vec::new();
    for n in root.preorder() {
        match n {
            Node::Insertion(i) => out.push(i.span),
            Node::Element(Element { text: Some(t), .. }) => {
                out.extend(t.runs.iter().filter_map(|r| match r {
                    TextRun::Children { span } => Some(*span),
                    _ => None,
                }))
            }
            _ => {}
        }
    }
    out
}

/// A declared slot is shown once, and `{children}` shows a declared slot
/// (rows 61, 62; the 0.6.x projection's one insertion point, A:199).
fn slot_rules(root: &Node, slot: Option<&Slot>, refusals: &mut Vec<Refusal>) {
    let shown = insertions(root);
    match slot {
        None => {
            for span in shown {
                refusals.push(refusal(
                    "composition",
                    Class::Invalid,
                    "`{children}` needs the slot `children: html` in args",
                    span,
                ));
            }
        }
        Some(slot) if shown.is_empty() => refusals.push(unsupported(
            "composition",
            "a `children` slot that no `{children}` shows",
            slot.span,
        )),
        Some(_) => {
            for span in shown.into_iter().skip(1) {
                refusals.push(unsupported("composition", "a second `{children}`", span));
            }
        }
    }
}

fn is_insertion(src: &str, inner: Span) -> bool {
    inner.text(src).trim() == "children"
}

/// `{children}` where it may not stand.
fn misplaced(span: Span) -> Refusal {
    unsupported("composition", INSERTION, span)
}

fn skip_space(src: &str, mut i: usize) -> usize {
    let b = src.as_bytes();
    while i < b.len() && matches!(b[i], b' ' | b'\t' | b'\r' | b'\n') {
        i += 1;
    }
    i
}

fn trimmed_end(src: &str) -> usize {
    src.trim_end_matches([' ', '\t', '\r', '\n']).len()
}

fn template(src: &str, start: usize, refusals: &mut Vec<Refusal>) -> Option<Node> {
    let i = skip_space(src, start);
    let Some(&c) = src.as_bytes().get(i) else {
        refusals.push(syntax(src.len(), src.len(), "the file has no template"));
        return None;
    };
    match c {
        b'<' => {
            let (item, end) = match Markup::new(src).item(i, 0) {
                Ok(x) => x,
                Err(r) => {
                    refusals.push(r);
                    return None;
                }
            };
            let rest = skip_space(src, end);
            if rest < src.len() {
                refusals.push(unsupported(
                    "declaration",
                    "several roots",
                    Span::new(rest, trimmed_end(src).max(rest)),
                ));
            }
            match item {
                RawItem::Node(raw) => node(src, raw, Parent::Root, refusals),
                RawItem::Comment { span } => {
                    refusals.push(refusal("comment", Class::Unsupported, NOT_IN_SLICE, span));
                    None
                }
                RawItem::Text { .. } | RawItem::Expr { .. } => None,
            }
        }
        b'{' => {
            let end = expr::close_brace(src, i).unwrap_or(src.len());
            refusals.push(syntax(i, end, "a template that is a lone `{expr}`"));
            None
        }
        _ => {
            let end = src[i..].find('<').map_or(trimmed_end(src), |j| i + j);
            refusals.push(unsupported(
                "declaration",
                "a template is one root element",
                Span::new(i, end.max(i)),
            ));
            None
        }
    }
}

fn tag_of(raw: &RawNode) -> Tag {
    Tag {
        name: raw.name.clone(),
        name_span: raw.name_span,
        span: raw.span,
        start_tag: raw.start_tag,
        body: match &raw.body {
            RawBody::SelfClosing => None,
            RawBody::Content { span, .. } => Some(*span),
        },
    }
}

fn node(src: &str, raw: RawNode, parent: Parent, refusals: &mut Vec<Refusal>) -> Option<Node> {
    let span = raw.span;
    let name = raw.name.clone();
    if name.is_empty() {
        refusals.push(unsupported("element:form", "a fragment", span));
        return None;
    }
    if name.contains(['.', ':', '-']) {
        refusals.push(unsupported(
            "element:form",
            "a qualified or hyphenated tag",
            span,
        ));
        return None;
    }
    if name.starts_with(|c: char| c.is_ascii_lowercase()) {
        refusals.push(refusal(
            "element:html",
            Class::Unsupported,
            "the slice reads portable kinds, the kit and its own components",
            span,
        ));
        return None;
    }
    if let Some(kind) = PortableKind::of(&name) {
        return element(src, raw, kind, parent, refusals);
    }
    match name.as_str() {
        "Grid" => {
            refusals.push(unsupported(
                "element:portable",
                &format!("the portable kind {name}"),
                span,
            ));
            None
        }
        "Host" | "Include" | "Slot" => {
            refusals.push(unsupported("composition", &format!("<{name}>"), span));
            None
        }
        "If" => if_node(src, raw, parent, refusals),
        "Else" => {
            refusals.push(syntax(
                span.start as usize,
                span.end as usize,
                "an Else stands only as the last child of an If",
            ));
            None
        }
        "Each" => each(src, raw, parent, refusals),
        "Query" => query(src, raw, parent, refusals),
        "Program" => program(src, raw, parent, refusals),
        _ => call(src, raw, parent, refusals),
    }
}

/// Each attribute read by the slice's forms, in source order, or the
/// refusal of its form; a name given twice is malformed.
fn attributes(src: &str, raw: &[RawAttr], host: Host) -> Vec<Result<Attribute, Refusal>> {
    let mut seen: Vec<&str> = Vec::new();
    raw.iter()
        .map(|a| {
            let r = attribute(src, a, host);
            if let RawAttrKind::Named { name, .. } = &a.kind {
                if seen.contains(&name.as_str()) {
                    return Err(syntax(
                        a.span.start as usize,
                        a.span.end as usize,
                        format!("the attribute `{name}` occurs twice"),
                    ));
                }
                seen.push(name);
            }
            r
        })
        .collect()
}

fn form(what: &str, span: Span) -> Refusal {
    refusal(
        "attribute:form",
        Class::Unsupported,
        format!("the slice reads a=\"text\" and a={{expr}}, not {what}"),
        span,
    )
}

fn is_event(name: &str) -> bool {
    name.len() > 2
        && name.starts_with("on")
        && name[2..].starts_with(|c: char| c.is_ascii_uppercase())
}

fn attribute(src: &str, raw: &RawAttr, host: Host) -> Result<Attribute, Refusal> {
    let span = raw.span;
    let (name, name_span, value) = match &raw.kind {
        RawAttrKind::Comment => {
            return Err(refusal("comment", Class::Unsupported, NOT_IN_SLICE, span));
        }
        RawAttrKind::Spread => return Err(form("a spread attribute", span)),
        RawAttrKind::Named {
            name,
            name_span,
            value,
        } => (name, *name_span, value),
    };
    if name.contains('-') {
        return Err(form("a hyphenated name", span));
    }
    if name.contains(':') {
        return Err(form("a namespaced name", span));
    }
    if name.contains('.') {
        return Err(form("a qualified name", span));
    }
    let event = is_event(name);
    if event {
        let refused = match host {
            Host::Portable if matches!(name.as_str(), "onPress" | "onSubmit" | "onChange") => None,
            Host::Portable => Some("the IR binds the events onPress, onSubmit and onChange"),
            Host::Button if name == "onPress" => None,
            Host::Button => Some("a Text with control=\"ActionButton\" binds onPress alone"),
            Host::Text if name == "onPress" => {
                Some("a Text binds onPress with control=\"ActionButton\"")
            }
            Host::Text => Some(
                "a Text binds onPress alone, with control=\"ActionButton\"; a Column binds the \
                 other events",
            ),
            Host::Plain => Some("the slice binds events on a Column"),
            // A call binds onSubmit or onChange on the form its component's
            // body is (records/console-design.md D142,
            // records/page-decisions.md D246), or onPress on its button
            // (records/run-host-design.md §3.1).
            Host::Call if matches!(name.as_str(), "onSubmit" | "onChange" | "onPress") => None,
            Host::Call => Some(
                "a call binds onSubmit or onChange on the form its component's body is, or \
                 onPress on its button",
            ),
            Host::Control => {
                Some("an event binds on a portable kind, not through a component's arguments")
            }
        };
        if let Some(what) = refused {
            return Err(unsupported("attribute:event", what, span));
        }
    }
    let value = match value {
        RawValue::None => return Err(form("a name alone", span)),
        RawValue::Bare => return Err(form("an unquoted literal", span)),
        RawValue::Element => return Err(form("an element as the value", span)),
        RawValue::Str { quote: b'\'', .. } => return Err(form("a single-quoted value", span)),
        RawValue::Str { value: vs, .. } => {
            let text = vs.text(src);
            if event {
                return Err(unsupported(
                    "attribute:event",
                    "an event binds an action call: onSubmit={action(name: expr, ...)}",
                    span,
                ));
            }
            // The text of a message holds its placeholders, `{name}`
            // (records/console-design.md D83); any other text no brace.
            let message = is_message(name);
            let what = if text.is_empty() {
                Some("an empty text")
            } else if text == "true" || text == "false" {
                Some("a text for a Boolean; write a={true} or a={false}")
            } else if message && placeholder_problem(text).is_some() {
                placeholder_problem(text)
            } else if !message && text.contains(['{', '}']) {
                Some("braces in a text")
            } else if text.contains('\n') {
                Some("a text over several lines")
            } else if text.contains('&') {
                Some("an entity in a text")
            } else {
                None
            };
            if let Some(what) = what {
                return Err(form(what, span));
            }
            Value::Text {
                text: text.to_string(),
                span: *vs,
                quoted: Span::new(vs.start as usize - 1, vs.end as usize + 1),
            }
        }
        RawValue::Expr { inner } => {
            let braces = Span::new(inner.start as usize - 1, inner.end as usize + 1);
            if event {
                let call = expr::parse_action(src, inner.start as usize, inner.end as usize)?;
                Value::Action { call, braces }
            } else if host == Host::Call
                && expr::is_call(src, inner.start as usize, inner.end as usize)
            {
                // A message filled when the page is built, given to a
                // component's parameter (records/console-design.md D83).
                let call = expr::parse_message(src, inner.start as usize, inner.end as usize)?;
                Value::Message { call, braces }
            } else {
                let expr = expr::parse(
                    src,
                    inner.start as usize,
                    inner.end as usize,
                    Place::Attribute,
                )?;
                Value::Expr { expr, braces }
            }
        }
    };
    Ok(Attribute {
        name: name.clone(),
        name_span,
        span,
        value,
    })
}

/// The shape of a body: empty, one line of text runs, nodes, or
/// `{children}` alone.
enum Shape {
    Empty,
    Text(TextBody),
    Nodes(Vec<RawNode>),
    /// `{children}` with its braces, indentation around it dropped.
    Insertion(Span),
}

fn shape(src: &str, body: RawBody, refusals: &mut Vec<Refusal>) -> Option<Shape> {
    let RawBody::Content { span, items } = body else {
        return Some(Shape::Empty);
    };
    let kept: Vec<&RawItem> = items
        .iter()
        .filter(|i| {
            !matches!(i, RawItem::Text { span } if span.text(src).trim().is_empty()
                && span.text(src).contains('\n'))
        })
        .collect();
    if let [
        RawItem::Expr {
            span: braces,
            inner,
        },
    ] = kept.as_slice()
        && is_insertion(src, *inner)
    {
        return Some(Shape::Insertion(*braces));
    }
    let before = refusals.len();
    let has_nodes = items.iter().any(|i| matches!(i, RawItem::Node(_)));
    let blank = items
        .iter()
        .all(|i| matches!(i, RawItem::Text { span } if span.text(src).trim().is_empty()));
    if blank {
        return Some(Shape::Empty);
    }
    if !has_nodes {
        if span.text(src).contains('\n') {
            refusals.push(unsupported(
                "text:form",
                "a text run over several lines; the slice reads one-line text runs and expression children",
                span,
            ));
            return None;
        }
        let mut runs = Vec::new();
        for item in items {
            match item {
                RawItem::Text { span } => {
                    let text = span.text(src);
                    if text.contains('&') {
                        refusals.push(unsupported("text:form", "an entity in text", span));
                    } else {
                        runs.push(TextRun::Literal {
                            text: text.to_string(),
                            span,
                        });
                    }
                }
                RawItem::Expr { span, inner } if is_insertion(src, inner) => {
                    refusals.push(misplaced(span))
                }
                RawItem::Expr { span, inner } => {
                    match expr::parse(src, inner.start as usize, inner.end as usize, Place::Child) {
                        Ok(expr) => runs.push(TextRun::Expr { expr, braces: span }),
                        Err(r) => refusals.push(r),
                    }
                }
                RawItem::Comment { span } => {
                    refusals.push(refusal("comment", Class::Unsupported, NOT_IN_SLICE, span))
                }
                RawItem::Node(_) => {}
            }
        }
        return (refusals.len() == before).then_some(Shape::Text(TextBody { span, runs }));
    }
    let mut nodes = Vec::new();
    for item in items {
        match item {
            RawItem::Node(n) => nodes.push(n),
            RawItem::Text { span } => {
                let text = span.text(src);
                if !text.trim().is_empty() {
                    let lead = text.len() - text.trim_start().len();
                    let s = span.start as usize + lead;
                    refusals.push(unsupported(
                        "text:form",
                        "text beside elements",
                        Span::new(s, s + text.trim().len()),
                    ));
                } else if !text.contains('\n') {
                    refusals.push(unsupported(
                        "text:form",
                        "an inline whitespace run between nodes",
                        span,
                    ));
                }
            }
            RawItem::Expr { span, inner } if is_insertion(src, inner) => {
                refusals.push(misplaced(span))
            }
            RawItem::Expr { span, inner } => {
                match expr::parse(src, inner.start as usize, inner.end as usize, Place::Child) {
                    Ok(_) => refusals.push(unsupported(
                        "text:form",
                        "an expression beside elements",
                        span,
                    )),
                    Err(r) => refusals.push(r),
                }
            }
            RawItem::Comment { span } => {
                refusals.push(refusal("comment", Class::Unsupported, NOT_IN_SLICE, span))
            }
        }
    }
    (refusals.len() == before).then_some(Shape::Nodes(nodes))
}

/// The nodes of `raws`, each read below `parent`; `None` if any is refused.
fn nodes(
    src: &str,
    raws: Vec<RawNode>,
    parent: Parent,
    refusals: &mut Vec<Refusal>,
) -> Option<Vec<Node>> {
    let mut out = Vec::new();
    let mut ok = true;
    for raw in raws {
        match node(src, raw, parent, refusals) {
            Some(n) => out.push(n),
            None => ok = false,
        }
    }
    ok.then_some(out)
}

/// The key of the repeated child of an Each, from its `key` attribute.
fn key(attr: Attribute, parent: Parent) -> Result<Key, Refusal> {
    if parent != Parent::Each {
        return Err(unsupported(
            "attribute:key",
            "a key belongs to the repeated child of an Each",
            attr.span,
        ));
    }
    match attr.value {
        Value::Expr { expr, braces } => Ok(Key {
            span: attr.span,
            expr,
            braces,
        }),
        _ => Err(unsupported(
            "attribute:key",
            "a key is an expression: key={…}",
            attr.span,
        )),
    }
}

fn portable(what: impl Into<String>, class: Class, span: Span) -> Refusal {
    let what = what.into();
    let reason = if class == Class::Unsupported {
        format!("{NOT_IN_SLICE}: {what}")
    } else {
        what
    };
    refusal("attribute:portable", class, reason, span)
}

/// The tones of an element (`ui::Appearance.tone`, records/console-design.md
/// D100).
pub const TONES: [&str; 4] = ["neutral", "ok", "warn", "error"];

/// The emphases of a button (`ui::Appearance.emphasis`,
/// records/console-design.md D142).
pub const EMPHASES: [&str; 3] = ["primary", "secondary", "quiet"];

/// Whether `text` is the name of an instance of the model, qualified by its
/// package or not.
fn is_name(text: &str) -> bool {
    text.split("::")
        .all(|part| part.starts_with(|c: char| c.is_ascii_alphabetic()) && is_ident(part))
}

/// Whether a value is the constant `{true}`.
fn is_true(value: &Value) -> bool {
    matches!(
        value,
        Value::Expr {
            expr: Expr::Bool { value: true, .. },
            ..
        }
    )
}

/// Whether the attributes of a Text make it a button a press of which an
/// event binds (D188): `control="ActionButton"`.
fn is_button(src: &str, attrs: &[RawAttr]) -> bool {
    attrs.iter().any(|a| {
        matches!(&a.kind, RawAttrKind::Named { name, value: RawValue::Str { value, .. }, .. }
            if name == "control" && value.text(src) == "ActionButton")
    })
}

fn element(
    src: &str,
    raw: RawNode,
    kind: PortableKind,
    parent: Parent,
    refusals: &mut Vec<Refusal>,
) -> Option<Node> {
    let tag = tag_of(&raw);
    let mut ok = true;
    let mut attrs = Vec::new();
    let mut the_key = None;
    let host = match kind {
        PortableKind::Column => Host::Portable,
        PortableKind::Text if is_button(src, &raw.attrs) => Host::Button,
        PortableKind::Text => Host::Text,
        _ => Host::Plain,
    };
    let undeclared = |name: &str, span: Span| {
        portable(
            format!("{} declares no attribute `{name}`", kind.name()),
            Class::Invalid,
            span,
        )
    };
    for a in attributes(src, &raw.attrs, host) {
        let a = match a {
            Ok(a) => a,
            Err(r) => {
                refusals.push(r);
                ok = false;
                continue;
            }
        };
        let literal = matches!(a.value, Value::Text { .. });
        let text = match &a.value {
            Value::Text { text, .. } => text.as_str(),
            _ => "",
        };
        let graph = kind == PortableKind::Graph;
        let link = kind == PortableKind::Link;
        let image = kind == PortableKind::Image;
        let stage = kind == PortableKind::Stage;
        let problem = match a.name.as_str() {
            // A Graph (records/console-design.md D121) takes its ID, variant
            // and label, the expressions of what it draws and marks, and the
            // messages that name its nodes and edges.
            "id" | "variant" | "label" if graph => None,
            other if graph && GRAPH_BINDINGS.contains(&other) && literal => Some(portable(
                format!("{other} takes an expression: {other}={{…}}"),
                Class::Unsupported,
                a.span,
            )),
            other if graph && GRAPH_BINDINGS.contains(&other) => None,
            other if graph && message_code(other).is_some_and(|c| GRAPH_MESSAGES.contains(&c)) => {
                None
            }
            other if graph && other != "key" => Some(undeclared(other, a.span)),
            // A Link (records/console-design.md D172) takes its ID, its variant
            // and its one destination, `href` or `external`.
            "id" | "variant" if link => None,
            other if link && LINK_DESTINATIONS.contains(&other) => attrs
                .iter()
                .any(|b: &Attribute| LINK_DESTINATIONS.contains(&b.name.as_str()))
                .then(|| {
                    portable(
                        "a Link has one destination: `href` or `external`, not both",
                        Class::Invalid,
                        a.span,
                    )
                }),
            other if link && other != "key" => Some(undeclared(other, a.span)),
            // An Image (records/console-design.md D177) takes its ID, its
            // variant, the resource of its picture, and its label or that it
            // is decorative.
            "id" | "variant" | "label" if image => None,
            "source" if image => (!literal || !is_name(text)).then(|| {
                portable(
                    "source names a std::core::Resource of the model: source=\"mark\"",
                    Class::Invalid,
                    a.span,
                )
            }),
            "decorative" if image => (!is_true(&a.value)).then(|| {
                portable(
                    "an Image that is no decoration has a label; one that is says \
                     decorative={true}",
                    Class::Invalid,
                    a.span,
                )
            }),
            other if image && other != "key" => Some(undeclared(other, a.span)),
            // A Stage (records/console-design.md D236) takes its ID, its variant
            // and its name, the resource of its script, what the script gets,
            // the entries it may take a reader to, and its texts.
            "id" | "variant" | "label" if stage => None,
            "script" if stage => (!literal || !is_name(text)).then(|| {
                portable(
                    "script names a std::core::Resource of the model: script=\"heart\"",
                    Class::Invalid,
                    a.span,
                )
            }),
            other if stage && STAGE_BINDINGS.contains(&other) => literal.then(|| {
                portable(
                    format!("{other} takes an expression: {other}={{…}}"),
                    Class::Unsupported,
                    a.span,
                )
            }),
            other if stage && STAGE_TEXTS.contains(&other) => None,
            other if stage && other != "key" => Some(undeclared(other, a.span)),
            // The figure of a Cell, and that the reader may sort the rows by
            // the column of a HeaderCell (records/console-design.md D222).
            "sorts" if kind == PortableKind::HeaderCell => (!is_true(&a.value)).then(|| {
                portable(
                    "sorts says that the reader may sort the rows by this column: sorts={true}",
                    Class::Invalid,
                    a.span,
                )
            }),
            other if kind == PortableKind::Cell && FIGURES.contains(&other) => literal.then(|| {
                portable(
                    format!("{other} takes an expression: {other}={{…}}"),
                    Class::Unsupported,
                    a.span,
                )
            }),
            "total" if kind == PortableKind::Cell => (!(literal && TOTALS.contains(&text)))
                .then(|| portable("total names sum or largest", Class::Invalid, a.span)),
            "unit" | "unknownMessage" | "missingMessage" | "largestMessage"
                if kind == PortableKind::Cell =>
            {
                None
            }
            // The line of a Table without a row (records/console-design.md D225)
            // and its name where it has no Caption (D228).
            "emptyMessage" | "label" if kind == PortableKind::Table => None,
            "id" | "variant" if kind.is_document() => None,
            other if kind.is_document() && other != "key" => Some(undeclared(other, a.span)),
            // A chart takes its label, and its part its value and, in a ring,
            // its tone, beside `id`, `variant` and `key`
            // (records/console-design.md D107, D181).
            "id" | "variant" if !kind.chart_attributes().is_empty() => None,
            other
                if other != "key"
                    && !kind.chart_attributes().is_empty()
                    && !kind.chart_attributes().contains(&other) =>
            {
                Some(undeclared(other, a.span))
            }
            "points" if kind == PortableKind::Line => literal.then(|| {
                portable(
                    "points takes an expression: points={figure.data.past}",
                    Class::Unsupported,
                    a.span,
                )
            }),
            other if kind == PortableKind::Time && TIMES.contains(&other) => literal.then(|| {
                portable(
                    format!("{other} takes an expression: {other}={{run.begun}}"),
                    Class::Unsupported,
                    a.span,
                )
            }),
            "as" if kind != PortableKind::Column => Some(undeclared(&a.name, a.span)),
            "name" | "value" | "required" | "facet" if kind == PortableKind::Row => {
                Some(undeclared(&a.name, a.span))
            }
            // A meter's numbers (D105), on its Text.
            "level" | "language" | "min" | "max" | "low" | "high" | "optimum"
                if kind != PortableKind::Text =>
            {
                Some(undeclared(&a.name, a.span))
            }
            // A code editor's and a code view's markers, lines and file, the
            // Tab key's indentation and a draft's first text (D129, D131, D134
            // to D136), and the lines of a text field (D240), on its Text, each
            // a binding. A Choice's first answer (D244) and its one line where
            // it is a list that opens (D247) stand on its Column.
            "markers" | "tabIndents" | "lines" | "file" if kind != PortableKind::Text => {
                Some(undeclared(&a.name, a.span))
            }
            "initial" | "rows" if !matches!(kind, PortableKind::Text | PortableKind::Column) => {
                Some(undeclared(&a.name, a.span))
            }
            "markers" | "tabIndents" | "lines" | "file" | "initial" | "rows" if literal => {
                Some(portable(
                    format!(
                        "{} takes an expression: {}",
                        a.name,
                        match a.name.as_str() {
                            "markers" => "markers={check.data.markers}",
                            "tabIndents" => "tabIndents={true}",
                            "lines" => "lines={source.data.lines}",
                            "file" => "file={source.data.path}",
                            "rows" => "rows={4}",
                            _ => "initial={source.data.text}",
                        }
                    ),
                    Class::Unsupported,
                    a.span,
                ))
            }
            // The texts of a list's and a map's buttons (D80), the closed set
            // of a Choice's members (D150), a Disclosure's accessible name
            // (D152), its availability (D173) and whether it is open at first
            // (D241), on its Column.
            "addLabel" | "removeLabel" | "closedSet" | "accessibleName" | "available"
            | "opened"
                if kind != PortableKind::Column =>
            {
                Some(undeclared(&a.name, a.span))
            }
            "role" | "control" | "as" if !literal => Some(portable(
                format!("a bound {}", a.name),
                Class::Unsupported,
                a.span,
            )),
            "role" if !text.starts_with(|c: char| c.is_ascii_alphabetic()) || !is_ident(text) => {
                Some(portable(
                    "role names a member of ui::Role",
                    Class::Invalid,
                    a.span,
                ))
            }
            "control" if !text.starts_with(|c: char| c.is_ascii_uppercase()) || !is_ident(text) => {
                Some(portable(
                    "control names a member of ui::Control",
                    Class::Invalid,
                    a.span,
                ))
            }
            "as" if !is_ident(text) => Some(portable(
                "as names the form scope with an identifier",
                Class::Invalid,
                a.span,
            )),
            // Whether what a button chose holds now (D245), on its Text.
            "pressed" if kind != PortableKind::Text => Some(undeclared(&a.name, a.span)),
            "required" | "available" | "opened" | "pressed" if literal => Some(portable(
                format!("{} takes {{true}}, {{false}} or an expression", a.name),
                Class::Unsupported,
                a.span,
            )),
            "level" if literal => Some(portable(
                "level takes a natural or an expression: level={2}",
                Class::Unsupported,
                a.span,
            )),
            // The tone of a badge or a trend (records/console-design.md D100).
            "tone" if literal && !TONES.contains(&text) => Some(portable(
                "tone names neutral, ok, warn or error",
                Class::Invalid,
                a.span,
            )),
            // The emphasis of a button (D142), on its Text.
            "emphasis" if kind != PortableKind::Text => Some(undeclared(&a.name, a.span)),
            "emphasis" if literal && !EMPHASES.contains(&text) => Some(portable(
                "emphasis names primary, secondary or quiet",
                Class::Invalid,
                a.span,
            )),
            "emphasis" => None,
            "id" | "role" | "control" | "as" | "variant" | "tone" | "tones" | "label"
            | "addLabel" | "removeLabel" | "closedSet" | "accessibleName" | "available"
            | "facet" | "name" | "value" | "required" | "level" | "language" | "min" | "max"
            | "low" | "high" | "optimum" | "markers" | "tabIndents" | "lines" | "file"
            | "initial" | "rows" | "opened" | "pressed" | "onPress" | "onSubmit" | "onChange" => {
                None
            }
            "key" => {
                match key(a, parent) {
                    Ok(k) => the_key = Some(k),
                    Err(r) => {
                        refusals.push(r);
                        ok = false;
                    }
                }
                continue;
            }
            "layout" | "width" | "gap" | "padding" => {
                Some(portable("a layout request", Class::Unsupported, a.span))
            }
            // The messages the runtime shows for the cases a control meets
            // (records/console-design.md D83), on its Text or Column.
            other if is_message(other) && kind == PortableKind::Row => {
                Some(undeclared(other, a.span))
            }
            other if is_message(other) => None,
            other => Some(undeclared(other, a.span)),
        };
        let second_event = matches!(a.value, Value::Action { .. })
            && attrs
                .iter()
                .any(|b: &Attribute| matches!(b.value, Value::Action { .. }));
        let problem = problem.or_else(|| {
            second_event
                .then(|| unsupported("attribute:event", "a second event on one element", a.span))
        });
        match problem {
            Some(r) => {
                refusals.push(r);
                ok = false;
            }
            None => attrs.push(a),
        }
    }
    if !attrs.iter().any(|a| a.name == "id")
        && !raw
            .attrs
            .iter()
            .any(|a| matches!(&a.kind, RawAttrKind::Named { name, .. } if name == "id"))
    {
        refusals.push(refusal(
            "element:portable",
            Class::Invalid,
            "a portable kind needs an `id`",
            tag.span,
        ));
        ok = false;
    }
    // A Link goes somewhere (records/console-design.md D172); a destination
    // refused for its form is refused there, not here again.
    if kind == PortableKind::Link
        && !raw.attrs.iter().any(|a| {
            matches!(&a.kind, RawAttrKind::Named { name, .. }
                if LINK_DESTINATIONS.contains(&name.as_str()))
        })
    {
        refusals.push(refusal(
            "element:portable",
            Class::Invalid,
            "a Link needs its destination: `href` or `external`",
            tag.span,
        ));
        ok = false;
    }
    // An Image shows a picture and says what it is, or that it says nothing
    // (records/console-design.md D177).
    if kind == PortableKind::Image {
        let given = |attribute: &str| {
            raw.attrs
                .iter()
                .any(|a| matches!(&a.kind, RawAttrKind::Named { name, .. } if name == attribute))
        };
        let problem = if !given("source") {
            Some("an Image needs the resource of its picture: `source`")
        } else {
            match (given("label"), given("decorative")) {
                (true, true) => Some("a decorative Image has no label"),
                (false, false) => Some(
                    "an Image needs its text alternative, `label`, or says that it is decorative",
                ),
                _ => None,
            }
        };
        if let Some(why) = problem {
            refusals.push(refusal("element:portable", Class::Invalid, why, tag.span));
            ok = false;
        }
    }
    // A Stage names its script and says what it shows without it
    // (records/console-design.md D236).
    if kind == PortableKind::Stage {
        let given = |attribute: &str| {
            raw.attrs
                .iter()
                .any(|a| matches!(&a.kind, RawAttrKind::Named { name, .. } if name == attribute))
        };
        let problem = if !given("script") {
            Some("a Stage needs the resource of its script: `script`")
        } else if !given("label") {
            Some("a Stage needs its name: `label`")
        } else if !given("about") {
            Some("a Stage needs the text that says what its drawing shows: `about`")
        } else if !given("stop") {
            Some("a Stage needs the words of the button that ends its script: `stop`")
        } else if given("entries") != given("within") {
            Some(
                "a Stage names the entries a reader can choose, `entries`, and the element that \
                 repeats them, `within`: both or neither",
            )
        } else {
            None
        };
        if let Some(why) = problem {
            refusals.push(refusal("element:portable", Class::Invalid, why, tag.span));
            ok = false;
        }
    }
    // A Line is drawn of its points (records/console-design.md D219).
    if kind == PortableKind::Line
        && !raw
            .attrs
            .iter()
            .any(|a| matches!(&a.kind, RawAttrKind::Named { name, .. } if name == "points"))
    {
        refusals.push(refusal(
            "element:portable",
            Class::Invalid,
            "a Line needs its points: `points`",
            tag.span,
        ));
        ok = false;
    }
    // A Time shows how long something took or when it was, one of the two
    // (records/console-design.md D221).
    if kind == PortableKind::Time {
        let has = |wanted: &str| {
            raw.attrs
                .iter()
                .any(|a| matches!(&a.kind, RawAttrKind::Named { name, .. } if name == wanted))
        };
        if has("since") == has("at") || has("at") && (has("until") || has("asOf")) {
            refusals.push(refusal(
                "element:portable",
                Class::Invalid,
                "a Time shows how long something took, `since` with `until` and `asOf`, or when it \
                 was, `at`: one of the two",
                tag.span,
            ));
            ok = false;
        }
    }
    // A Cell shows one figure, or what it holds (records/console-design.md D222).
    let has = |wanted: &str| {
        raw.attrs
            .iter()
            .any(|a| matches!(&a.kind, RawAttrKind::Named { name, .. } if name == wanted))
    };
    let figure = kind == PortableKind::Cell
        && ["number", "duration", "total", "digits", "unit"]
            .into_iter()
            .chain(["unknownMessage", "missingMessage", "largestMessage"])
            .any(has);
    if figure {
        let shown = [has("number"), has("duration"), has("total")];
        if shown.into_iter().filter(|given| *given).count() != 1 {
            refusals.push(refusal(
                "element:portable",
                Class::Invalid,
                "a Cell shows one figure: a `number`, a `duration` or the `total` of its column",
                tag.span,
            ));
            ok = false;
        }
    }
    let content = match shape(src, raw.body, refusals) {
        None => None,
        Some(Shape::Empty) if tag.body.is_some() => {
            refusals.push(unsupported(
                "element:form",
                "an empty element with a closing tag",
                tag.span,
            ));
            None
        }
        Some(s) if kind == PortableKind::Image && !matches!(s, Shape::Empty) => {
            refusals.push(unsupported(
                "element:form",
                "an Image holds no children: it shows the picture of its source",
                tag.body.unwrap_or(tag.span),
            ));
            None
        }
        Some(s) if kind == PortableKind::Stage && !matches!(s, Shape::Empty) => {
            refusals.push(unsupported(
                "element:form",
                "a Stage holds no children: its script draws it",
                tag.body.unwrap_or(tag.span),
            ));
            None
        }
        Some(s) if kind == PortableKind::Line && !matches!(s, Shape::Empty) => {
            refusals.push(unsupported(
                "element:form",
                "a Line holds no children: it draws its points",
                tag.body.unwrap_or(tag.span),
            ));
            None
        }
        Some(s) if kind == PortableKind::Time && !matches!(s, Shape::Empty) => {
            refusals.push(unsupported(
                "element:form",
                "a Time holds no children: it shows its times",
                tag.body.unwrap_or(tag.span),
            ));
            None
        }
        Some(s) if figure && !matches!(s, Shape::Empty) => {
            refusals.push(unsupported(
                "element:form",
                "a Cell that shows a figure holds no children",
                tag.body.unwrap_or(tag.span),
            ));
            None
        }
        Some(s) if kind == PortableKind::Graph && !matches!(s, Shape::Empty) => {
            refusals.push(unsupported(
                "element:form",
                "a Graph holds no children: it draws the graph its attributes bind",
                tag.body.unwrap_or(tag.span),
            ));
            None
        }
        Some(Shape::Insertion(span)) if kind.holds_text() => Some((
            Vec::new(),
            Some(TextBody {
                span,
                runs: vec![TextRun::Children { span }],
            }),
        )),
        Some(Shape::Insertion(span)) => Some((vec![Node::Insertion(Insertion { span })], None)),
        Some(_) if kind.holds_text() => {
            refusals.push(unsupported(
                "text:form",
                &format!("a {} holds `{{children}}`", kind.name()),
                tag.body.unwrap_or(tag.span),
            ));
            None
        }
        Some(Shape::Empty) => Some((Vec::new(), None)),
        Some(Shape::Text(t)) => {
            refusals.push(unsupported(
                "text:form",
                &format!("a {} holds elements, not text", kind.name()),
                t.span,
            ));
            None
        }
        Some(Shape::Nodes(raws)) => nodes(src, raws, Parent::Body, refusals).map(|n| (n, None)),
    };
    let (children, text) = content?;
    ok.then_some(Node::Element(Element {
        tag,
        kind,
        attributes: attrs,
        key: the_key,
        children,
        text,
    }))
}

fn call(src: &str, raw: RawNode, parent: Parent, refusals: &mut Vec<Refusal>) -> Option<Node> {
    let tag = tag_of(&raw);
    let mut ok = true;
    let mut attrs = Vec::new();
    let mut the_key = None;
    for a in attributes(src, &raw.attrs, Host::Call) {
        match a {
            Ok(a) if a.name == "key" => match key(a, parent) {
                Ok(k) => the_key = Some(k),
                Err(r) => {
                    refusals.push(r);
                    ok = false;
                }
            },
            Ok(a) => attrs.push(a),
            Err(r) => {
                refusals.push(r);
                ok = false;
            }
        }
    }
    // A call binds the submission of the form its component's body is, by
    // onSubmit or by onChange, with the scope it names, both or neither
    // (records/console-design.md D142, records/page-decisions.md D246); a
    // press of its button binds no scope (records/run-host-design.md §3.1).
    let events: Vec<&Attribute> = attrs
        .iter()
        .filter(|a| matches!(a.value, Value::Action { .. }))
        .collect();
    let submit = events.iter().find(|a| a.name != "onPress");
    let scope = attrs.iter().find(|a: &&Attribute| a.name == "as");
    if let Some(b) = events.get(1) {
        refusals.push(unsupported(
            "attribute:event",
            "a second event on one element",
            b.span,
        ));
        ok = false;
    }
    let problem = match (submit, scope) {
        (_, Some(a)) if !identifier_value(a) => Some((
            "as names the form scope a call binds with an identifier: as=\"name\"",
            a.span,
        )),
        (Some(a), None) => Some((
            "a call's onSubmit or onChange binds the form scope it names: as=\"name\"",
            a.span,
        )),
        (None, Some(a)) => Some((
            "a call's form scope, as, belongs to the onSubmit or onChange it binds",
            a.span,
        )),
        _ => None,
    };
    if let Some((why, span)) = problem {
        refusals.push(refusal("attribute:event", Class::Invalid, why, span));
        ok = false;
    }
    let body = match shape(src, raw.body, refusals) {
        None => None,
        Some(Shape::Empty) if tag.body.is_some() => {
            refusals.push(unsupported(
                "element:form",
                "an empty element with a closing tag",
                tag.span,
            ));
            None
        }
        Some(Shape::Empty) => Some(CallBody::None),
        Some(Shape::Text(t)) => Some(CallBody::Text(t)),
        Some(Shape::Insertion(span)) => {
            refusals.push(misplaced(span));
            None
        }
        Some(Shape::Nodes(raws)) => {
            let span = tag.body.unwrap_or(tag.span);
            nodes(src, raws, Parent::Body, refusals).map(|nodes| CallBody::Children { span, nodes })
        }
    };
    let body = body?;
    ok.then_some(Node::Call(Call {
        tag,
        segment: None,
        attributes: attrs,
        key: the_key,
        body,
    }))
}

fn control(what: &str, class: Class, span: Span) -> Refusal {
    let reason = if class == Class::Unsupported {
        format!("{NOT_IN_SLICE}: {what}")
    } else {
        what.to_string()
    };
    refusal("control:form", class, reason, span)
}

/// The control tag's attributes by name, refusing keys, events and names
/// outside `names`.
fn control_attributes(
    src: &str,
    raw: &RawNode,
    names: &[&str],
    tag: &str,
    refusals: &mut Vec<Refusal>,
    map: impl Fn(&str, Refusal) -> Refusal,
) -> Option<Vec<Attribute>> {
    let mut ok = true;
    let mut out = Vec::new();
    for (a, r) in raw
        .attrs
        .iter()
        .zip(attributes(src, &raw.attrs, Host::Control))
    {
        let name = match &a.kind {
            RawAttrKind::Named { name, .. } => name.as_str(),
            _ => "",
        };
        let problem = match r {
            Err(e) => Some(map(name, e)),
            Ok(attr) if attr.name == "key" => Some(unsupported(
                "attribute:key",
                "a key belongs to the repeated child of an Each",
                attr.span,
            )),
            Ok(attr) if names.is_empty() || names.contains(&attr.name.as_str()) => {
                out.push(attr);
                None
            }
            Ok(attr) => Some(control(
                &format!("<{tag}> takes only {}", listed(names)),
                Class::Invalid,
                attr.span,
            )),
        };
        if let Some(p) = problem {
            refusals.push(p);
            ok = false;
        }
    }
    ok.then_some(out)
}

/// Names as a sentence lists them: `of`, `of and as`, `of, as and keyBy`.
fn listed(names: &[&str]) -> String {
    match names.split_last() {
        Some((last, [])) => last.to_string(),
        Some((last, rest)) => format!("{} and {last}", rest.join(", ")),
        None => String::new(),
    }
}

fn identifier_value(attr: &Attribute) -> bool {
    matches!(&attr.value, Value::Text { text, .. } if is_ident(text))
}

fn if_node(src: &str, raw: RawNode, parent: Parent, refusals: &mut Vec<Refusal>) -> Option<Node> {
    let tag = tag_of(&raw);
    if parent == Parent::Root {
        refusals.push(control(
            "an If as the template root",
            Class::Unsupported,
            tag.span,
        ));
        return None;
    }
    let attrs = control_attributes(src, &raw, &["test"], "If", refusals, |_, e| e);
    let mut ok = attrs.is_some();
    let test = attrs.and_then(|mut a| a.pop());
    match &test {
        Some(Attribute {
            value: Value::Expr { .. },
            ..
        }) => {}
        Some(t) => {
            refusals.push(control(
                "an If test is an expression: test={…}",
                Class::Unsupported,
                t.span,
            ));
            ok = false;
        }
        None if ok => {
            refusals.push(control(
                "an If needs test={…}",
                Class::Invalid,
                tag.start_tag,
            ));
            ok = false;
        }
        None => {}
    }
    let one_child = "an If holds one child per branch";
    let raws = match shape(src, raw.body, refusals) {
        None => return None,
        Some(Shape::Empty) => {
            refusals.push(control(one_child, Class::Unsupported, tag.span));
            return None;
        }
        Some(Shape::Text(t)) => {
            refusals.push(unsupported("text:form", "text in an If", t.span));
            return None;
        }
        Some(Shape::Insertion(span)) => {
            refusals.push(misplaced(span));
            return None;
        }
        Some(Shape::Nodes(raws)) => raws,
    };
    let elses: Vec<usize> = raws
        .iter()
        .enumerate()
        .filter(|(_, n)| n.name == "Else")
        .map(|(i, _)| i)
        .collect();
    let last = raws.len() - 1;
    if let Some(&bad) = elses.iter().find(|&&i| i != last).or(elses.get(1)) {
        let s = raws[bad].span;
        refusals.push(syntax(
            s.start as usize,
            s.end as usize,
            "an Else stands only as the last child of an If",
        ));
        return None;
    }
    let mut raws = raws;
    let else_raw = if elses.is_empty() { None } else { raws.pop() };
    if raws.len() != 1 {
        refusals.push(control(one_child, Class::Unsupported, tag.span));
        return None;
    }
    // The If of an Each skips the items its test is not true for (D179): it
    // holds the repeated child, which carries the key.
    let within = if parent == Parent::Each {
        if let Some(e) = &else_raw {
            refusals.push(control(
                "an If that skips the items of an Each takes no Else",
                Class::Unsupported,
                e.span,
            ));
            return None;
        }
        if CONTROLS.contains(&raws[0].name.as_str()) {
            refusals.push(control(KEYED, Class::Unsupported, raws[0].span));
            return None;
        }
        Parent::Each
    } else {
        Parent::Branch
    };
    let then = node(src, raws.pop()?, within, refusals);
    let otherwise = match else_raw {
        None => Some(None),
        Some(e) => else_node(src, e, refusals).map(Some),
    };
    let (then, otherwise, test) = (then?, otherwise?, test?);
    ok.then(|| {
        Node::If(If {
            tag,
            test,
            then: Box::new(then),
            otherwise,
        })
    })
}

/// The control flow tags, none of which is a repeated child of its own.
const CONTROLS: [&str; 5] = ["If", "Else", "Each", "Query", "Program"];

/// What an Each holds.
const KEYED: &str = "an Each holds one keyed element or call, which an If may hold";

fn else_node(src: &str, raw: RawNode, refusals: &mut Vec<Refusal>) -> Option<Else> {
    let tag = tag_of(&raw);
    if !raw.attrs.is_empty() {
        refusals.push(syntax(
            tag.start_tag.start as usize,
            tag.start_tag.end as usize,
            "an Else takes no attribute",
        ));
        return None;
    }
    let one_child = "an If holds one child per branch";
    match shape(src, raw.body, refusals)? {
        Shape::Empty => {
            refusals.push(control(one_child, Class::Unsupported, tag.span));
            None
        }
        Shape::Text(t) => {
            refusals.push(unsupported("text:form", "text in an Else", t.span));
            None
        }
        Shape::Insertion(span) => {
            refusals.push(misplaced(span));
            None
        }
        Shape::Nodes(mut raws) => {
            if raws.len() != 1 {
                refusals.push(control(one_child, Class::Unsupported, tag.span));
                return None;
            }
            let body = node(src, raws.pop()?, Parent::Branch, refusals)?;
            Some(Else {
                tag,
                body: Box::new(body),
            })
        }
    }
}

fn each(src: &str, raw: RawNode, parent: Parent, refusals: &mut Vec<Refusal>) -> Option<Node> {
    let tag = tag_of(&raw);
    if parent == Parent::Root {
        refusals.push(control(
            "an Each as the template root",
            Class::Unsupported,
            tag.span,
        ));
        return None;
    }
    let computed = "an Each over a computed list";
    let names = ["of", "as", "keyBy"];
    let attrs = control_attributes(src, &raw, &names, "Each", refusals, |name, e| {
        if name == "of" && e.class != Class::Invalid {
            control(computed, Class::Unsupported, e.span)
        } else {
            e
        }
    });
    let mut ok = attrs.is_some();
    let attrs = attrs.unwrap_or_default();
    let of = attrs.iter().find(|a| a.name == "of").cloned();
    let item = attrs.iter().find(|a| a.name == "as").cloned();
    let key_by = attrs.iter().find(|a| a.name == "keyBy").cloned();
    if let Some(a) = key_by
        .as_ref()
        .filter(|a| !matches!(&a.value, Value::Text { text, .. } if text == BY_POSITION))
    {
        refusals.push(refusal(
            "attribute:key",
            Class::Invalid,
            "keyBy=\"index\" keys the items by their position; keyBy takes no other value",
            a.span,
        ));
        ok = false;
    }
    match &of {
        Some(Attribute {
            value:
                Value::Expr {
                    expr: Expr::Path { .. },
                    ..
                },
            ..
        }) => {}
        Some(a) => {
            let span = match &a.value {
                Value::Expr { expr, .. } => expr.span(),
                v => v.span(),
            };
            refusals.push(control(computed, Class::Unsupported, span));
            ok = false;
        }
        None => {}
    }
    if let Some(a) = item.as_ref().filter(|a| !identifier_value(a)) {
        refusals.push(control(
            "as names the item with an identifier",
            Class::Invalid,
            a.span,
        ));
        ok = false;
    }
    if ok && (of.is_none() || item.is_none()) {
        refusals.push(control(
            "an Each needs of={…} and as=\"…\"",
            Class::Invalid,
            tag.start_tag,
        ));
        ok = false;
    }
    let child = match shape(src, raw.body, refusals)? {
        Shape::Empty => {
            refusals.push(control(KEYED, Class::Unsupported, tag.span));
            return None;
        }
        Shape::Text(t) => {
            refusals.push(unsupported("text:form", "text in an Each", t.span));
            return None;
        }
        Shape::Insertion(span) => {
            refusals.push(misplaced(span));
            return None;
        }
        Shape::Nodes(mut raws) => {
            if raws.len() > 1 {
                refusals.push(control(
                    "an Each with several children",
                    Class::Unsupported,
                    tag.span,
                ));
                return None;
            }
            raws.pop()?
        }
    };
    let skips = child.name == "If";
    if CONTROLS.contains(&child.name.as_str()) && !skips {
        refusals.push(control(KEYED, Class::Unsupported, child.span));
        return None;
    }
    let key = child
        .attrs
        .iter()
        .find(|a| matches!(&a.kind, RawAttrKind::Named { name, .. } if name == "key"))
        .map(|a| a.span);
    let span = child.span;
    // The repeated child has a key, or by position none; the key of a child
    // in an If is known once that is read.
    let keyed = |key: Option<Span>, refusals: &mut Vec<Refusal>| match (&key_by, key) {
        (Some(_), Some(k)) => {
            refusals.push(refusal(
                "attribute:key",
                Class::Invalid,
                "a key by position (keyBy=\"index\") takes no key on the repeated child",
                k,
            ));
            false
        }
        (None, None) => {
            refusals.push(control(
                "an Each child without key",
                Class::Unsupported,
                span,
            ));
            false
        }
        _ => true,
    };
    if !skips && !keyed(key, refusals) {
        return None;
    }
    let body = node(src, child, Parent::Each, refusals)?;
    if skips && !keyed(body.key().map(|k| k.span), refusals) {
        return None;
    }
    if !ok {
        return None;
    }
    Some(Node::Each(Each {
        tag,
        of: of?,
        item: item?,
        key_by,
        body: Box::new(body),
    }))
}

fn query(src: &str, raw: RawNode, parent: Parent, refusals: &mut Vec<Refusal>) -> Option<Node> {
    let tag = tag_of(&raw);
    if parent == Parent::Root {
        refusals.push(control(
            "a Query as the template root",
            Class::Unsupported,
            tag.span,
        ));
        return None;
    }
    let attrs = control_attributes(src, &raw, &[], "Query", refusals, |_, e| e);
    let mut ok = attrs.is_some();
    let mut source = None;
    let mut item = None;
    let mut arguments = Vec::new();
    let mut messages = Vec::new();
    for a in attrs.unwrap_or_default() {
        match a.name.as_str() {
            "source" | "as" if !identifier_value(&a) => {
                refusals.push(control(
                    &format!(
                        "{} names {} with an identifier",
                        a.name,
                        if a.name == "source" {
                            "a query use"
                        } else {
                            "the scope"
                        }
                    ),
                    Class::Invalid,
                    a.span,
                ));
                ok = false;
            }
            "source" => source = Some(a),
            "as" => item = Some(a),
            // The messages of the scope's `error` (records/console-design.md
            // D83).
            name if is_message(name) => messages.push(a),
            _ => arguments.push(a),
        }
    }
    if ok && (source.is_none() || item.is_none()) {
        refusals.push(control(
            "a Query needs source=\"…\" and as=\"…\"",
            Class::Invalid,
            tag.start_tag,
        ));
        ok = false;
    }
    let one = "a Query holds one child";
    let child = match shape(src, raw.body, refusals)? {
        Shape::Empty => {
            refusals.push(control(one, Class::Unsupported, tag.span));
            return None;
        }
        Shape::Text(t) => {
            refusals.push(unsupported("text:form", "text in a Query", t.span));
            return None;
        }
        Shape::Insertion(span) => {
            refusals.push(misplaced(span));
            return None;
        }
        Shape::Nodes(mut raws) => {
            if raws.len() != 1 {
                refusals.push(control(one, Class::Unsupported, tag.span));
                return None;
            }
            raws.pop()?
        }
    };
    let body = node(src, child, Parent::Query, refusals)?;
    if !ok {
        return None;
    }
    Some(Node::Query(Query {
        tag,
        source: source?,
        item: item?,
        arguments,
        messages,
        body: Box::new(body),
    }))
}

/// `<Program run="todoRun" as="run" ...Message>` and its one child, the scope
/// of the page's run of a declared program (records/run-host-design.md §3.1):
/// `run` names a `ui::ProgramRun` and `as` the scope, each with an identifier;
/// every other attribute is a message of the run's `error`, its code one of
/// [`RUN_MESSAGES`].
fn program(src: &str, raw: RawNode, parent: Parent, refusals: &mut Vec<Refusal>) -> Option<Node> {
    let tag = tag_of(&raw);
    if parent == Parent::Root {
        refusals.push(control(
            "a Program as the template root",
            Class::Unsupported,
            tag.span,
        ));
        return None;
    }
    let attrs = control_attributes(src, &raw, &[], "Program", refusals, |_, e| e);
    let mut ok = attrs.is_some();
    let mut run = None;
    let mut item = None;
    let mut messages = Vec::new();
    for a in attrs.unwrap_or_default() {
        match a.name.as_str() {
            "run" | "as" if !identifier_value(&a) => {
                refusals.push(control(
                    &format!(
                        "{} names {} with an identifier",
                        a.name,
                        if a.name == "run" {
                            "a program run"
                        } else {
                            "the scope"
                        }
                    ),
                    Class::Invalid,
                    a.span,
                ));
                ok = false;
            }
            "run" => run = Some(a),
            "as" => item = Some(a),
            name if message_code(name).is_some_and(|c| RUN_MESSAGES.contains(&c)) => {
                messages.push(a)
            }
            name => {
                refusals.push(control(
                    &format!(
                        "a Program takes run, as and the messages {}; not `{name}`",
                        RUN_MESSAGES
                            .iter()
                            .map(|c| format!("{c}Message"))
                            .collect::<Vec<_>>()
                            .join(", ")
                    ),
                    Class::Invalid,
                    a.span,
                ));
                ok = false;
            }
        }
    }
    if ok && (run.is_none() || item.is_none()) {
        refusals.push(control(
            "a Program needs run=\"…\" and as=\"…\"",
            Class::Invalid,
            tag.start_tag,
        ));
        ok = false;
    }
    let one = "a Program holds one child";
    let child = match shape(src, raw.body, refusals)? {
        Shape::Empty => {
            refusals.push(control(one, Class::Unsupported, tag.span));
            return None;
        }
        Shape::Text(t) => {
            refusals.push(unsupported("text:form", "text in a Program", t.span));
            return None;
        }
        Shape::Insertion(span) => {
            refusals.push(misplaced(span));
            return None;
        }
        Shape::Nodes(mut raws) => {
            if raws.len() != 1 {
                refusals.push(control(one, Class::Unsupported, tag.span));
                return None;
            }
            raws.pop()?
        }
    };
    let body = node(src, child, Parent::Program, refusals)?;
    if !ok {
        return None;
    }
    Some(Node::Program(Program {
        tag,
        run: run?,
        item: item?,
        messages,
        body: Box::new(body),
    }))
}
