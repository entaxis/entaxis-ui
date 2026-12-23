//! What an old component draws, as the syntax tree of a component of this
//! line, and the struct of the values that it shows.

use std::collections::{BTreeMap, BTreeSet};

use jsx_syntax::old::{self, Expr as Old, Item};
use jsx_syntax::{
    Args, Attribute, Call, CallBody, Component, Each, Element, Else, Expr, If, Inline, Insertion,
    Node, Parameter, PortableKind, Slot, Span, Tag, TextBody, TextRun, Value,
};

use super::print::{Functions, Printer};
use super::{Children, FRAGMENT, Mark, Notes, Part, blank, inline, is_component};

/// What a pass over all components finds out for the next one.
#[derive(Clone, Default, PartialEq)]
pub(super) struct Found {
    /// The components called below a test, whose values may be absent.
    pub(super) optional: BTreeSet<String>,
    /// Of each component the paths of its elements that have an ID.
    anchors: BTreeMap<String, BTreeMap<String, String>>,
    /// Whether a place takes one node where a component draws several.
    pub(super) fragment: bool,
}

/// The values of one component, or of one item of a repetition.
struct Scope {
    /// The path at which a screen reads them.
    at: Vec<String>,
    /// The test that a value stands under.
    guard: Option<String>,
    lets: Vec<String>,
    /// The name, the type and the value of each field.
    fields: Vec<(String, String, String)>,
}

impl Scope {
    fn at(at: Vec<String>) -> Scope {
        Scope {
            at,
            guard: None,
            lets: Vec::new(),
            fields: Vec::new(),
        }
    }

    fn declaration(&self, name: &str) -> String {
        let fields: String = self
            .fields
            .iter()
            .map(|(name, of, _)| format!("    {name}: {of},\n"))
            .collect();
        match fields.as_str() {
            "" => format!("\nstruct {name} {{}}\n"),
            fields => format!("\nstruct {name} {{\n{fields}}}\n"),
        }
    }

    fn body(&self, name: &str) -> String {
        let mut out = String::new();
        for line in &self.lets {
            out.push_str(&format!("    {line}\n"));
        }
        if self.fields.is_empty() {
            return format!("{out}    {name} {{}}\n");
        }
        out.push_str(&format!("    {name} {{\n"));
        for (name, _, value) in &self.fields {
            out.push_str(&format!("        {name}: {value},\n"));
        }
        out.push_str("    }\n");
        out
    }
}

pub(super) struct Screen<'a, 'n> {
    parts: &'a BTreeMap<String, Part<'a>>,
    part: &'a Part<'a>,
    package: &'a str,
    functions: &'a Functions,
    known: &'n Found,
    found: &'n mut Found,
    notes: &'n mut Notes<'a>,
    printer: Printer<'a>,
    scopes: Vec<Scope>,
    structs: Vec<String>,
    /// The nodes of what the component declares among the values, each with its
    /// place in the file.
    declared: Vec<(String, Span)>,
    holes: usize,
    ids: usize,
    /// The IDs of the elements around a place, none where a call or a
    /// repetition stands between them.
    place: Option<Vec<String>>,
}

fn tag(name: &str, span: Span) -> Tag {
    Tag {
        name: name.to_string(),
        name_span: span,
        span,
        start_tag: span,
        body: None,
    }
}

fn attribute(name: &str, value: Value, span: Span) -> Attribute {
    Attribute {
        name: name.to_string(),
        name_span: span,
        span,
        value,
    }
}

fn word(name: &str, text: &str, span: Span) -> Attribute {
    let text = Value::Text {
        text: text.to_string(),
        span,
        quoted: span,
    };
    attribute(name, text, span)
}

fn bound(name: &str, expr: Expr, span: Span) -> Attribute {
    attribute(name, Value::Expr { expr, braces: span }, span)
}

/// `name` with its first letter small, a name of systems/2.
fn small(name: &str) -> String {
    let mut chars = name.chars();
    let first = chars.next().map(|c| c.to_ascii_lowercase());
    first.into_iter().chain(chars).collect()
}

/// `text` with each line `by` places further in.
fn indent(text: &str, by: usize) -> String {
    let lines = text.lines().map(|line| format!("{:by$}{line}\n", ""));
    lines.collect()
}

