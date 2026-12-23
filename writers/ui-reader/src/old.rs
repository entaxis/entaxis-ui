//! The component files of UI 0.6.x ([`jsx_syntax::old`]), read into units of
//! this line (records/old-page-reader.md).
//!
//! An old component computes and draws in one expression. Here the two part.
//! The unit [`VIEW`] of systems/2 computes: each component has a struct with a
//! field for every value it shows, `BookCardView`, and a function that fills
//! it from the component's arguments, `bookCardView`. The screens show: what a
//! component draws becomes the syntax tree of a component of this line, whose
//! expressions are paths into that struct, and [`crate::Lower`] writes it as it
//! writes every other.
//!
//! It serves the old line alone: this module, its children and
//! [`jsx_syntax::old`] go when no page of UI 0.6.x is left.

mod print;
mod screen;

use std::collections::{BTreeMap, BTreeSet};

use jsx_syntax::old::{self, Element, Expr, Item};
use jsx_syntax::{Class, Component, Refusal, Span};
use spec_model::v2::Model;
use spec_protocol::{CoverageEntry, File, Location, Provenance, ReaderAnswer, RefusalClass};

use crate::{SourceSyntax, resolve};
use print::Functions;
use screen::Found;

/// The option that names what the reader may leave out of the pages, each with
/// an entry in the coverage: elements, attributes and components by their
/// names, a `,` between two.
pub const LEAVE: &str = "leave";

/// The unit of the functions that compute what the pages show.
pub const VIEW: &str = "view.spec";

/// The component that draws its children and nothing around them.
const FRAGMENT: &str = "Fragment";

/// How a component takes the children of its call.
#[derive(Clone, Copy, Debug, PartialEq)]
enum Children {
    None,
    /// An expression reads them: a text among its arguments.
    Text,
    /// A text or a link shows them.
    Inline,
    Block,
}

/// One component file and what it draws.
struct Part<'a> {
    path: &'a str,
    name: String,
    span: Span,
    file: old::File,
    items: Vec<Item>,
    children: Children,
    /// Whether it links to an element of its own.
    anchored: bool,
}

impl Part<'_> {
    /// The arguments of the function of its values.
    fn arguments(&self) -> impl Iterator<Item = &str> {
        let text = self.children == Children::Text;
        self.file
            .arguments
            .iter()
            .filter(move |a| !a.drawing || text)
            .map(|a| a.name.as_str())
    }

    /// Whether `item` is the place of its children.
    fn is_slot(&self, item: &Item) -> bool {
        matches!(item, Item::Value { value: Expr::Name(name), .. } if name == "children")
            && matches!(self.children, Children::Inline | Children::Block)
    }

    /// Whether `item` stands in a sentence: a text, a value, an element of
    /// one, or a component that draws nothing else. `depth` ends a circle of
    /// components.
    fn phrase(&self, parts: &BTreeMap<String, Part<'_>>, item: &Item, depth: usize) -> bool {
        let all = |items: &[Item]| items.iter().all(|i| self.phrase(parts, i, depth));
        match item {
            Item::Text { .. } => true,
            Item::Value { .. } => !self.is_slot(item) || self.children == Children::Inline,
            Item::Element(e) if is_component(&e.tag) => parts.get(&e.tag).is_some_and(|part| {
                let flat = matches!(part.children, Children::None | Children::Text);
                let inner = |i: &Item| part.phrase(parts, i, depth + 1);
                flat && depth < parts.len() && part.items.iter().all(inner)
            }),
            Item::Element(e) => e.tag == "br" || inline(&e.tag).is_some(),
            Item::If {
                then, otherwise, ..
            } => all(then) && all(otherwise),
            Item::Each { items, .. } => all(items),
        }
    }

    /// Whether `is` holds of an item, however deep.
    fn any(&self, is: &dyn Fn(&Item) -> bool) -> bool {
        any(&self.items, is)
    }
}

fn any(items: &[Item], is: &dyn Fn(&Item) -> bool) -> bool {
    items.iter().any(|item| {
        is(item)
            || match item {
                Item::Element(e) => any(&e.items, is),
                Item::If {
                    then, otherwise, ..
                } => any(then, is) || any(otherwise, is),
                Item::Each { items, .. } => any(items, is),
                Item::Text { .. } | Item::Value { .. } => false,
            }
    })
}

/// Whether `items` draw nothing, or a space alone.
fn blank(items: &[Item]) -> bool {
    items
        .iter()
        .all(|i| matches!(i, Item::Text { text, .. } if text.trim().is_empty()))
}

fn is_component(tag: &str) -> bool {
    tag.starts_with(|c: char| c.is_ascii_uppercase())
}

/// What an inline element makes of its text.
#[derive(Clone, Copy, PartialEq)]
enum Mark {
    /// Nothing: `span`.
    Plain,
    Strong,
    Emphasis,
    Code,
    Link,
}

fn inline(tag: &str) -> Option<Mark> {
    Some(match tag {
        "small" | "span" | "time" => Mark::Plain,
        "b" | "strong" => Mark::Strong,
        "em" | "i" => Mark::Emphasis,
        "code" => Mark::Code,
        "a" => Mark::Link,
        _ => return None,
    })
}

/// What of a file is left out and what is refused.
#[derive(Clone)]
struct Notes<'a> {
    path: &'a str,
    leave: &'a BTreeSet<&'a str>,
    left: BTreeSet<&'a str>,
    entries: Vec<CoverageEntry>,
    refusals: Vec<Refusal>,
}

impl<'a> Notes<'a> {
    fn new(path: &'a str, leave: &'a BTreeSet<&'a str>) -> Notes<'a> {
        Notes {
            path,
            leave,
            left: BTreeSet::new(),
            entries: Vec::new(),
            refusals: Vec::new(),
        }
    }

    /// The page says the same without `kind`.
    fn leave(&mut self, kind: &str, span: Span) {
        let at = Location::range(self.path, span.start, span.end);
        self.entries.push(CoverageEntry::comment(at, kind));
    }

    fn refuse(&mut self, kind: &str, why: impl Into<String>, span: Span) {
        let refusal = Refusal::new(kind, Class::Unsupported, why, 0, 0);
        self.refusals.push(Refusal { span, ..refusal });
    }

    /// The model has no form for `name`: it is refused, or left out where the
    /// option [`LEAVE`] names it.
    fn without(&mut self, kind: &str, name: &str, why: &str, span: Span) {
        let named = format!("{kind}:{name}");
        let Some(name) = self.leave.get(name) else {
            let why = format!("{why}; `--option {LEAVE}={name}` leaves it out");
            return self.refuse(&named, why, span);
        };
        self.left.insert(name);
        let at = Location::range(self.path, span.start, span.end);
        self.entries.push(CoverageEntry::refused(
            at,
            &named,
            RefusalClass::Unsupported,
            why,
        ));
    }
}

/// Reads an old file: a component that an expression calls becomes an element,
/// and what draws nothing goes with the test that it stands under.
struct Draw<'a, 'n> {
    files: &'a BTreeMap<String, Source<'a>>,
    /// The components that draw nothing.
    empty: &'n BTreeSet<String>,
    file: &'a old::File,
    notes: &'n mut Notes<'a>,
}

struct Source<'a> {
    path: &'a str,
    span: Span,
    file: old::File,
}

impl Draw<'_, '_> {
    fn items(&mut self, items: &[Item]) -> Vec<Item> {
        let mut out = Vec::new();
        for item in items {
            match item {
                Item::Text { .. } => out.push(item.clone()),
                Item::Value { value, span } => out.extend(self.value(value, *span)),
                Item::Element(e) => out.extend(self.element(e)),
                Item::If {
                    test,
                    then,
                    otherwise,
                    span,
                } => {
                    let (then, otherwise) = (self.items(then), self.items(otherwise));
                    out.extend(choice(test, then, otherwise, *span));
                }
                Item::Each {
                    of,
                    item,
                    items,
                    span,
                } => {
                    let items = self.items(items);
                    out.extend(each(of, item, items, *span));
                }
            }
        }
        out
    }