/// The word that the name of a value starts with: the last name of the
/// expression without a number at its end.
fn word_of(value: &Old) -> &str {
    let name = match value {
        Old::Name(name) | Old::Field(_, name) => name,
        Old::Call(_, args) => match args.as_slice() {
            [first, ..] => return word_of(first),
            [] => "",
        },
        _ => "",
    };
    match name.trim_end_matches(|c: char| c.is_ascii_digit() || c == '_') {
        "" => "text",
        name => name,
    }
}

fn value_of(e: &old::Element, name: &str) -> Option<Old> {
    let a = e.attributes.iter().find(|a| a.name == name)?;
    Some(a.value.clone())
}

/// Whether an address starts with the scheme of an address outside the site.
fn external(value: &Old) -> bool {
    match value {
        Old::Text(text) => text.starts_with("http://") || text.starts_with("https://"),
        Old::Binary("+", first, _) => external(first),
        Old::Template(parts) => parts.first().is_some_and(external),
        _ => false,
    }
}

/// A description list whose terms and details stand in groups, as the model
/// has them.
fn groups(items: &[Item]) -> Vec<Item> {
    let mut out: Vec<Item> = Vec::new();
    for item in items {
        match item {
            Item::Element(e) if e.tag == "div" => out.push(Item::Element(old::Element {
                tag: "group".to_string(),
                ..e.clone()
            })),
            Item::Element(e) if matches!(e.tag.as_str(), "dt" | "dd") => {
                let details = |i: &Item| matches!(i, Item::Element(e) if e.tag == "dd");
                match out.last_mut() {
                    Some(Item::Element(g))
                        if g.tag == "group"
                            && g.attributes.is_empty()
                            && (e.tag == "dd" || !g.items.iter().any(details)) =>
                    {
                        g.items.push(item.clone());
                    }
                    _ => out.push(Item::Element(old::Element {
                        tag: "group".to_string(),
                        attributes: Vec::new(),
                        items: vec![item.clone()],
                        span: e.span,
                    })),
                }
            }
            Item::If {
                test,
                then,
                otherwise,
                span,
            } => out.push(Item::If {
                test: test.clone(),
                then: groups(then),
                otherwise: groups(otherwise),
                span: *span,
            }),
            Item::Each {
                of,
                item,
                items,
                span,
            } => out.push(Item::Each {
                of: of.clone(),
                item: item.clone(),
                items: groups(items),
                span: *span,
            }),
            other => out.push(other.clone()),
        }
    }
    out
}

/// The parts of a sentence `items`, each at the place `at`.
fn placed(items: &[Item], at: Span) -> Vec<Item> {
    let item = |item: &Item| match item {
        Item::Text { text, .. } => Item::Text {
            text: text.clone(),
            span: at,
        },
        Item::Value { value, .. } => Item::Value {
            value: value.clone(),
            span: at,
        },
        Item::Element(e) => {
            let mut e = e.clone();
            e.span = at;
            e.items = placed(&e.items, at);
            e.attributes.iter_mut().for_each(|a| a.span = at);
            Item::Element(e)
        }
        // A sentence takes no component that chooses or repeats.
        other => other.clone(),
    };
    items.iter().map(item).collect()
}

/// A component of this line and the struct and the function of its values.
pub(super) struct Written {
    pub(super) component: Component,
    pub(super) view: String,
    /// The nodes that `view` declares, each with its place in the file.
    pub(super) declared: Vec<(String, Span)>,
    pub(super) packages: BTreeSet<String>,
}

/// The component `part`, or none when what stands in it is refused.
pub(super) fn write<'a>(
    parts: &'a BTreeMap<String, Part<'a>>,
    part: &'a Part<'a>,
    package: &'a str,
    functions: &'a Functions,
    known: &Found,
    found: &mut Found,
    notes: &mut Notes<'a>,
) -> Option<Written> {
    let mut screen = Screen {
        parts,
        part,
        package,
        functions,
        known,
        found,
        notes,
        printer: Printer::new(functions),
        scopes: vec![Scope::at(vec!["view".to_string()])],
        structs: Vec::new(),
        declared: Vec::new(),
        holes: 0,
        ids: 0,
        place: Some(Vec::new()),
    };
    let nodes = screen.nodes(&part.items);
    let root = screen.one(nodes, part.span);
    let view = screen.view();
    for problem in std::mem::take(&mut screen.printer.problems) {
        screen.notes.refuse("expression", problem, part.span);
    }
    let packages = std::mem::take(&mut screen.printer.packages);
    let declared = std::mem::take(&mut screen.declared);
    let name = format!("{package}::{}View", part.name);
    let value_type = match known.optional.contains(&part.name) {
        true => format!("Option<{name}>"),
        false => name,
    };
    let span = part.span;
    Some(Written {
        component: Component {
            span,
            summary: part.file.summary.clone(),
            args: Some(Args {
                span,
                parameters: vec![Parameter {
                    span,
                    name: "view".to_string(),
                    name_span: span,
                    value_type,
                    type_span: span,
                    default: None,
                }],
                children: (part.children != Children::Text && part.children != Children::None)
                    .then(|| Slot {
                        span,
                        name: "children".to_string(),
                        name_span: span,
                        type_span: span,
                    }),
            }),
            root: root?,
        },
        view,
        declared,
        packages,
    })
}

/// The component [`FRAGMENT`].
pub(super) fn fragment(span: Span) -> Component {
    let slot = Slot {
        span,
        name: "children".to_string(),
        name_span: span,
        type_span: span,
    };
    Component {
        span,
        summary: None,
        args: Some(Args {
            span,
            parameters: Vec::new(),
            children: Some(slot),
        }),
        root: Node::Insertion(Insertion { span }),
    }
}

impl<'a> Screen<'a, '_> {
    /// The struct and the function of the component, and the structs of its
    /// repetitions.
    fn view(&mut self) -> String {
        let scope = self.scopes.pop().expect("the scope of the component");
        // A local value reads the ones before it.
        let mut lets = Vec::new();
        for (name, value) in self.part.file.lets.iter().rev() {
            if self.printer.lets.contains(name) {
                lets.push(format!("let let_{name} = {};", self.printer.value(value)));
            }
        }
        lets.reverse();
        lets.extend(scope.lets.iter().cloned());
        let scope = Scope { lets, ..scope };
        let name = &self.part.name;
        self.declare("type", &format!("{name}View"), self.part.span);
        self.declare("function", &format!("{}View", small(name)), self.part.span);
        let arguments: Vec<String> = self
            .part
            .arguments()
            .map(|name| format!("{name}: Any"))
            .collect();
        format!(
            "{}{}\n/// What the component {name} shows.\nfn {}View({}) -> {name}View {{\n{}}}\n",
            self.structs.concat(),
            scope.declaration(&format!("{name}View")),
            small(name),
            arguments.join(", "),
            scope.body(&format!("{name}View")),
        )
    }

    fn declare(&mut self, kind: &str, name: &str, span: Span) {
        let node = format!("{kind}:{}::{name}", self.package);
        self.declared.push((node, span));
    }

    fn scope(&mut self) -> &mut Scope {
        self.scopes.last_mut().expect("a scope")
    }

    /// The path of a new field `<word><n>` of the values, `empty` where the
    /// test around it is false.
    fn hole(&mut self, word: &str, of: &str, value: String, empty: &str, span: Span) -> Expr {
        self.holes += 1;
        let name = format!("{word}{}", self.holes);
        let scope = self.scope();
        let value = match &scope.guard {
            Some(guard) => format!("if {guard} {{ {value} }} else {{ {empty} }}"),
            None => value,
        };
        scope.fields.push((name.clone(), of.to_string(), value));
        let mut segments = scope.at.clone();
        segments.push(name);
        Expr::Path { segments, span }
    }

    fn text(&mut self, value: &Old, span: Span) -> Expr {
        let written = self.printer.text(value);
        self.hole(word_of(value), "String", written, "\"\"", span)
    }

    /// The attribute `name` of the value: the text itself, or a path to it.
    fn given(&mut self, name: &str, value: &Old, span: Span) -> Attribute {
        match value {
            Old::Text(text) => word(name, text, span),
            value => {
                let expr = self.text(value, span);
                bound(name, expr, span)
            }
        }
    }

    /// The nodes of `items`: what stands on a line of its own, and between
    /// two of them the text, the links and the marks of a sentence.
    fn nodes(&mut self, items: &[Item]) -> Vec<Node> {
        let mut out = Vec::new();
        let mut rest = items;
        while !rest.is_empty() {
            let phrases = rest.iter().take_while(|i| self.phrase(i)).count();
            let (sentence, after) = rest.split_at(phrases);
            out.extend(self.sentence(sentence));
            rest = after;
            if let [block, after @ ..] = rest {
                out.extend(self.block(block));
                rest = after;
            }
        }
        out
    }

    /// Whether `item` stands in a sentence.
    fn phrase(&self, item: &Item) -> bool {
        self.part.phrase(self.parts, item, 0)
    }

    fn sentence(&mut self, items: &[Item]) -> Vec<Node> {
        if blank(items) {
            return Vec::new();
        }
        let bare = |i: &Item| match i {
            Item::Text { text, .. } => !text.trim().is_empty(),
            Item::Value { .. } => true,
            _ => false,
        };
        let is_break = |i: &Item| matches!(i, Item::Element(e) if e.tag == "br");
        for item in items.iter().filter(|i| is_break(i)) {
            let Item::Element(e) = item else { continue };
            self.notes.leave("element:br", e.span);
        }
        if items.iter().any(bare) {
            let lines = items.split(is_break).filter(|line| !blank(line));
            return lines.filter_map(|line| self.paragraph(line)).collect();
        }
        let mut out = Vec::new();
        for item in items.iter().filter(|i| !is_break(i)) {
            match item {
                Item::Element(e) if is_component(&e.tag) => out.push(self.call(e)),
                Item::Element(e) if e.tag == "a" => out.extend(self.link(e)),
                Item::Element(e) if inline(&e.tag) == Some(Mark::Plain) => {
                    self.attributes(e, &[]);
                    out.extend(self.nodes(&e.items));
                }
                Item::If { .. } | Item::Each { .. } => out.extend(self.block(item)),
                item => out.extend(self.paragraph(std::slice::from_ref(item))),
            }
        }
        out
    }

    fn paragraph(&mut self, items: &[Item]) -> Option<Node> {
        let runs = self.runs(trim(items));
        let span = span_of(items);
        let role = word("role", "paragraph", span);
        self.holds("Text", "p", vec![role], runs, span)
    }

    /// An element of the kind `kind` that holds text.
    fn holds(
        &mut self,
        kind: &str,
        name: &str,
        mut attributes: Vec<Attribute>,
        runs: Vec<TextRun>,
        span: Span,
    ) -> Option<Node> {
        if !attributes.iter().any(|a| a.name == "id") {
            attributes.push(self.own_id(name, span));
        }
        (!runs.is_empty()).then(|| {
            Node::Element(Element {
                tag: tag(kind, span),
                kind: PortableKind::of(kind).expect("a kind of the model"),
                attributes,
                key: None,
                children: Vec::new(),
                text: Some(TextBody { span, runs }),
            })
        })
    }

    fn own_id(&mut self, name: &str, span: Span) -> Attribute {
        self.ids += 1;
        word("id", &format!("{name}-{}", self.ids), span)
    }

    fn runs(&mut self, items: &[Item]) -> Vec<TextRun> {
        let mut out = Vec::new();
        for item in items {
            match item {
                Item::Text { text, span } => out.push(TextRun::Literal {
                    text: text.clone(),
                    span: *span,
                }),
                Item::Value { span, .. } if self.part.is_slot(item) => {
                    out.push(TextRun::Children { span: *span });
                }
                Item::Value { value, span } => out.push(TextRun::Expr {
                    expr: self.text(value, *span),
                    braces: *span,
                }),
                Item::Element(e) if is_component(&e.tag) => out.extend(self.inlined(e)),
                Item::Element(e) => match inline(&e.tag) {
                    Some(Mark::Plain) => {
                        self.attributes(e, &[]);
                        out.extend(self.runs(&e.items));
                    }
                    Some(mark) => {
                        let form = match mark {
                            Mark::Link => self.destination(e).map(Inline::Link),
                            Mark::Code => Some(Inline::Code),
                            Mark::Emphasis => Some(Inline::Emphasis),
                            Mark::Strong | Mark::Plain => Some(Inline::Strong),
                        };
                        if mark != Mark::Link {
                            self.attributes(e, &[]);
                        }
                        if let (Some(form), Some(run)) = (form, self.single(&e.items, e.span)) {
                            out.push(TextRun::Inline {
                                form,
                                run: Box::new(run),
                                span: e.span,
                            });
                        }
                    }
                    None => self.notes.without(
                        "element",
                        &e.tag,
                        "it stands inside a sentence, which holds texts and links",
                        e.span,
                    ),
                },
                Item::If { span, .. } | Item::Each { span, .. } => {
                    if let Some(run) = self.single(std::slice::from_ref(item), *span) {
                        out.push(run);
                    }
                }
            }
        }
        out
    }

    /// The one run that shows `items`.
    fn single(&mut self, items: &[Item], span: Span) -> Option<TextRun> {
        if let [item] = items
            && self.part.is_slot(item)
        {
            return Some(TextRun::Children { span });
        }
        Some(match self.plain(items) {
            Old::Text(text) if text.is_empty() => return None,
            Old::Text(text) => TextRun::Literal { text, span },
            value => TextRun::Expr {
                expr: self.text(&value, span),
                braces: span,
            },
        })
    }

    /// The text of `items` without a mark, as an expression.
    fn plain(&mut self, items: &[Item]) -> Old {
        let mut parts = Vec::new();
        for item in items {
            match item {
                Item::Text { text, .. } => parts.push(Old::Text(text.clone())),
                Item::Value { value, .. } if !self.part.is_slot(item) => parts.push(value.clone()),
                Item::Element(e) if inline(&e.tag).is_some_and(|m| m != Mark::Link) => {
                    self.attributes(e, &[]);
                    self.notes.leave("element:inline", e.span);
                    parts.push(self.plain(&e.items));
                }
                Item::If {
                    test,
                    then,
                    otherwise,
                    ..
                } => {
                    let args = vec![test.clone(), self.plain(then), self.plain(otherwise)];
                    parts.push(Old::Call("if".to_string(), args));
                }
                Item::Each {
                    of, item, items, ..
                } => {
                    let of = Old::Call("itemsOf".to_string(), vec![of.clone()]);
                    let text = Old::Lambda(vec![item.clone()], Box::new(self.plain(items)));
                    let texts = Old::Call("map".to_string(), vec![of, text]);
                    let joined = vec![texts, Old::Text(String::new())];
                    parts.push(Old::Call("join_with".to_string(), joined));
                }
                Item::Value { span, .. } => self.notes.refuse(
                    "children",
                    "the children of a component stand inside a computed text",
                    *span,
                ),
                Item::Element(e) => self.notes.without(
                    "element",
                    &e.tag,
                    "it stands inside a computed text, which has no links and no components",
                    e.span,
                ),
            }
        }
        match parts.len() {
            1 => parts.remove(0),
            0 => Old::Text(String::new()),
            _ => Old::Template(parts),
        }
    }

    /// The runs of a component that stands inside a sentence, which read the
    /// values of its call.
    fn inlined(&mut self, e: &old::Element) -> Vec<TextRun> {
        let Some(part) = self.parts.get(&e.tag) else {
            return Vec::new();
        };
        let chooses = |i: &Item| matches!(i, Item::If { .. } | Item::Each { .. });
        if !part.items.iter().all(|i| self.phrase(i)) || part.any(&chooses) {
            self.notes.without(
                "component",
                &e.tag,
                "it stands inside a sentence and draws more than one text",
                e.span,
            );
            return Vec::new();
        }
        let Expr::Path { segments, .. } = self.values(e, part) else {
            return Vec::new();
        };
        // The component itself is written apart, with its notes.
        let mut found = Found::default();
        let mut notes = Notes::new(part.path, self.notes.leave);
        let mut inner = Screen {
            parts: self.parts,
            part,
            package: self.package,
            functions: self.functions,
            known: self.known,
            found: &mut found,
            notes: &mut notes,
            printer: Printer::new(self.functions),
            scopes: vec![Scope::at(segments)],
            structs: Vec::new(),
            declared: Vec::new(),
            holes: 0,
            ids: 0,
            place: None,
        };
        // What it draws stands at its call, a place in the file of the caller.
        inner.runs(trim(&placed(&part.items, e.span)))
    }

    fn block(&mut self, item: &Item) -> Option<Node> {
        match item {
            Item::Element(e) if is_component(&e.tag) => Some(self.call(e)),
            Item::Element(e) => self.element(e),
            Item::If {
                test,
                then,
                otherwise,
                span,
            } => self.choice(test, then, otherwise, *span),
            Item::Each {
                of,
                item,
                items,
                span,
            } => self.repetition(of, item, items, *span),
            Item::Value { span, .. } => Some(Node::Insertion(Insertion { span: *span })),
            Item::Text { .. } => None,
        }
    }

    /// `nodes` where one node stands: several are the children of the
    /// component [`FRAGMENT`], which draws them and nothing around them.
    fn one(&mut self, mut nodes: Vec<Node>, span: Span) -> Option<Node> {
        if nodes.len() < 2 {
            return nodes.pop();
        }
        self.found.fragment = true;
        Some(Node::Call(Call {
            tag: tag(FRAGMENT, span),
            segment: None,
            attributes: Vec::new(),
            key: None,
            body: CallBody::Children { span, nodes },
        }))
    }

    fn call(&mut self, e: &old::Element) -> Node {
        let part = &self.parts[&e.tag];
        let root = self.place.as_ref().is_some_and(Vec::is_empty);
        if part.anchored && !root {
            self.notes.refuse(
                "attribute:href",
                format!(
                    "{} links to an element of its own, whose address holds what stands around \
                     the call: it is called at the root of a component alone",
                    e.tag
                ),
                e.span,
            );
        }
        let view = self.values(e, part);
        let segment = (!root).then(|| {
            self.ids += 1;
            format!("{}-{}", small(&e.tag), self.ids)
        });
        let place = self.place.take();
        let body = match part.children {
            _ if blank(&e.items) => CallBody::None,
            Children::Block => CallBody::Children {
                span: e.span,
                nodes: self.nodes(&e.items),
            },
            Children::Inline => CallBody::Text(TextBody {
                span: e.span,
                runs: self.runs(trim(&e.items)),
            }),
            Children::Text | Children::None => CallBody::None,
        };
        self.place = place;
        Node::Call(Call {
            tag: tag(&e.tag, e.span),
            segment,
            attributes: vec![bound("view", view, e.span)],
            key: None,
            body,
        })
    }

    /// The path of the values that the call `e` shows.
    fn values(&mut self, e: &old::Element, part: &Part<'_>) -> Expr {
        let mut arguments = Vec::new();
        for name in part.arguments() {
            let value = match part.children == Children::Text && name == "children" {
                true => self.plain(&e.items),
                false => value_of(e, name).unwrap_or(Old::Null),
            };
            arguments.push(self.printer.value(&value));
        }
        if self.scope().guard.is_some() {
            self.found.optional.insert(e.tag.clone());
        }
        let absent = match self.known.optional.contains(&e.tag) {
            true => "?",
            false => "",
        };
        let name = small(&e.tag);
        let value = format!("{name}View({})", arguments.join(", "));
        let of = format!("{}View{absent}", e.tag);
        self.hole(&name, &of, value, "null", e.span)
    }

    fn choice(
        &mut self,
        test: &Old,
        then: &[Item],
        otherwise: &[Item],
        span: Span,
    ) -> Option<Node> {
        if blank(then) {
            let test = Old::Not(Box::new(test.clone()));
            return self.choice(&test, otherwise, &[], span);
        }
        self.holes += 1;
        let name = format!("test{}", self.holes);
        let truth = self.printer.truth(test);
        let scope = self.scope();
        let outer = scope.guard.clone();
        let truth = match &outer {
            Some(guard) => format!("if {guard} {{ {truth} }} else {{ false }}"),
            None => truth,
        };
        scope.lets.push(format!("let {name} = {truth};"));
        scope
            .fields
            .push((name.clone(), "Bool".to_string(), name.clone()));
        let mut segments = scope.at.clone();
        segments.push(name.clone());
        let mut branch = |guard: String, items: &[Item]| {
            self.scope().guard = Some(guard);
            let nodes = self.nodes(items);
            self.one(nodes, span)
        };
        let then = branch(name.clone(), then);
        let otherwise = match (&outer, blank(otherwise)) {
            (_, true) => None,
            (Some(outer), _) => branch(format!("{outer} && !{name}"), otherwise),
            (None, _) => branch(format!("!{name}"), otherwise),
        };
        self.scope().guard = outer;
        Some(Node::If(If {
            tag: tag("If", span),
            test: bound("test", Expr::Path { segments, span }, span),
            then: Box::new(then?),
            otherwise: otherwise.map(|body| Else {
                tag: tag("Else", span),
                body: Box::new(body),
            }),
        }))
    }

    fn repetition(&mut self, of: &Old, item: &str, items: &[Item], span: Span) -> Option<Node> {
        self.holes += 1;
        let row = format!("row{}", self.holes);
        let name = format!("{}Row{}", self.part.name, self.holes);
        let place = self.place.take();
        self.scopes.push(Scope::at(vec![row.clone()]));
        let nodes = self.nodes(items);
        let body = self.one(nodes, span);
        let scope = self.scopes.pop().expect("the scope of the item");
        self.place = place;
        self.structs.push(scope.declaration(&name));
        self.declare("type", &name, span);
        let of = self.printer.items(of);
        let lines = scope.body(&name);
        let values = match scope.lets.is_empty() {
            true => indent(&lines, 4).trim().to_string(),
            false => format!("{{\n{}        }}", indent(&lines, 8)),
        };
        let value = format!("map({of}, |{item}| {values})");
        let list = self.hole("list", &format!("List<{name}>"), value, "[]", span);
        Some(Node::Each(Each {
            tag: tag("Each", span),
            of: bound("of", list, span),
            item: word("as", &row, span),
            key_by: Some(word("keyBy", "index", span)),
            body: Box::new(body?),
        }))
    }

    fn element(&mut self, e: &old::Element) -> Option<Node> {
        const COLUMN: &str = "Column";
        let (kind, role, texts) = match e.tag.as_str() {
            "main" => (COLUMN, "main", false),
            "nav" => (COLUMN, "navigation", false),
            "banner" => (COLUMN, "header", false),
            "contentinfo" => (COLUMN, "footer", false),
            "ul" => ("UnorderedList", "", false),
            "ol" => ("OrderedList", "", false),
            "li" => ("ListItem", "", false),
            "dl" => ("DescriptionList", "", false),
            "group" => ("DescriptionGroup", "", false),
            "dt" => ("DescriptionTerm", "", true),
            "dd" => ("DescriptionDetails", "", false),
            "table" => ("Table", "", false),
            "tr" => ("TableRow", "", false),
            "th" => ("HeaderCell", "", true),
            "td" => ("Cell", "", false),
            "caption" => ("Caption", "", true),
            "h1" | "h2" | "h3" | "h4" | "h5" | "h6" => ("Text", "heading", true),
            "p" if value_of(e, "role") == Some(Old::Text("status".to_string())) => {
                ("Text", "status", true)
            }
            "p" | "figcaption" => ("Text", "paragraph", true),
            "pre" => ("Text", "code", true),
            _ => (COLUMN, "", false),
        };
        let named = kind == COLUMN;
        let label = value_of(e, "aria-label").filter(|_| named);
        let mut attributes = Vec::new();
        match (role, &label) {
            ("", None) => {}
            ("", Some(_)) => attributes.push(word("role", "group", e.span)),
            (role, _) => attributes.push(word("role", role, e.span)),
        }
        if let Some(label) = &label {
            attributes.push(self.given("label", label, e.span));
        }
        if role == "heading" {
            let value = u64::from(e.tag.as_bytes()[1] - b'0');
            let level = Expr::Nat {
                value,
                span: e.span,
            };
            attributes.push(bound("level", level, e.span));
        }
        self.attributes(
            e,
            if named {
                &["aria-label", "id"]
            } else {
                &["id"]
            },
        );
        let place = self.place.clone();
        let id = match value_of(e, "id") {
            Some(Old::Text(id)) => {
                let plain = |c: char| c.is_ascii_alphanumeric() || c == '-';
                if !id.chars().all(plain) {
                    self.notes.refuse(
                        "attribute:id",
                        format!(
                            "the ID `{id}` holds another character than a letter, a digit and `-`"
                        ),
                        e.span,
                    );
                }
                if let Some(place) = &place {
                    let path = place.iter().chain([&id]).cloned().collect::<Vec<_>>();
                    let of = self.found.anchors.entry(self.part.name.clone());
                    of.or_default().insert(id.clone(), path.join("."));
                }
                attributes.push(word("fragment", &id, e.span));
                word("id", &id, e.span)
            }
            Some(value) => {
                let written = self.printer.text(&value);
                let expr = self.hole("anchor", "String", written, "\"\"", e.span);
                attributes.push(bound("fragment", expr.clone(), e.span));
                bound("id", expr, e.span)
            }
            None => self.own_id(&e.tag, e.span),
        };
        if let Some(place) = &mut self.place
            && let Value::Text { text, .. } = &id.value
        {
            place.push(text.clone());
        } else {
            self.place = None;
        }
        attributes.push(id);
        let mut items = &e.items[..];
        let held;
        let mut control = None;
        if e.tag == "dl" {
            held = groups(items);
            items = &held;
        } else if e.tag == "details" {
            let is_summary = |i: &Item| matches!(i, Item::Element(e) if e.tag == "summary");
            let (summary, rest): (Vec<Item>, Vec<Item>) =
                items.iter().cloned().partition(is_summary);
            let label = match summary.as_slice() {
                [Item::Element(s)] => self.plain(&s.items),
                _ => {
                    let why = "it has no summary, which is its name";
                    self.notes.refuse("element:details", why, e.span);
                    Old::Text(String::new())
                }
            };
            attributes.push(word("control", "Disclosure", e.span));
            attributes.push(self.given("label", &label, e.span));
            held = rest;
            items = &held;
            control = Some(());
        }
        let cell = matches!(e.tag.as_str(), "td" | "th");
        let node = if texts && !(cell && blank(items)) {
            let runs = self.runs(trim(items));
            self.holds(kind, &e.tag, attributes, runs, e.span)
        } else {
            let children = self.nodes(items);
            (control.is_some() || cell || !children.is_empty()).then(|| {
                Node::Element(Element {
                    tag: tag(kind, e.span),
                    kind: PortableKind::of(kind).expect("a kind of the model"),
                    attributes,
                    key: None,
                    children,
                    text: None,
                })
            })
        };
        self.place = place;
        node
    }

    /// Notes the attributes of `e` but `read`: what has no part in what the
    /// page says is left out, the rest is refused.
    fn attributes(&mut self, e: &old::Element, read: &[&str]) {
        for a in &e.attributes {
            let name = a.name.as_str();
            let role = match &a.value {
                Old::Text(role) if name == "role" => role.as_str(),
                _ => "",
            };
            match name {
                _ if read.contains(&name) => {}
                "class" | "aria-current" | "scope" => {
                    self.notes.leave(&format!("attribute:{name}"), a.span);
                }
                // A frame around a wide table: the page scrolls it without.
                "tabindex" if value_of(e, "aria-label").is_some() => {
                    self.notes.leave("attribute:tabindex", a.span);
                }
                "role" if role == "status" && e.tag == "p" => {}
                "role" if matches!(role, "group" | "region") && read.contains(&"aria-label") => {}
                _ => self.notes.without(
                    "attribute",
                    name,
                    "no element of the model takes it",
                    a.span,
                ),
            }
        }
    }

    fn link(&mut self, e: &old::Element) -> Option<Node> {
        let to = self.destination(e)?;
        let runs = self.runs(trim(&e.items));
        self.holds("Link", "a", vec![to], runs, e.span)
    }

    fn destination(&mut self, e: &old::Element) -> Option<Attribute> {
        self.attributes(e, &["href"]);
        let Some(href) = value_of(e, "href") else {
            self.notes
                .refuse("element:a", "a link without an address", e.span);
            return None;
        };
        if let Old::Text(text) = &href
            && let Some(id) = text.strip_prefix('#')
        {
            let of = self.known.anchors.get(&self.part.name);
            let path = of.and_then(|of| of.get(id));
            if path.is_none() {
                let why = format!(
                    "`#{id}` is no ID of this file that stands outside every call and repetition"
                );
                self.notes.refuse("attribute:href", why, e.span);
            }
            let path = path.map_or(id, String::as_str);
            return Some(word("href", &format!("#{path}"), e.span));
        }
        let name = if external(&href) { "external" } else { "href" };
        Some(self.given(name, &href, e.span))
    }
}

/// `items` without what draws nothing at its two ends.
fn trim(items: &[Item]) -> &[Item] {
    let empty = |i: &Item| blank(std::slice::from_ref(i));
    let first = items.iter().position(|i| !empty(i)).unwrap_or(items.len());
    let last = items
        .iter()
        .rposition(|i| !empty(i))
        .map_or(first, |i| i + 1);
    &items[first..last]
}

fn span_of(items: &[Item]) -> Span {
    let spans = || {
        items.iter().map(|i| match i {
            Item::Text { span, .. }
            | Item::Value { span, .. }
            | Item::If { span, .. }
            | Item::Each { span, .. } => *span,
            Item::Element(e) => e.span,
        })
    };
    Span {
        start: spans().map(|s| s.start).min().unwrap_or(0),
        end: spans().map(|s| s.end).max().unwrap_or(0),
    }
}