    /// The expression of the local value `let.<name>` that `e` is.
    fn local(&self, e: &Expr) -> Option<&Expr> {
        let Expr::Field(of, name) = e else {
            return None;
        };
        let known = |(n, _): &&(String, Expr)| n == name;
        let is_let = matches!(&**of, Expr::Name(root) if root == "let");
        is_let.then(|| self.file.lets.iter().find(known).map(|(_, e)| e))?
    }

    /// Whether `e` is a drawing: a component is called in it, or it is the
    /// children.
    fn draws(&self, e: &Expr) -> bool {
        match e {
            Expr::Name(name) => self
                .file
                .arguments
                .iter()
                .any(|a| a.drawing && a.name == *name),
            Expr::Binary("+", a, b) => self.draws(a) || self.draws(b),
            Expr::Lambda(_, e) => self.draws(e),
            Expr::Call(name, _) if is_component(name) => true,
            Expr::Call(name, args) => match (name.as_str(), args.as_slice()) {
                ("if", [_, a, b]) => self.draws(a) || self.draws(b),
                ("join_with", [list, _]) => self.draws(list),
                ("map", [_, item]) => self.draws(item),
                _ => false,
            },
            e => self.local(e).is_some_and(|e| self.draws(e)),
        }
    }

    fn value(&mut self, e: &Expr, span: Span) -> Vec<Item> {
        match e {
            Expr::Null => return Vec::new(),
            Expr::Text(text) if text.is_empty() => return Vec::new(),
            Expr::Text(text) => {
                let text = text.clone();
                return vec![Item::Text { text, span }];
            }
            Expr::Name(_) => {}
            _ if !self.draws(e) => {}
            Expr::Binary(_, a, b) => {
                let mut out = self.value(a, span);
                out.extend(self.value(b, span));
                return out;
            }
            Expr::Call(name, args) if is_component(name) => {
                return self.called(name, args, span);
            }
            Expr::Call(name, args) => match (name.as_str(), args.as_slice()) {
                ("if", [test, a, b]) => {
                    let (a, b) = (self.value(a, span), self.value(b, span));
                    return choice(test, a, b, span).into_iter().collect();
                }
                ("join_with", [Expr::Call(map, of), Expr::Text(between)])
                    if map == "map" && between.trim().is_empty() =>
                {
                    if let [of, Expr::Lambda(names, item)] = of.as_slice()
                        && let [name] = names.as_slice()
                    {
                        let items = self.value(item, span);
                        return each(of, name, items, span).into_iter().collect();
                    }
                }
                _ => {}
            },
            e => {
                if let Some(e) = self.local(e).cloned() {
                    return self.value(&e, span);
                }
            }
        }
        if self.draws(e) && !matches!(e, Expr::Name(_)) {
            let why = "a drawing in a form that no rule reads";
            self.notes.refuse("expression", why, span);
        }
        let value = e.clone();
        vec![Item::Value { value, span }]
    }

    /// A component that an expression calls, `Mark("late", book.days)`.
    fn called(&mut self, name: &str, args: &[Expr], span: Span) -> Vec<Item> {
        let mut attributes = Vec::new();
        let mut items = Vec::new();
        if let Some(source) = self.files.get(name) {
            let declared = &source.file.arguments;
            if args.len() > declared.len() {
                let (given, taken) = (args.len(), declared.len());
                let why = format!("{name} takes {taken} arguments and gets {given}");
                self.notes.refuse("call", why, span);
            }
            for (a, value) in declared.iter().zip(args) {
                if a.drawing {
                    items = self.value(value, span);
                } else {
                    attributes.push(old::Attribute {
                        name: a.name.clone(),
                        value: value.clone(),
                        span,
                    });
                }
            }
        }
        let tag = name.to_string();
        self.component(Element {
            tag,
            attributes,
            items,
            span,
        })
    }

    fn component(&mut self, e: Element) -> Vec<Item> {
        let tag = e.tag.as_str();
        let source = match self.files.get(tag) {
            Some(source) if !self.notes.leave.contains(tag) => source,
            _ => {
                let why = "no file of the request draws it";
                self.notes.without("component", tag, why, e.span);
                return Vec::new();
            }
        };
        for a in &e.attributes {
            let known = |of: &old::Argument| of.name == a.name && !of.drawing;
            if !source.file.arguments.iter().any(known) {
                let why = format!("<{tag}> takes no `{}`", a.name);
                self.notes.refuse("attribute", why, a.span);
            }
        }
        if self.empty.contains(tag) {
            self.notes.leave("call:empty", e.span);
            return Vec::new();
        }
        vec![Item::Element(e)]
    }

    fn element(&mut self, e: &Element) -> Vec<Item> {
        let tag = e.tag.as_str();
        if is_component(tag) {
            let items = self.items(&e.items);
            return self.component(Element { items, ..e.clone() });
        }
        match tag {
            "doctype" | "head" | "link" | "meta" | "noscript" | "style" | "title" => {
                self.notes.leave("element:page", e.span);
                return Vec::new();
            }
            "html" | "thead" | "tbody" | "tfoot" => {
                self.notes.leave("element:frame", e.span);
                return self.items(&e.items);
            }
            // The header and the footer of the page are landmarks, those of a
            // section are not.
            "body" => {
                self.notes.leave("element:frame", e.span);
                let mut items = e.items.clone();
                for item in &mut items {
                    if let Item::Element(e) = item {
                        match e.tag.as_str() {
                            "header" => e.tag = "banner".to_string(),
                            "footer" => e.tag = "contentinfo".to_string(),
                            _ => {}
                        }
                    }
                }
                return self.items(&items);
            }
            "article" | "banner" | "caption" | "contentinfo" | "dd" | "details" | "div" | "dl"
            | "dt" | "figcaption" | "figure" | "footer" | "h1" | "h2" | "h3" | "h4" | "h5"
            | "h6" | "header" | "li" | "main" | "nav" | "ol" | "p" | "pre" | "section"
            | "summary" | "table" | "td" | "th" | "tr" | "ul" => {}
            "br" => return vec![Item::Element(e.clone())],
            _ if inline(tag).is_some() => {}
            _ => {
                let why = "the model has no kind for it";
                self.notes.without("element", tag, why, e.span);
                return Vec::new();
            }
        }
        let items = self.items(&e.items);
        if items.is_empty() && inline(tag).is_some() {
            let is_name = |a: &old::Attribute| a.name == "aria-label" || a.name == "role";
            if e.attributes.iter().any(is_name) {
                let why = "an empty element with a name is a picture that nothing shows";
                self.notes.without("element", tag, why, e.span);
            } else {
                self.notes.leave("element:decoration", e.span);
            }
            return Vec::new();
        }
        // A cell keeps its column.
        if blank(&items) && !matches!(tag, "td" | "th") {
            self.notes.leave("element:empty", e.span);
            return Vec::new();
        }
        vec![Item::Element(Element { items, ..e.clone() })]
    }
}

fn choice(test: &Expr, then: Vec<Item>, otherwise: Vec<Item>, span: Span) -> Option<Item> {
    (!blank(&then) || !blank(&otherwise)).then(|| Item::If {
        test: test.clone(),
        then,
        otherwise,
        span,
    })
}

fn each(of: &Expr, item: &str, items: Vec<Item>, span: Span) -> Option<Item> {
    (!blank(&items)).then(|| Item::Each {
        of: of.clone(),
        item: item.to_string(),
        items,
        span,
    })
}

/// Whether `e` reads the argument `children`.
fn reads_children(e: &Expr) -> bool {
    match e {
        Expr::Name(name) => name == "children",
        Expr::Number(_) | Expr::Text(_) | Expr::Bool(_) | Expr::Null => false,
        Expr::Not(e) | Expr::Negative(e) | Expr::Field(e, _) | Expr::Lambda(_, e) => {
            reads_children(e)
        }
        Expr::Binary(_, a, b) | Expr::Index(a, b) => reads_children(a) || reads_children(b),
        Expr::Call(_, items) | Expr::List(items) | Expr::Template(items) => {
            items.iter().any(reads_children)
        }
        Expr::Map(entries) => entries.iter().any(|(_, e)| reads_children(e)),
    }
}

/// How the component that draws `items` takes its children.
fn children(items: &[Item]) -> Children {
    let is_slot =
        |i: &Item| matches!(i, Item::Value { value: Expr::Name(n), .. } if n == "children");
    let read = |i: &Item| match i {
        Item::Value { value, .. } => !is_slot(i) && reads_children(value),
        Item::If { test, .. } => reads_children(test),
        Item::Each { of, .. } => reads_children(of),
        Item::Element(e) => e.attributes.iter().any(|a| reads_children(&a.value)),
        Item::Text { .. } => false,
    };
    let texts = [
        "caption",
        "dt",
        "figcaption",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "p",
        "pre",
        "summary",
        "th",
    ];
    let shown = |i: &Item| match i {
        Item::Element(e) if texts.contains(&e.tag.as_str()) || inline(&e.tag).is_some() => {
            any(&e.items, &is_slot)
        }
        _ => false,
    };
    if any(items, &read) {
        Children::Text
    } else if any(items, &shown) {
        Children::Inline
    } else if any(items, &is_slot) {
        Children::Block
    } else {
        Children::None
    }
}

/// Whether an input is a component file of UI 0.6.x.
pub(crate) fn is_old(inputs: &[File]) -> bool {
    inputs.iter().any(|f| old::is_old(&f.text))
}

/// Reads the component files of UI 0.6.x `inputs` into the units of
/// `package`; `model` has the functions that they call.
pub(crate) fn read(
    options: &BTreeMap<String, String>,
    inputs: &[File],
    model: Option<&Model>,
) -> ReaderAnswer {
    let mut answer = ReaderAnswer::new(Vec::new());
    let package = crate::package_of(options, &[LEAVE], &mut answer);
    let leave: BTreeSet<&str> = options
        .get(LEAVE)
        .iter()
        .flat_map(|names| names.split(','))
        .map(str::trim)
        .collect();
    let files = sources(inputs, &mut answer);
    let mut refused = !answer.diagnostics.is_empty();

    let (parts, notes) = parts(&files, &leave);
    let functions = Functions::of(model);
    // A pass finds what the next one writes: which components are called below
    // a test, and at which path an element with an ID stands.
    let mut known = Found::default();
    let (found, mut notes, written) = loop {
        let mut found = Found::default();
        let mut notes = notes.clone();
        let mut written = Vec::new();
        for part in parts.values() {
            let notes = notes.get_mut(part.path).expect("the notes of a file");
            written.push(screen::write(
                &parts, part, package, &functions, &known, &mut found, notes,
            ));
        }
        if found == known {
            break (found, notes, written);
        }
        known = found;
    };

    let mut left = BTreeSet::new();
    for of in notes.values_mut() {
        left.append(&mut of.left);
        answer.coverage.entries.append(&mut of.entries);
        for refusal in &of.refusals {
            refused = true;
            crate::refuse(&mut answer, of.path, refusal);
        }
    }
    for name in leave.difference(&left) {
        refused = true;
        answer.diagnostics.push(spec_protocol::Diagnostic::error(
            "jsx-invalid",
            format!("option: `{LEAVE}` names `{name}`, and no file has what it leaves out"),
            None,
        ));
    }

    // The calls resolve among the units of the package.
    let mut refs = resolve::References::default();
    for name in parts.keys().map(String::as_str).chain([FRAGMENT]) {
        let of = format!("{package}::{}", crate::lower_first(name));
        refs.calls.insert(name.to_string(), of);
    }
    let mut packages = BTreeSet::new();
    let mut views = String::new();
    let mut declared = Vec::new();
    let mut write = |path: &str, name: &str, component: &Component| {
        let syntax = SourceSyntax::Spec03;
        let unit = crate::Lower::new(path, name, package, refs.clone(), syntax);
        crate::give(
            &mut answer,
            package,
            path,
            unit.component(component),
            refused,
        );
    };
    for (part, written) in parts.values().zip(&written) {
        let Some(written) = written else { continue };
        packages.extend(written.packages.iter().map(String::as_str));
        views.push_str(&written.view);
        declared.extend(
            written
                .declared
                .iter()
                .map(|(n, s)| (n.clone(), part.path, *s)),
        );
        write(part.path, &part.name, &written.component);
    }
    if found.fragment
        && let Some(part) = parts.values().next()
    {
        write(part.path, FRAGMENT, &screen::fragment(part.span));
    }
    let Some(first) = parts.values().next().filter(|_| !refused) else {
        return answer;
    };
    // The functions that every view has stand at the first component.
    declared.extend(print::HELPERS.map(|name| {
        let node = format!("function:{package}::{name}");
        (node, first.path, first.span)
    }));
    packages.remove(package);
    let uses = match packages.into_iter().collect::<Vec<_>>().join(", ") {
        uses if uses.is_empty() => uses,
        uses => format!("\nuse {uses};\n"),
    };
    let text = format!(
        "systems 2\n\npackage {package};\n{uses}{}{views}",
        print::HELPER_TEXT
    );
    match spec_syntax::systems::format(VIEW, &text) {
        Ok(text) => {
            let provenance = declared.into_iter().map(|(node, file, span)| Provenance {
                unit: VIEW.to_string(),
                node,
                source: Location::range(file, span.start, span.end),
            });
            answer.provenance.extend(provenance);
            answer.units.push(File {
                path: VIEW.to_string(),
                text,
            });
        }
        Err(problems) => answer.diagnostics.extend(problems),
    }
    answer
}

fn sources<'a>(inputs: &'a [File], answer: &mut ReaderAnswer) -> BTreeMap<String, Source<'a>> {
    let mut files: BTreeMap<String, Source<'a>> = BTreeMap::new();
    for input in inputs {
        let path = input.path.as_str();
        let span = Span::new(0, input.text.len());
        let stem = path.rsplit('/').next().and_then(|n| n.strip_suffix(".jsx"));
        let mut problem = None;
        if !old::is_old(&input.text) {
            problem = Some("it is no component of UI 0.6.x and the others are: read them apart");
        }
        let name = stem.unwrap_or_default().to_string();
        if !crate::valid_stem(&name) || name == FRAGMENT {
            problem = Some("a component file is named [A-Z][A-Za-z0-9]*.jsx and not Fragment.jsx");
        } else if files.contains_key(&name) {
            problem = Some("another file has a component of its name");
        }
        let read = match problem {
            Some(why) => Err(Refusal {
                span,
                ..Refusal::new("file", Class::Invalid, why, 0, 0)
            }),
            None => old::read(&input.text),
        };
        match read {
            Ok(file) => {
                files.insert(name, Source { path, span, file });
            }
            Err(refusal) => crate::refuse(answer, path, &refusal),
        }
    }
    files
}

type AllNotes<'a> = BTreeMap<&'a str, Notes<'a>>;

/// The components that draw something, and the notes of every file.
fn parts<'a>(
    files: &'a BTreeMap<String, Source<'a>>,
    leave: &'a BTreeSet<&'a str>,
) -> (BTreeMap<String, Part<'a>>, AllNotes<'a>) {
    let mut empty = BTreeSet::new();
    loop {
        let mut parts = BTreeMap::new();
        let mut all = BTreeMap::new();
        let mut now = BTreeSet::new();
        for (name, source) in files
            .iter()
            .filter(|(name, _)| !leave.contains(name.as_str()))
        {
            let mut notes = Notes::new(source.path, leave);
            let items = Draw {
                files,
                empty: &empty,
                file: &source.file,
                notes: &mut notes,
            }
            .items(&source.file.items);
            for a in &source.file.arguments {
                if a.drawing && a.name != "children" {
                    let why = format!("`{}`, a drawing among the arguments", a.name);
                    notes.refuse("argument", why, source.span);
                }
            }
            all.insert(source.path, notes);
            if blank(&items) {
                now.insert(name.clone());
                continue;
            }
            let own = |i: &Item| match i {
                Item::Element(e) => e.attributes.iter().any(|a| {
                    a.name == "href" && matches!(&a.value, Expr::Text(to) if to.starts_with('#'))
                }),
                _ => false,
            };
            let part = Part {
                path: source.path,
                name: name.clone(),
                span: source.span,
                file: source.file.clone(),
                children: children(&items),
                anchored: any(&items, &own),
                items,
            };
            parts.insert(name.clone(), part);
        }
        if now == empty {
            return (parts, all);
        }
        empty = now;
    }
}
