//! Staging (records/console-design.md §2.3): the IR of a page compiled into
//! the staged tree that [`crate::html`] writes as the page's HTML and its
//! live program.
//!
//! A binding is live when its root is a Query scope, a form scope
//! (`Element.as`) or the item of a live repetition; every other binding is
//! resolved here. Calls are inlined with their arguments bound; every
//! repetition over a build-time list is expanded and every build-time Choose
//! resolved, also inside a live template. What stays live becomes a node of
//! the tree: a text or attribute with live parts, a Choose (`if`, and a
//! second `if` whose test is the negation for its else branch), a
//! repetition (`each`), a Query (`query`), a form scope with the action it
//! submits. Elements become the HTML their kind and control map to
//! (records/console-design.md §4.1, the 0.6.x mappings of
//! 2-web/entaxis-ui-document): this is the page's one mapping of elements to
//! HTML; nothing is laid out here (org adr-0040).
//!
//! The staged tree, as JSON:
//!
//! - node: `{"el": tag, "id"?: parts, "a"?: {attribute: parts},
//!   "b"?: {attribute: bool | expr}, "c"?: [node], "scope"?: var,
//!   "submit"?: action, "press"?: action, "local"?: var, "present"?: var,
//!   "add"?: var, "remove"?: {"of": var, "key": expr}, "messages"?:
//!   messages, "label"?: parts, "editor"?: editor}`,
//!   `{"t": parts}`,
//!   `{"if": expr, "c": [node]}`,
//!   `{"each": expr, "as": var, "key": expr, "pos"?: var, "c": [node]}`
//!   (`pos` is bound to an item's index from 0, the key of a repetition
//!   keyed by position),
//!   `{"seg": parts, "c": [node]}` (an item of an expanded repetition, a
//!   segment of the instance path), `{"query": use, "args": {field: expr},
//!   "as": var, "messages"?: messages, "c": [node]}`. `id` is the local ID;
//!   the page-unique ID is the instance path (entaxis-ui.md §5), which
//!   [`crate::html`] writes.
//! - messages (records/console-design.md D83): `{code: [text | {"ph":
//!   name}]}`, the IR's message of each case a control, a form or a Query
//!   meets, its placeholders filled by the runtime; a control's `label` is
//!   the text of its placeholder `label`.
//! - parts: a text, or a list of texts, `{"x": expr}` and
//!   `{"path": k, "s": suffix}` (the instance path of the k-th enclosing
//!   element with an ID, 0 the nearest).
//! - expr: `{"p": [var, field...]}`, `{"v": text | bool}`, `{"n": digits}`,
//!   `{"m": member}`, `{"none": true}`, `{"eq" | "ne" | "and" | "or": [a, b]}`,
//!   `{"not": e}`, `{"istrue": e}`.
//! - local state (records/console-design.md D77, D78): an entry control's
//!   element binds `local`, a record of the runtime's own whose field
//!   `present` tells whether an optional value is given and `items` lists
//!   the keys of a list's entries; the checkbox of an OptionalField binds
//!   `present` to set it, a list's Add button `add` (the local state) to
//!   append a new key, and an entry's Remove button `remove` (`{"of": var,
//!   "key": expr}`) to take its key out.
//! - editor (records/console-design.md D105 to D111): `{"markers"?: expr,
//!   "lines"?: expr, "file"?: expr, "tab"?: bool, "view"?: true}` on the
//!   element of a CodeEditor or a CodeView, the live lists of the markers it
//!   draws and of the lines of classed runs it shows, the file whose markers
//!   it draws, an editor's Tab key and a view's mark; its parts are elements
//!   and `<template>`s of the writer, marked `data-editor`, which the
//!   runtime clones and fills.
//! - initial (D112): an expression on the input of a TextField or the
//!   textarea of a CodeEditor, the text of the data its draft takes until
//!   the person edits it, beside the field's `messages` (`changed`) and
//!   `label`; its wrapper is marked `data-draft` and holds the note.
//! - action: `{"use": name, "args": {parameter: expr}, "exclusive": bool}`.
//! - use: `{"method", "path": [text | {"f": field}], "query"?: [[name,
//!   "text" | "nat" | "bool", expr | {"f": field}]], "body": [[member,
//!   "empty" | "record" | "value"]], "answer", "refresh"?, "after", "timeout"?}`.

use std::cell::Cell;
use std::collections::{BTreeMap, BTreeSet};
use std::rc::Rc;

use serde_json::{Map, Value as Json, json};
use spec_model::TypeRef;

use crate::Refusal;
use crate::answer::Answers;
use crate::expr::{self, Ast, PVal, from_truth};
use crate::messages;
use crate::model::{Ir, Obj};
use crate::routes::{self, FrontEnd, INVALID_ROUTE, Segment, held};
use crate::types;

/// Calls nest at most this deep; a component that calls itself is refused.
const MAX_DEPTH: usize = 64;

/// The controls whose children are the template of an entry: an option's
/// one entry, which the page shows while it holds a value, a list's
/// entries, one per item, and a map's, one per key and value
/// (records/console-design.md D77 to D79).
const ENTRIES: [&str; 3] = ["OptionalField", "ListField", "MapField"];

/// The type of the markers a CodeEditor draws (records/console-design.md
/// D105): a list of `ui::Marker` (`.model/editor.spec`), or of a record type
/// of the same fields.
const MARKERS: &str = "List<ui::Marker>";

/// The type of the lines a CodeView shows and a CodeEditor highlights
/// (records/console-design.md D111): a list of `ui::CodeLine`, or of a
/// record type of the same fields.
const LINES: &str = "List<ui::CodeLine>";

/// The bindings of a CodeEditor's or a CodeView's element (D105 to D112).
struct CodeRefs<'m> {
    markers: Option<&'m str>,
    lines: Option<&'m str>,
    file: Option<&'m str>,
    tab_indents: Option<&'m str>,
    view: bool,
}

/// The refusal of a default where no call binds it (D80): a parameter of an
/// action or of a query takes the value its caller sends.
const NO_DEFAULT: &str = "a default belongs to a Text parameter of a component, which a call \
                          that gives no argument binds to it";

/// The tag of a heading of level 1 to 6.
const HEADINGS: [&str; 6] = ["h1", "h2", "h3", "h4", "h5", "h6"];

/// The element kinds that hold runs, not children (`.model/ir.spec`).
const HOLDS_RUNS: [&str; 7] = [
    "Text",
    "Heading",
    "ListItem",
    "Quote",
    "HeaderCell",
    "Cell",
    "Caption",
];

/// The element kinds of a document's blocks (records/console-design.md D52
/// to D54), whose kind is their semantics: they take no role and no label.
const DOCUMENT: [&str; 9] = [
    "OrderedList",
    "UnorderedList",
    "ListItem",
    "Quote",
    "Table",
    "TableRow",
    "HeaderCell",
    "Cell",
    "Caption",
];

/// A compiled page: its nodes, the HTTP uses they name and the declared
/// types of those uses' answers ([`crate::answer`]).
pub(crate) struct Program {
    pub(crate) root: Vec<Json>,
    pub(crate) uses: BTreeMap<String, Json>,
    pub(crate) types: BTreeMap<String, Json>,
}

#[derive(Clone)]
enum Bound {
    Value(PVal),
    Live(Json),
}

/// A name in scope: what it is bound to and its declared type, when the
/// model gives one ([`crate::types`]).
struct Frame {
    name: String,
    bound: Bound,
    ty: Option<TypeRef>,
    parent: Env,
}

type Env = Option<Rc<Frame>>;

fn bind(env: &Env, name: &str, bound: Bound, ty: Option<TypeRef>) -> Env {
    Some(Rc::new(Frame {
        name: name.to_string(),
        bound,
        ty,
        parent: env.clone(),
    }))
}

fn frame<'e>(env: &'e Env, name: &str) -> Option<&'e Frame> {
    let mut at = env.as_ref();
    while let Some(frame) = at {
        if frame.name == name {
            return Some(frame);
        }
        at = frame.parent.as_ref();
    }
    None
}

fn lookup<'e>(env: &'e Env, name: &str) -> Option<&'e Bound> {
    frame(env, name).map(|f| &f.bound)
}

/// The content a call gives one slot, with the scope it was written in.
#[derive(Clone)]
struct Fill {
    scope: Scope,
    bodies: Vec<String>,
}

/// What a body sees by its names: the component's arguments and the items
/// and scopes around it, and the slot fills of the call.
#[derive(Clone)]
struct Scope {
    env: Env,
    component: String,
    declared: Rc<BTreeSet<String>>,
    slots: Rc<BTreeMap<String, Fill>>,
    depth: usize,
}

/// What an element's position gives it, through calls and slots: the
/// control it is directly inside of, whether it is live, the live
/// repetition keyed by position it is in, if any, and whether it is inside
/// a link or a button, which holds no link.
#[derive(Clone, Default)]
struct Place {
    parent: Option<Parent>,
    live: bool,
    by_position: Option<String>,
    interactive: bool,
}

#[derive(Clone)]
enum Parent {
    /// The tab set; `placed` tells whether its first tab is placed.
    Tabs(Rc<Cell<bool>>),
    /// The choice: whether an option is required.
    Choice { required: Json },
    /// An ordered or unordered list, which holds list items.
    List,
    /// A table, which holds its caption and its rows.
    Table,
    /// A row of a table, which holds header cells and cells.
    Row,
}

impl Parent {
    /// What a parent of a document's structure holds, when it holds
    /// elements of given kinds only: a list its list items, a table its
    /// caption and rows, a row its cells.
    fn holds(&self) -> Option<(&'static str, &'static [&'static str])> {
        match self {
            Parent::List => Some(("a list", &["ListItem"])),
            Parent::Table => Some(("a table", &["Caption", "TableRow"])),
            Parent::Row => Some(("a row", &["HeaderCell", "Cell"])),
            Parent::Tabs(_) | Parent::Choice { .. } => None,
        }
    }
}

/// The kinds a parent holds, as a refusal names them.
fn kinds_named(kinds: &[&str]) -> String {
    match kinds {
        [one] => format!("the kind {one}"),
        [rest @ .., last] => format!("the kinds {} and {last}", rest.join(", ")),
        [] => "no element".into(),
    }
}

impl Place {
    fn live(&self) -> Place {
        Place {
            live: true,
            ..self.clone()
        }
    }

    fn inside(&self, parent: Option<Parent>) -> Place {
        Place {
            parent,
            ..self.clone()
        }
    }
}

enum Staged {
    Const(PVal),
    Live(Json),
}

pub(crate) struct Compiler<'m, 'i> {
    ir: &'i Ir<'m>,
    /// The way up from the page's directory to the site's root directory:
    /// `""`, or `../` once per directory (records/console-design.md D58).
    root: String,
    /// The paths of the front end ui-web writes, which no call takes.
    front: &'i FrontEnd,
    vars: usize,
    uses: BTreeMap<String, Json>,
    /// For each use, its route's instance and the segments of its path.
    paths: BTreeMap<String, (String, Vec<Segment>)>,
    use_names: BTreeMap<String, String>,
    answers: Answers,
}

impl<'m, 'i> Compiler<'m, 'i> {
    /// A compiler of a page whose file lies `root` below the site's root
    /// directory, beside the files `front` of the front end.
    pub(crate) fn new(ir: &'i Ir<'m>, root: &str, front: &'i FrontEnd) -> Self {
        Compiler {
            ir,
            root: root.to_string(),
            front,
            vars: 0,
            uses: BTreeMap::new(),
            paths: BTreeMap::new(),
            use_names: BTreeMap::new(),
            answers: Answers::default(),
        }
    }

    /// The program of the page `page`: its entry's parameters bound to the
    /// page's arguments, plain values known when the page is built, and a
    /// parameter of type `ui::Service` to the value `service` gives.
    pub(crate) fn page(
        mut self,
        page: &Obj<'m, 'i>,
        service: &mut dyn FnMut() -> Result<PVal, Refusal>,
    ) -> Result<Program, Refusal> {
        let ir = self.ir;
        let entry = ir.obj(page.req_reference("entry")?, "ui::Component")?;
        let symbol = entry.req_text("symbol")?;
        let mut given: BTreeMap<&str, Obj<'m, 'i>> = BTreeMap::new();
        for arg in page.references("arguments")? {
            let arg = ir.obj(arg, "ui::Argument")?;
            let name = arg.req_text("parameter")?;
            if given.contains_key(name) {
                return Err(page.invalid(format!("argument `{name}` is given twice")));
            }
            given.insert(name, arg);
        }
        let mut parameters = BTreeMap::new();
        let mut defaults = BTreeMap::new();
        for p in entry.references("parameters")? {
            let p = ir.obj(p, "ui::Parameter")?;
            let name = p.req_text("name")?;
            if parameters.insert(name, p.req_text("valueType")?).is_some() {
                return Err(entry.invalid(format!("it declares the parameter `{name}` twice")));
            }
            if let Some(d) = parameter_default(&p)? {
                defaults.insert(name, d);
            }
        }
        for (name, arg) in &given {
            if !parameters.contains_key(name) {
                return Err(arg.invalid(format!(
                    "argument `{name}` of the page `{}`: its entry {symbol} declares no parameter \
                     `{name}`",
                    page.name()
                )));
            }
        }
        let mut env: Env = None;
        for (name, ty) in parameters {
            let value = if ty == "ui::Service" {
                if let Some(arg) = given.get(name) {
                    return Err(arg.invalid(format!(
                        "argument `{name}` of the page `{}`: the parameter `{name}` of type \
                         ui::Service takes the service view of the model, no argument",
                        page.name()
                    )));
                }
                service()?
            } else {
                match (given.get(name), defaults.get(name)) {
                    (Some(arg), _) => self.entry_value(page, arg, name, ty)?,
                    // A Text parameter without an argument takes its
                    // default (D80).
                    (None, Some(d)) => PVal::text(*d),
                    (None, None) => {
                        return Err(page.invalid(format!(
                            "no argument for the parameter `{name}` of type {ty} of its entry \
                             {symbol}"
                        )));
                    }
                }
            };
            env = bind(&env, name, Bound::Value(value), types::parse(ty));
        }
        let scope = Scope {
            env,
            component: symbol.to_string(),
            declared: Rc::new(self.declared_slots(&entry)?),
            slots: Rc::new(BTreeMap::new()),
            depth: 0,
        };
        let root = self.body(entry.req_reference("body")?, &scope, &Place::default())?;
        Ok(Program {
            root,
            uses: self.uses,
            types: self.answers.types,
        })
    }

    /// The value the page's argument `arg` gives the entry's parameter
    /// `name` of type `ty`: a literal text, or a binding of a constant; a
    /// value of another type is refused by name.
    fn entry_value(
        &mut self,
        page: &Obj<'m, 'i>,
        arg: &Obj<'m, 'i>,
        name: &str,
        ty: &str,
    ) -> Result<PVal, Refusal> {
        let at = || format!("argument `{name}` of the page `{}`", page.name());
        if !matches!(ty, "Text" | "Natural" | "Bool") {
            return Err(arg.unsupported(format!(
                "{}: the parameter `{name}` of type {ty}: an entry's parameter takes a plain \
                 value (Text, Natural, Bool) from the page's arguments, or the service view for a \
                 ui::Service",
                at()
            )));
        }
        let constant = Scope {
            env: None,
            component: format!("the arguments of the page `{}`", page.name()),
            declared: Rc::new(BTreeSet::new()),
            slots: Rc::new(BTreeMap::new()),
            depth: 0,
        };
        let value = match self.argument(arg, &constant)? {
            Staged::Const(v) => v,
            Staged::Live(_) => {
                return Err(arg.invalid(format!("{}: a live value", at())));
            }
        };
        let fits = matches!(
            (ty, &value),
            ("Text", PVal::Text(_)) | ("Natural", PVal::Nat(_)) | ("Bool", PVal::Bool(_))
        );
        if !fits {
            return Err(arg.invalid(format!(
                "{}: {} is no {ty}, the type of the parameter `{name}`",
                at(),
                described(&value)
            )));
        }
        Ok(value)
    }

    fn fresh(&mut self) -> String {
        self.vars += 1;
        format!("v{}", self.vars)
    }

    fn declared_slots(&self, component: &Obj<'m, 'i>) -> Result<BTreeSet<String>, Refusal> {
        let mut out = BTreeSet::new();
        for s in component.references("slots")? {
            let s = self.ir.obj(s, "ui::SlotDecl")?;
            out.insert(s.req_text("name")?.to_string());
        }
        Ok(out)
    }

    fn body(&mut self, name: &str, scope: &Scope, place: &Place) -> Result<Vec<Json>, Refusal> {
        let ir = self.ir;
        let body = ir.obj(name, "ui::Body")?;
        let form = body.req_member("form")?;
        let field = match form {
            "Element" => "element",
            "Call" => "call",
            "TextRuns" => "runs",
            "Choose" => "choose",
            "Repeat" => "repeat",
            "SlotRef" => "slot",
            "Query" => "query",
            other => return Err(body.unsupported(format!("the body form {other}"))),
        };
        for other in [
            "element", "call", "runs", "choose", "repeat", "slot", "query",
        ] {
            if other != field && body.has(other) {
                return Err(body.invalid(format!("a body of form {form} holds `{other}`")));
            }
        }
        let record = body.req_reference(field)?;
        match form {
            "Element" => self.element(&ir.obj(record, "ui::Element")?, scope, place),
            "Call" => self.call(&ir.obj(record, "ui::Call")?, scope, place),
            "TextRuns" => {
                if let Some((what, kinds)) = place.parent.as_ref().and_then(Parent::holds) {
                    return Err(body.invalid(format!(
                        "text runs in {what}, which holds elements of {}",
                        kinds_named(kinds)
                    )));
                }
                // Bare text runs stay one node: their text, or a `span` of
                // their text and its inline forms (D55).
                let mut nodes = self.inline(record, scope, !place.interactive)?;
                Ok(match nodes.len() {
                    0 => vec![json!({ "t": "" })],
                    1 if nodes[0].get("t").is_some() => vec![nodes.remove(0)],
                    _ => vec![json!({ "el": "span", "c": nodes })],
                })
            }
            "Choose" => self.choose(&ir.obj(record, "ui::Choose")?, scope, place),
            "Repeat" => self.repeat(&ir.obj(record, "ui::Repeat")?, scope, place),
            "SlotRef" => self.slot(&ir.obj(record, "ui::SlotRef")?, scope, place),
            _ => self.query(&ir.obj(record, "ui::Query")?, scope, place),
        }
    }

    fn bodies(
        &mut self,
        names: &[&str],
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let mut out = Vec::new();
        for name in names {
            out.extend(self.body(name, scope, place)?);
        }
        Ok(out)
    }

    // ---- Bindings ----------------------------------------------------------

    fn stage(&mut self, binding: &str, scope: &Scope) -> Result<Staged, Refusal> {
        let b = self.ir.obj(binding, "ui::Binding")?;
        let text = b.req_text("expression")?;
        let deps = b.texts("dependencies")?;
        let ast = expr::parse(text, &deps).map_err(|e| b.unsupported(e))?;
        resolve(&ast, scope).map_err(|e| b.invalid(format!("`{text}`: {e}")))
    }

    /// A binding as an expression of the program.
    fn expression(&mut self, binding: &str, scope: &Scope) -> Result<Json, Refusal> {
        match self.stage(binding, scope)? {
            Staged::Live(e) => Ok(e),
            Staged::Const(v) => literal(&v).ok_or_else(|| {
                self.ir
                    .obj(binding, "ui::Binding")
                    .map(|b| b.unsupported("a build-time list or record as a value of the page"))
                    .unwrap_or_else(|e| e)
            }),
        }
    }

    /// A Boolean binding: a constant, or an expression that is true only
    /// when the value is.
    fn truth(&mut self, binding: &str, scope: &Scope, owner: &Obj) -> Result<Json, Refusal> {
        match self.stage(binding, scope)? {
            Staged::Const(PVal::Bool(b)) => Ok(json!(b)),
            Staged::Const(v) => Err(owner.invalid(format!("{v:?} where a Boolean is expected"))),
            Staged::Live(e) => Ok(json!({ "istrue": e })),
        }
    }

    /// The level of a heading (`ui::Semantics.level`): a Natural from 1 to 6
    /// known when the page is built.
    fn level(&mut self, binding: &str, scope: &Scope, owner: &Obj) -> Result<usize, Refusal> {
        match self.stage(binding, scope)? {
            Staged::Const(PVal::Nat(n @ 1..=6)) => Ok(n as usize),
            Staged::Const(v) => Err(owner.invalid(format!(
                "the level {}: a heading's level is a Natural from 1 to 6",
                described(&v)
            ))),
            Staged::Live(_) => Err(owner.unsupported(
                "a heading level known only at run time: the level is the heading's tag, written \
                 when the page is built",
            )),
        }
    }

    /// The language of a code block (`ui::Element.language`), known when the
    /// page is built and safe in a class: `^[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}$`
    /// (rule codeLanguage, records/console-design.md D57).
    fn language(&mut self, runs: &str, scope: &Scope, owner: &Obj) -> Result<String, Refusal> {
        match self.runs(runs, scope)? {
            Json::String(text) if code_language(&text) => Ok(text),
            Json::String(text) => Err(owner.invalid(format!(
                "the language `{text}`: a code block's language is \
                 ^[A-Za-z0-9][A-Za-z0-9_+#.-]{{0,31}}$ (rule codeLanguage), a name safe in a class"
            ))),
            _ => Err(owner.unsupported(
                "a code block's language known only at run time: its class is written when the \
                 page is built",
            )),
        }
    }

    /// The binding of a CodeEditor or a CodeView `el` (records/console-design.md
    /// D105 to D111), `what` naming it: `markers`, the live list of the markers
    /// it draws, and `lines`, the live list of its lines of classed runs, each a
    /// field path whose declared type fits `List<ui::Marker>` and
    /// `List<ui::CodeLine>`, or absent (an Option parameter left out, D110);
    /// `file`, the file whose markers it draws, a Text known when the page is
    /// built or live; `tab`, whether the Tab key inserts indentation, a Bool
    /// known when the page is built (false without `tabIndents`: Tab moves the
    /// focus), an editor's; `view`, a CodeView's, which shows its lines and
    /// holds no draft.
    fn editor(
        &mut self,
        el: &Obj<'m, 'i>,
        parts: &CodeRefs<'m>,
        what: &str,
        scope: &Scope,
    ) -> Result<Json, Refusal> {
        let mut editor = Map::new();
        for (key, binding, ty, kind) in [
            ("markers", parts.markers, MARKERS, "markers"),
            ("lines", parts.lines, LINES, "lines"),
        ] {
            if let Some(b) = binding
                && let Some(e) = self.live_list(el, b, ty, kind, what, scope)?
            {
                editor.insert(key.into(), e);
            }
        }
        if let Some(b) = parts.file {
            match self.stage(b, scope)? {
                Staged::Live(e) => {
                    editor.insert("file".into(), e);
                }
                Staged::Const(PVal::Text(t)) => {
                    editor.insert("file".into(), json!({ "v": t }));
                }
                Staged::Const(PVal::Absent) => {}
                Staged::Const(v) => {
                    return Err(el.invalid(format!(
                        "the file of {what} is {}; a file is named by a Text",
                        described(&v)
                    )));
                }
            }
        }
        let tab = match parts.tab_indents {
            Some(t) => match self.truth(t, scope, el)? {
                Json::Bool(b) => b,
                _ => {
                    return Err(el.unsupported(
                        "the Tab key's indentation of a CodeEditor known only at run time: the \
                         author chooses it when the page is built (`tabIndents={true}`)",
                    ));
                }
            },
            None => false,
        };
        if parts.view {
            editor.insert("view".into(), json!(true));
        } else {
            editor.insert("tab".into(), json!(tab));
        }
        Ok(Json::Object(editor))
    }

    /// The live list a binding `b` of a CodeEditor or a CodeView gives (its
    /// `markers` or its `lines`, `kind`): a field path whose declared type
    /// fits `ty`, live, or absent (none); a list known when the page is built
    /// is unsupported, as its items come from the data (D105, D111).
    fn live_list(
        &mut self,
        el: &Obj<'m, 'i>,
        b: &'m str,
        ty: &str,
        kind: &str,
        what: &str,
        scope: &Scope,
    ) -> Result<Option<Json>, Refusal> {
        let text = self.ir.obj(b, "ui::Binding")?.req_text("expression")?;
        let expected = types::parse(ty).expect("the type of a code list");
        let refuse = |why: String| {
            el.invalid(format!(
                "the {kind} `{text}` of {what}: {why}; {what} takes a {ty}"
            ))
        };
        let Some(given) = self.binding_type(b, scope)? else {
            return Err(refuse("a field path of no type the model declares".into()));
        };
        types::fits(self.ir, types::unwrap_option(&given), &expected).map_err(refuse)?;
        match self.stage(b, scope)? {
            Staged::Live(e) => Ok(Some(e)),
            Staged::Const(PVal::Absent) => Ok(None),
            Staged::Const(_) => Err(el.unsupported(format!(
                "the {kind} `{text}` of {what} known when the page is built: they come from the \
                 data, a field of a Query's answer"
            ))),
        }
    }

    /// The first text a TextField's or a CodeEditor's draft takes from the data
    /// (`initial`, D112): an expression of the program, a text known when the
    /// page is built as a constant, or none for an absent one.
    fn initial(
        &mut self,
        el: &Obj<'m, 'i>,
        b: &'m str,
        what: &str,
        scope: &Scope,
    ) -> Result<Option<Json>, Refusal> {
        match self.stage(b, scope)? {
            Staged::Live(e) => Ok(Some(e)),
            Staged::Const(PVal::Text(t)) => Ok(Some(json!({ "v": t }))),
            Staged::Const(PVal::Absent) => Ok(None),
            Staged::Const(v) => Err(el.invalid(format!(
                "the first text of {what} is {}; a draft's first text is a Text",
                described(&v)
            ))),
        }
    }

    /// The value of an argument: its literal text, its binding, or the text
    /// of its message filled when the page is built (D83).
    fn argument(&mut self, arg: &Obj<'m, 'i>, scope: &Scope) -> Result<Staged, Refusal> {
        match arg.req_member("form")? {
            "Literal" => Ok(Staged::Const(PVal::text(arg.req_text("literal")?))),
            "Binding" => self.stage(arg.req_reference("value")?, scope),
            "Message" => Ok(Staged::Const(PVal::Text(
                self.message(arg.req_reference("message")?, scope)?,
            ))),
            other => Err(arg.unsupported(format!("the argument form {other}"))),
        }
    }

    /// The text of the `ui::Message` `name` filled when the page is built
    /// (records/console-design.md D83): its `key` names a Text in scope, a
    /// parameter whose value is its default or a caller's argument, and
    /// each argument gives the placeholder of its name a value known then.
    fn message(&mut self, name: &str, scope: &Scope) -> Result<String, Refusal> {
        let ir = self.ir;
        let m = ir.obj(name, "ui::Message")?;
        let key = m.req_text("key")?;
        let text = match lookup(&scope.env, key) {
            Some(Bound::Value(PVal::Text(t))) => t.clone(),
            Some(Bound::Value(v)) => {
                return Err(m.invalid(format!(
                    "the message `{key}` is {}; a message's text is a Text",
                    described(v)
                )));
            }
            Some(Bound::Live(_)) => {
                return Err(m.unsupported(format!(
                    "the message `{key}` known only at run time: a message given to a call is \
                     filled when the page is built"
                )));
            }
            None => {
                return Err(m.invalid(format!(
                    "no Text `{key}` in scope of {} holds the message",
                    scope.component
                )));
            }
        };
        let mut values = BTreeMap::new();
        for a in m.references("arguments")? {
            let a = ir.obj(a, "ui::Argument")?;
            let placeholder = a.req_text("parameter")?;
            let value = match self.argument(&a, scope)? {
                Staged::Const(v) => v.shown().ok_or_else(|| {
                    a.invalid(format!(
                        "the placeholder `{{{placeholder}}}` of the message `{key}`: a list or a \
                         record has no text"
                    ))
                })?,
                Staged::Live(_) => {
                    return Err(a.unsupported(format!(
                        "the placeholder `{{{placeholder}}}` of the message `{key}` known only at \
                         run time: a message given to a call is filled when the page is built"
                    )));
                }
            };
            if values.insert(placeholder, value).is_some() {
                return Err(a.invalid(format!(
                    "the placeholder `{{{placeholder}}}` of the message `{key}` is given twice"
                )));
            }
        }
        messages::fill(&text, &values)
            .map_err(|why| m.invalid(format!("the message `{key}`: {why}")))
    }

    /// The parts of the messages `refs` (`ui::MessageText`), by code, as the
    /// runtime fills them (D83): each text known when the page is built,
    /// each code one of `codes`, each placeholder one its code gives. `what`
    /// names their owner in a refusal.
    fn message_texts(
        &mut self,
        refs: &[&'m str],
        scope: &Scope,
        codes: &[messages::Code],
        what: &str,
    ) -> Result<Map<String, Json>, Refusal> {
        let ir = self.ir;
        let mut out = Map::new();
        for r in refs {
            let m = ir.obj(r, "ui::MessageText")?;
            let code = m.req_text("code")?;
            let Some((_, given)) = codes.iter().find(|(c, _)| *c == code) else {
                return Err(m.invalid(format!(
                    "the message `{code}`: {what} meets the cases {}",
                    messages::listed(codes)
                )));
            };
            let text = match self.runs(m.req_reference("text")?, scope)? {
                Json::String(text) => text,
                _ => {
                    return Err(m.unsupported(format!(
                        "the message `{code}` of {what} known only at run time: the runtime fills \
                         a text the page holds"
                    )));
                }
            };
            let parts = messages::parts_json(&text, given)
                .map_err(|why| m.invalid(format!("the message `{code}` of {what}: {why}")))?;
            if out.insert(code.to_string(), parts).is_some() {
                return Err(m.invalid(format!("the message `{code}` of {what} is given twice")));
            }
        }
        Ok(out)
    }

    /// Refuses `owner` unless `texts` holds a message of each of `codes`
    /// (D83): the runtime shows the IR's text of every case it meets, and
    /// the writer has none of its own.
    fn require_messages(
        owner: &Obj,
        texts: &Map<String, Json>,
        codes: &[messages::Code],
        what: &str,
    ) -> Result<(), Refusal> {
        let missing: Vec<&messages::Code> = codes
            .iter()
            .filter(|(c, _)| !texts.contains_key(*c))
            .collect();
        match missing.first() {
            None => Ok(()),
            Some((code, _)) => Err(owner.invalid(format!(
                "{what} needs the IR's message of each case it meets, and names none for \
                 `{code}` (`{code}Message`)"
            ))),
        }
    }

    fn argument_expression(&mut self, arg: &Obj<'m, 'i>, scope: &Scope) -> Result<Json, Refusal> {
        match self.argument(arg, scope)? {
            Staged::Live(e) => Ok(e),
            Staged::Const(v) => literal(&v).ok_or_else(|| {
                arg.unsupported("a build-time list or record as a value of the page")
            }),
        }
    }

    // ---- Text --------------------------------------------------------------

    /// The parts of a TextRuns that is plain text: an attribute's value, an
    /// accessible name, a variant, an href, a form key or a value.
    fn runs(&mut self, name: &str, scope: &Scope) -> Result<Json, Refusal> {
        let mut parts = Vec::new();
        self.run_parts(name, scope, &mut parts)?;
        Ok(parts_json(parts))
    }

    fn run_parts(&mut self, name: &str, scope: &Scope, out: &mut Vec<Json>) -> Result<(), Refusal> {
        let ir = self.ir;
        let runs = ir.obj(name, "ui::TextRuns")?;
        for run in runs.references("runs")? {
            let run = ir.obj(run, "ui::Run")?;
            if let Some(form) = run.member("inline")?.filter(|f| *f != "Plain") {
                return Err(run.unsupported(format!(
                    "the inline form {form} in a text that is plain: an attribute's value, an \
                     accessible name, a variant, an href, a form key or a value"
                )));
            }
            if run.has("destination") {
                return Err(run.invalid("a destination belongs to a run of the inline form Link"));
            }
            if run.req_member("form")? == "SlotRef" {
                if let Some((fill, bodies)) = self.inline_fill(&run, scope)? {
                    for runs in bodies {
                        self.run_parts(runs, &fill, out)?;
                    }
                }
            } else {
                out.push(self.run_part(&run, scope)?);
            }
        }
        Ok(())
    }

    /// The text of a run of form Literal or Binding as a part.
    fn run_part(&mut self, run: &Obj<'m, 'i>, scope: &Scope) -> Result<Json, Refusal> {
        match run.req_member("form")? {
            "Literal" => Ok(json!(run.req_text("literal")?)),
            "Binding" => match self.stage(run.req_reference("binding")?, scope)? {
                Staged::Const(v) => {
                    Ok(json!(v.shown().ok_or_else(|| {
                        run.invalid("a list or a record has no text")
                    })?))
                }
                Staged::Live(e) => Ok(json!({ "x": e })),
            },
            // A message filled when the page is built (D83).
            "Message" => Ok(json!(self.message(run.req_reference("message")?, scope)?)),
            other => Err(run.unsupported(format!("the run form {other}"))),
        }
    }

    /// The TextRuns of the inline slot a run of form SlotRef shows, with the
    /// scope they were written in; none when the call leaves the slot empty.
    fn inline_fill(
        &self,
        run: &Obj<'m, 'i>,
        scope: &Scope,
    ) -> Result<Option<(Scope, Vec<&'m str>)>, Refusal> {
        let ir = self.ir;
        let slot = ir.obj(run.req_reference("slot")?, "ui::SlotRef")?;
        let slot_name = slot.req_text("name")?;
        let Some(fill) = self.fill(&slot, slot_name, scope)? else {
            return Ok(None);
        };
        let mut runs = Vec::new();
        for body in &fill.bodies {
            let body = ir.obj(body, "ui::Body")?;
            if body.req_member("form")? != "TextRuns" {
                return Err(body.invalid(format!(
                    "the inline slot `{slot_name}` of {} takes text runs",
                    scope.component
                )));
            }
            runs.push(body.req_reference("runs")?);
        }
        Ok(Some((fill.scope, runs)))
    }

    /// The content of a TextRuns as staged nodes (records/console-design.md
    /// D55): plain runs as text, a run of an inline form as its element
    /// around its text, `em`, `strong`, `code`, or `a` to its destination.
    /// `links` is false inside a link or a button, which holds no link. A
    /// literal is text whatever characters it holds: nothing is read as
    /// markup.
    fn inline(&mut self, name: &str, scope: &Scope, links: bool) -> Result<Vec<Json>, Refusal> {
        let mut out = Vec::new();
        self.inline_into(name, scope, links, &mut out)?;
        Ok(merge_texts(out))
    }

    fn inline_into(
        &mut self,
        name: &str,
        scope: &Scope,
        links: bool,
        out: &mut Vec<Json>,
    ) -> Result<(), Refusal> {
        let ir = self.ir;
        let runs = ir.obj(name, "ui::TextRuns")?;
        for run in runs.references("runs")? {
            let run = ir.obj(run, "ui::Run")?;
            let tag = match run.member("inline")?.unwrap_or("Plain") {
                "Plain" => None,
                "Emphasis" => Some("em"),
                "Strong" => Some("strong"),
                "Code" => Some("code"),
                "Link" => Some("a"),
                other => return Err(run.unsupported(format!("the inline form {other}"))),
            };
            if run.has("destination") && tag != Some("a") {
                return Err(run.invalid("a destination belongs to a run of the inline form Link"));
            }
            if tag == Some("a") && !links {
                return Err(run.invalid(
                    "a link inside a link or a button: an interactive element holds no other",
                ));
            }
            let mut content = Vec::new();
            if run.req_member("form")? == "SlotRef" {
                if let Some((fill, bodies)) = self.inline_fill(&run, scope)? {
                    for runs in bodies {
                        self.inline_into(runs, &fill, links && tag != Some("a"), &mut content)?;
                    }
                }
            } else {
                content.push(json!({ "t": self.run_part(&run, scope)? }));
            }
            let Some(tag) = tag else {
                out.extend(content);
                continue;
            };
            let mut el = El::new(tag, None);
            if tag == "a" {
                let d = run.reference("destination")?.ok_or_else(|| {
                    run.invalid("a run of the inline form Link needs a destination")
                })?;
                self.link(&ir.obj(d, "ui::Destination")?, scope, &mut el)?;
            }
            el.kids = merge_texts(content);
            out.push(el.json());
        }
        Ok(())
    }

    /// The `href` of a link to the destination `d`, on the element `a`: a
    /// document of the site or an anchor of the page (rule localPageLink),
    /// or an external address, an absolute http or https URL (rule
    /// externalLink, records/console-design.md D56), which opens with
    /// `rel="noopener"` and no target. A known href that breaks its rule is
    /// refused by name; a live one the runtime holds to it (`ext` marks a
    /// live external address).
    fn link(&mut self, d: &Obj<'m, 'i>, scope: &Scope, a: &mut El) -> Result<(), Refusal> {
        if d.has("route") {
            return Err(d.unsupported(
                "a route destination: the page has no route table; link with `href`",
            ));
        }
        let (href, external) = match (d.reference("href")?, d.reference("external")?) {
            (Some(href), None) => (href, false),
            (None, Some(address)) => (address, true),
            (Some(_), Some(_)) => {
                return Err(d.invalid("a destination with both an href and an external address"));
            }
            (None, None) => {
                return Err(
                    d.invalid("a destination without an href, an external address or a route")
                );
            }
        };
        let href = self.runs(href, scope)?;
        match &href {
            Json::String(text) if external && !external_link(text) => {
                return Err(d.invalid(format!(
                    "the external address `{text}`: an external address is an absolute http or \
                     https URL (rule externalLink)"
                )));
            }
            Json::String(text) if !external && !local_link(text) => {
                return Err(d.invalid(format!(
                    "the href `{text}`: a destination's href is a document of the site or an \
                     anchor of the page (rule localPageLink); an address outside the site is an \
                     external destination, an absolute http or https URL"
                )));
            }
            Json::String(_) => {}
            _ if external => {
                a.extra.insert("ext".into(), json!(true));
            }
            _ => {}
        }
        // A known document of the site is written from the page's directory
        // (D58); a live one the runtime writes so, from the program's `root`.
        let href = match href {
            Json::String(text) if !external => json!(from_root(&self.root, &text)),
            other => other,
        };
        a.attr("href", href);
        if external {
            a.attr("rel", json!("noopener"));
        }
        Ok(())
    }

    // ---- Calls and slots ---------------------------------------------------

    fn call(
        &mut self,
        call: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let ir = self.ir;
        let component = ir.obj(call.req_reference("component")?, "ui::Component")?;
        let symbol = component.req_text("symbol")?;
        if scope.depth >= MAX_DEPTH {
            return Err(call.invalid(format!(
                "calls of {symbol} nest deeper than {MAX_DEPTH}: a component calls itself"
            )));
        }
        let mut parameters = BTreeMap::new();
        let mut defaults = Vec::new();
        for p in component.references("parameters")? {
            let p = ir.obj(p, "ui::Parameter")?;
            let name = p.req_text("name")?;
            parameters.insert(name, p.req_text("valueType")?);
            if let Some(d) = parameter_default(&p)? {
                defaults.push((name, d));
            }
        }
        let mut env: Env = None;
        let mut given = BTreeSet::new();
        for arg in call.references("arguments")? {
            let arg = ir.obj(arg, "ui::Argument")?;
            let name = arg.req_text("parameter")?;
            let Some(ty) = parameters.get(name) else {
                return Err(call.invalid(format!(
                    "argument `{name}`: {symbol} declares no parameter `{name}`"
                )));
            };
            if !given.insert(name) {
                return Err(call.invalid(format!("argument `{name}` is given twice")));
            }
            // A list given for a parameter of a list type is of a type the
            // model declares, whose items have the fields of the parameter's
            // items (D105): a CodeEditor's markers.
            let declared = types::parse(ty);
            if let Some(wanted) = declared.as_ref().map(types::unwrap_option).filter(
                |t| matches!(t, TypeRef::Named { name, .. } if name == "List" || name == "Set"),
            ) {
                let given = match arg.req_member("form")? {
                    "Binding" => self.binding_type(arg.req_reference("value")?, scope)?,
                    _ => None,
                };
                let Some(given) = given else {
                    return Err(call.invalid(format!(
                        "argument `{name}` of {symbol}: a value of no type the model declares, \
                         for a parameter of type {ty}"
                    )));
                };
                types::fits(ir, types::unwrap_option(&given), wanted)
                    .map_err(|why| call.invalid(format!("argument `{name}` of {symbol}: {why}")))?;
            }
            let bound = match self.argument(&arg, scope)? {
                Staged::Const(v) => Bound::Value(v),
                Staged::Live(e) => Bound::Live(e),
            };
            env = bind(&env, name, bound, declared);
        }
        // A parameter of an Option type the call gives no argument is absent
        // (D110).
        for (name, ty) in &parameters {
            if !given.contains(name) && ty.starts_with("Option<") {
                env = bind(&env, name, Bound::Value(PVal::Absent), types::parse(ty));
            }
        }
        // A Text parameter the call gives no argument binds its default
        // (D80), the text its component declares.
        for (name, d) in defaults {
            if !given.contains(name) {
                env = bind(
                    &env,
                    name,
                    Bound::Value(PVal::text(d)),
                    types::parse("Text"),
                );
            }
        }
        let declared = self.declared_slots(&component)?;
        let mut slots = BTreeMap::new();
        for fill in call.references("slots")? {
            let fill = ir.obj(fill, "ui::SlotFill")?;
            let name = fill.req_text("slot")?;
            if !declared.contains(name) {
                return Err(
                    call.invalid(format!("slot `{name}`: {symbol} declares no slot `{name}`"))
                );
            }
            let bodies = fill
                .references("content")?
                .into_iter()
                .map(String::from)
                .collect();
            if slots
                .insert(
                    name.to_string(),
                    Fill {
                        scope: scope.clone(),
                        bodies,
                    },
                )
                .is_some()
            {
                return Err(call.invalid(format!("slot `{name}` is filled twice")));
            }
        }
        let callee = Scope {
            env,
            component: symbol.to_string(),
            declared: Rc::new(declared),
            slots: Rc::new(slots),
            depth: scope.depth + 1,
        };
        let mut nodes = self.body(component.req_reference("body")?, &callee, place)?;
        if let Some(key) = call.reference("key")? {
            let seg = self.segment(key, scope, call)?;
            nodes = vec![json!({ "seg": seg, "c": nodes })];
        }
        let id = call.text("id")?.unwrap_or("");
        if !id.is_empty() {
            nodes = vec![json!({ "seg": id, "c": nodes })];
        }
        Ok(nodes)
    }

    /// A path segment: the text of a key binding.
    fn segment(&mut self, key: &str, scope: &Scope, owner: &Obj) -> Result<Json, Refusal> {
        match self.stage(key, scope)? {
            Staged::Const(v) => {
                Ok(json!(v.shown().ok_or_else(|| {
                    owner.invalid("a key that is a list or a record")
                })?))
            }
            Staged::Live(e) => Ok(json!([{ "x": e }])),
        }
    }

    /// The fill of the slot `name` of the current call; none when the call
    /// leaves a declared slot empty.
    fn fill(&self, at: &Obj, name: &str, scope: &Scope) -> Result<Option<Fill>, Refusal> {
        if !scope.declared.contains(name) {
            return Err(at.invalid(format!("{} declares no slot `{name}`", scope.component)));
        }
        Ok(scope.slots.get(name).cloned())
    }

    fn slot(
        &mut self,
        slot: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let name = slot.req_text("name")?;
        let Some(fill) = self.fill(slot, name, scope)? else {
            return Ok(Vec::new());
        };
        let bodies: Vec<&str> = fill.bodies.iter().map(String::as_str).collect();
        self.bodies(&bodies, &fill.scope, place)
    }

    // ---- Choose, Repeat, Query ---------------------------------------------

    fn choose(
        &mut self,
        choose: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let then_body = choose.req_reference("thenBody")?;
        let else_body = choose.reference("elseBody")?;
        match self.stage(choose.req_reference("predicate")?, scope)? {
            Staged::Const(v) => {
                if v.truth() == Some(true) {
                    self.body(then_body, scope, place)
                } else if let Some(e) = else_body {
                    self.body(e, scope, place)
                } else {
                    Ok(Vec::new())
                }
            }
            Staged::Live(test) => {
                let live = place.live();
                let then_nodes = self.body(then_body, scope, &live)?;
                let else_nodes = match else_body {
                    Some(e) => self.body(e, scope, &live)?,
                    None => Vec::new(),
                };
                // The else branch shows whenever the test is not true
                // (false or unknown), as a Choose takes its then branch
                // only on true.
                let mut out = Vec::new();
                if !then_nodes.is_empty() {
                    out.push(json!({ "if": test, "c": then_nodes }));
                }
                if !else_nodes.is_empty() {
                    out.push(json!({ "if": { "not": { "istrue": test } }, "c": else_nodes }));
                }
                Ok(out)
            }
        }
    }

    /// A repetition keyed by a declared identity of its items or by their
    /// position (`.model/ir.spec`, RepeatKey): expanded when its list is
    /// known at build time, else an `each` node whose key is the identity's
    /// expression or, by position, the index the runtime binds to `pos`.
    fn repeat(
        &mut self,
        repeat: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let item = repeat.req_text("item")?;
        let body = repeat.req_reference("body")?;
        let collection = repeat.req_reference("collection")?;
        let item_ty = self
            .binding_type(collection, scope)?
            .as_ref()
            .and_then(types::item);
        let key = match repeat.member("keyBy")?.unwrap_or("Identity") {
            "Index" => {
                if repeat.has("key") {
                    return Err(repeat.invalid(
                        "a key by position (keyBy = Index) names no key path, and `key` is given",
                    ));
                }
                None
            }
            "Identity" => {
                let key = repeat.reference("key")?.ok_or_else(|| {
                    repeat.invalid("a key by identity (keyBy = Identity) names its path in `key`")
                })?;
                self.identity(repeat, key, collection, item, item_ty.as_ref(), scope)?;
                Some(key)
            }
            other => return Err(repeat.unsupported(format!("the key form {other}"))),
        };
        match self.stage(collection, scope)? {
            Staged::Const(PVal::Absent) => Ok(Vec::new()),
            Staged::Const(PVal::List(items)) => {
                let mut out = Vec::new();
                let mut seen = BTreeSet::new();
                for (index, value) in items.iter().enumerate() {
                    let inner = Scope {
                        env: bind(
                            &scope.env,
                            item,
                            Bound::Value(value.clone()),
                            item_ty.clone(),
                        ),
                        ..scope.clone()
                    };
                    let seg = match key {
                        None => index.to_string(),
                        Some(key) => match self.stage(key, &inner)? {
                            Staged::Const(k) => k.shown().ok_or_else(|| {
                                repeat.invalid("a key that is a list or a record")
                            })?,
                            Staged::Live(_) => {
                                return Err(repeat.invalid(
                                    "the key of a build-time repetition is a live binding",
                                ));
                            }
                        },
                    };
                    if !seen.insert(seg.clone()) {
                        return Err(repeat.invalid(format!("the key `{seg}` occurs twice")));
                    }
                    let nodes = self.body(body, &inner, place)?;
                    out.push(json!({ "seg": seg, "c": nodes }));
                }
                Ok(out)
            }
            Staged::Const(_) => Err(repeat.invalid("it repeats over a value that is no list")),
            Staged::Live(collection) => {
                let var = self.fresh();
                let inner = Scope {
                    env: bind(
                        &scope.env,
                        item,
                        Bound::Live(json!({ "p": [var] })),
                        item_ty.clone(),
                    ),
                    ..scope.clone()
                };
                let mut inner_place = place.live();
                let (key, pos) = match key {
                    Some(key) => (self.expression(key, &inner)?, None),
                    None => {
                        let pos = self.fresh();
                        inner_place.by_position = Some(repeat.name().to_string());
                        (json!({ "p": [pos] }), Some(pos))
                    }
                };
                let nodes = self.body(body, &inner, &inner_place)?;
                let mut node = json!({ "each": collection, "as": var, "key": key, "c": nodes });
                if let Some(pos) = pos {
                    node["pos"] = json!(pos);
                }
                Ok(vec![node])
            }
        }
    }

    /// The field path a binding is, when it is one.
    fn path_of(&self, binding: &Obj<'m, 'i>) -> Result<Option<Vec<String>>, Refusal> {
        let text = binding.req_text("expression")?;
        let deps = binding.texts("dependencies")?;
        match expr::parse(text, &deps).map_err(|e| binding.unsupported(e))? {
            Ast::Path(p) => Ok(Some(p)),
            _ => Ok(None),
        }
    }

    /// The declared type of the field path `path` in `scope`, when the model
    /// gives its root a type and every field one.
    fn path_type(&self, path: &[String], scope: &Scope) -> Option<TypeRef> {
        let (root, fields) = path.split_first()?;
        let mut ty = frame(&scope.env, root)?.ty.clone()?;
        for f in fields {
            ty = types::field(self.ir, &ty, f)?;
        }
        Some(ty)
    }

    /// The declared type of a binding that is a field path.
    fn binding_type(&self, binding: &str, scope: &Scope) -> Result<Option<TypeRef>, Refusal> {
        let b = self.ir.obj(binding, "ui::Binding")?;
        Ok(self.path_of(&b)?.and_then(|p| self.path_type(&p, scope)))
    }

    /// Holds a key by identity to what the model declares (`.model/ir.spec`,
    /// RepeatKey): the item itself, when the record type that holds the list
    /// declares `check unique(<list>)`, or a field of the item, when the
    /// item's record type declares `check identity(<field>)`. Any other key
    /// may repeat and is refused by name.
    fn identity(
        &self,
        repeat: &Obj<'m, 'i>,
        key: &str,
        collection: &str,
        item: &str,
        item_ty: Option<&TypeRef>,
        scope: &Scope,
    ) -> Result<(), Refusal> {
        let ir = self.ir;
        let key = ir.obj(key, "ui::Binding")?;
        let key_text = key.req_text("expression")?;
        let list = ir.obj(collection, "ui::Binding")?;
        let list_text = list.req_text("expression")?;
        let refuse = |why: String| {
            repeat.invalid(format!(
                "the key `{key_text}` of the repetition over `{list_text}`: {why}; a key is a \
                 declared identity of the item or its position (keyBy = Index), never a value \
                 that can repeat"
            ))
        };
        match self.path_of(&key)?.as_deref() {
            Some([root]) if root == item => {
                let Some(path) = self.path_of(&list)?.filter(|p| p.len() > 1) else {
                    return Err(refuse(format!(
                        "no record type declares the items of `{list_text}` distinct"
                    )));
                };
                let (owner, field) = path.split_at(path.len() - 1);
                let field = &field[0];
                match self
                    .path_type(owner, scope)
                    .as_ref()
                    .and_then(|t| types::record(ir, t))
                {
                    Some((decl, _)) if types::declares_unique(decl, field) => Ok(()),
                    Some((decl, _)) => Err(refuse(format!(
                        "{} declares no `check unique({field})`",
                        decl.name
                    ))),
                    None => Err(refuse(format!(
                        "the type that holds `{list_text}` is no record type the model declares"
                    ))),
                }
            }
            Some([root, field]) if root == item => {
                match item_ty.and_then(|t| types::record(ir, t)) {
                    Some((decl, _)) if types::declares_identity(decl, field) => Ok(()),
                    Some((decl, _)) => Err(refuse(format!(
                        "{} declares no `check identity({field})`",
                        decl.name
                    ))),
                    None => Err(refuse(format!(
                        "the items of `{list_text}` are{} of no record type the model declares",
                        item_ty.map_or(String::new(), |t| format!(" {}", types::text(t)))
                    ))),
                }
            }
            _ => Err(refuse(format!(
                "it is neither the item `{item}` nor a field of it"
            ))),
        }
    }

    fn query(
        &mut self,
        query: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let ir = self.ir;
        let source = query.req_reference("source")?;
        let use_obj = ir.obj(source, "ui::HttpUse")?;
        if use_obj.bool("query")? != Some(true) {
            return Err(query.invalid(format!("its source `{source}` is no query")));
        }
        let fields = use_obj.texts("fields")?;
        let name = self.http_use(source)?;
        let mut args = Map::new();
        for arg in query.references("arguments")? {
            let arg = ir.obj(arg, "ui::Argument")?;
            let field = arg.req_text("parameter")?;
            if !fields.contains(&field) {
                return Err(query.invalid(format!(
                    "argument `{field}`: the use `{name}` has no field `{field}`"
                )));
            }
            let value = self.argument_expression(&arg, scope)?;
            if args.insert(field.to_string(), value).is_some() {
                return Err(query.invalid(format!("argument `{field}` is given twice")));
            }
        }
        for field in placeholders(&self.uses[&name]) {
            if !args.contains_key(&field) {
                return Err(query.invalid(format!(
                    "no argument for the placeholder `{{{field}}}` of the path of `{name}`"
                )));
            }
        }
        for field in query_fields(&self.uses[&name]) {
            if !args.contains_key(&field) {
                return Err(query.invalid(format!(
                    "no argument for the field `{field}`, which a query parameter of `{name}` \
                     takes"
                )));
            }
        }
        self.call_path(&name, &args, query)?;
        let as_name = query.req_text("as")?;
        let var = self.fresh();
        let loaded = use_obj
            .text("answer")?
            .and_then(types::parse)
            .map(|answer| TypeRef::Named {
                name: "ui::Loaded".into(),
                args: vec![answer],
            });
        let inner = Scope {
            env: bind(
                &scope.env,
                as_name,
                Bound::Live(json!({ "p": [var] })),
                loaded,
            ),
            ..scope.clone()
        };
        // The messages of the scope's `error` (D83): the IR's texts of the
        // failures of a read, each when the page shows the error.
        let what = format!("the Query of `{as_name}`");
        let texts = self.message_texts(
            &query.references("messages")?,
            scope,
            messages::QUERY,
            &what,
        )?;
        let nodes = self.body(query.req_reference("body")?, &inner, &place.live())?;
        if reads(&nodes, &var, "error") {
            Self::require_messages(query, &texts, messages::QUERY, &what)?;
        }
        let mut out = json!({ "query": name, "args": args, "as": var, "c": nodes });
        if !texts.is_empty() {
            out["messages"] = Json::Object(texts);
        }
        Ok(vec![out])
    }

    // ---- Transport ---------------------------------------------------------

    /// The use `name` in the program's table; its key is the use's name.
    fn http_use(&mut self, name: &str) -> Result<String, Refusal> {
        let ir = self.ir;
        let u = ir.obj(name, "ui::HttpUse")?;
        let key = u.req_text("name")?.to_string();
        match self.use_names.get(&key) {
            Some(owner) if owner == name => return Ok(key),
            Some(owner) => {
                return Err(u.invalid(format!(
                    "the name `{key}` is also the name of the use `{owner}`"
                )));
            }
            None => {}
        }
        self.use_names.insert(key.clone(), name.to_string());
        let query = u
            .bool("query")?
            .ok_or_else(|| u.invalid("field `query` is absent"))?;
        let fields = u.texts("fields")?;
        let Some(route) = u.reference("route")? else {
            return Err(u.unsupported(
                "a use without a route of its own: the page calls its service's API directly \
                 and names each route in its use",
            ));
        };
        let route = ir.obj(route, "ui::HttpRoutePlan")?;
        let method = route.req_text("method")?;
        let expected = if query { "GET" } else { "POST" };
        if method != expected {
            return Err(route.invalid(format!(
                "method {method}: a {} is sent as {expected}",
                if query { "query" } else { "command" }
            )));
        }
        let (path, segments) = route_path(&route, &fields)?;
        self.paths
            .insert(key.clone(), (route.name().to_string(), segments));
        let empty = route.texts("emptyRecords")?;
        let records = route.texts("records")?;
        let mut body = Vec::new();
        for member in route.texts("body")? {
            if query {
                return Err(route.invalid("a GET has no body"));
            }
            let kind = if empty.contains(&member) {
                "empty"
            } else if records.contains(&member) {
                "record"
            } else {
                "value"
            };
            if kind != "empty" && !fields.contains(&member) {
                return Err(route.invalid(format!(
                    "the body member `{member}` is no field of the use `{key}`"
                )));
            }
            body.push(json!([member, kind]));
        }
        let query_parameters = query_parameters(&route, &u, &key, &fields)?;
        if !query && !query_parameters.is_empty() {
            return Err(route.invalid("query parameters belong to a GET"));
        }
        let answer = u
            .text("answer")?
            .ok_or_else(|| u.invalid("it names no answer type"))?;
        self.answers.add(ir, answer, &u)?;
        let refresh = u.duration("refresh")?;
        if refresh.is_some() && !query {
            return Err(u.invalid("only a query reads again"));
        }
        if refresh == Some(0) {
            return Err(u.invalid("a refresh of 0ms"));
        }
        let mut after = Vec::new();
        for command in u.references("after")? {
            if !query {
                return Err(u.invalid("only a query reloads after a command"));
            }
            let c = ir.obj(command, "ui::HttpUse")?;
            if c.bool("query")? != Some(false) {
                return Err(u.invalid(format!("`{command}` in `after` is no command")));
            }
            after.push(json!(self.http_use(command)?));
        }
        let timeout = u.duration("timeout")?;
        if timeout == Some(0) {
            return Err(u.invalid("a timeout of 0ms"));
        }
        let mut out = Map::new();
        out.insert("method".into(), json!(method));
        out.insert("path".into(), path);
        if !query_parameters.is_empty() {
            out.insert("query".into(), json!(query_parameters));
        }
        out.insert("body".into(), json!(body));
        out.insert("answer".into(), json!(answer));
        out.insert("after".into(), json!(after));
        if let Some(ms) = refresh {
            out.insert("refresh".into(), json!(ms));
        }
        if let Some(ms) = timeout {
            out.insert("timeout".into(), json!(ms));
        }
        self.uses.insert(key.clone(), Json::Object(out));
        Ok(key)
    }

    /// The declared answer type of the use an event binding's action sends
    /// through, when it names one; [`Self::action`] refuses what is missing.
    fn answer_type(&self, binding: &Obj<'m, 'i>) -> Result<Option<TypeRef>, Refusal> {
        let ir = self.ir;
        let action = ir.obj(binding.req_reference("action")?, "ui::Action")?;
        let Some(transport) = action.reference("transport")? else {
            return Ok(None);
        };
        Ok(ir
            .obj(transport, "ui::HttpUse")?
            .text("answer")?
            .and_then(types::parse))
    }

    /// An event binding as the action the runtime sends.
    fn action(&mut self, binding: &Obj<'m, 'i>, scope: &Scope) -> Result<Json, Refusal> {
        let ir = self.ir;
        let action = ir.obj(binding.req_reference("action")?, "ui::Action")?;
        let action_name = action.req_text("name")?;
        let Some(transport) = action.reference("transport")? else {
            return Err(action.unsupported(
                "an action without a transport: the page reaches its service through an HttpUse",
            ));
        };
        let transport_obj = ir.obj(transport, "ui::HttpUse")?;
        if transport_obj.bool("query")? != Some(false) {
            return Err(action.invalid(format!("its transport `{transport}` is no command")));
        }
        let name = self.http_use(transport)?;
        let mut parameters = BTreeSet::new();
        for p in action.references("parameters")? {
            let p = ir.obj(p, "ui::Parameter")?;
            if !p.text("default")?.unwrap_or_default().is_empty() {
                return Err(p.invalid(NO_DEFAULT));
            }
            parameters.insert(p.req_text("name")?);
        }
        let mut args = Map::new();
        for arg in binding.references("arguments")? {
            let arg = ir.obj(arg, "ui::Argument")?;
            let p = arg.req_text("parameter")?;
            if !parameters.contains(p) {
                return Err(binding.invalid(format!(
                    "argument `{p}`: the action {action_name} declares no parameter `{p}`"
                )));
            }
            let value = self.argument_expression(&arg, scope)?;
            if args.insert(p.to_string(), value).is_some() {
                return Err(binding.invalid(format!("argument `{p}` is given twice")));
            }
        }
        let wanted: Vec<String> = placeholders(&self.uses[&name])
            .into_iter()
            .chain(body_inputs(&self.uses[&name]))
            .collect();
        for field in wanted {
            if !args.contains_key(&field) {
                return Err(binding.invalid(format!(
                    "no argument for `{field}`, an input of the use `{name}`"
                )));
            }
        }
        self.call_path(&name, &args, binding)?;
        let exclusive = binding.req_member("concurrency")? == "Exclusive";
        Ok(json!({ "use": name, "args": args, "exclusive": exclusive }))
    }

    /// Holds the path the call `at` of the use `name` sends with `args` to
    /// the paths spec docs/routes.md §3.1 holds (records/console-design.md
    /// D67): each placeholder is the value `args` gives it when the page is
    /// built, or any segment when its value is known only at run time.
    fn call_path(&self, name: &str, args: &Map<String, Json>, at: &Obj) -> Result<(), Refusal> {
        let (route, segments) = &self.paths[name];
        let route = self.ir.obj(route, "ui::HttpRoutePlan")?;
        let mut call = Vec::new();
        let mut shown = Vec::new();
        for segment in segments {
            match segment {
                Segment::Name(n) => {
                    call.push(Some(n.clone()));
                    shown.push(n.clone());
                }
                Segment::Field(f) => {
                    let known = args.get(f).and_then(|v| {
                        v.get("v")
                            .or_else(|| v.get("n"))
                            .or_else(|| v.get("m"))
                            .and_then(Json::as_str)
                    });
                    match known {
                        Some("" | "." | "..") => {
                            return Err(at.invalid(format!(
                                "the placeholder `{{{f}}}` of the path of `{name}` takes {}, \
                                 no path segment",
                                args[f]
                            )));
                        }
                        Some(v) => {
                            call.push(Some(v.to_string()));
                            shown.push(v.to_string());
                        }
                        None => {
                            call.push(None);
                            shown.push(format!("{{{f}}}"));
                        }
                    }
                }
            }
        }
        match held(&call, &shown.join("/"), self.front) {
            Some((code, reason)) => Err(route.refuse(
                code,
                format!("{reason}; called by {} `{}`", at.type_name(), at.name()),
            )),
            None => Ok(()),
        }
    }

    // ---- Elements ----------------------------------------------------------

    fn element(
        &mut self,
        el: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let ir = self.ir;
        let id = el.req_text("id")?;
        if id.is_empty() {
            return Err(el.invalid("an empty ID"));
        }
        let kind = el.req_member("kind")?;
        if el.has("layout") {
            return Err(el.unsupported(
                "a layout request: layout is computed by the layout library (org adr-0040), whose \
                 built-ins the writer does not have yet; the page flows in the browser",
            ));
        }
        let local = match el.reference("anchor")? {
            Some(anchor) => self.segment(anchor, scope, el)?,
            None => json!(id),
        };
        let mut message_refs: Vec<&'m str> = Vec::new();
        let (role, control, label, buttons, decorative, level) = match el.reference("semantics")? {
            Some(s) => {
                let s = ir.obj(s, "ui::Semantics")?;
                // The messages of the cases the control meets (D83).
                message_refs = s.references("messages")?;
                let label = match s.reference("label")? {
                    Some(l) => Some(self.runs(l, scope)?),
                    None => None,
                };
                // The texts of the buttons that add and remove an entry of a
                // list or a map (D80): UI text of the IR, none of the writer.
                let add = match s.reference("addLabel")? {
                    Some(l) => Some(self.runs(l, scope)?),
                    None => None,
                };
                let remove = match s.reference("removeLabel")? {
                    Some(l) => Some(self.runs(l, scope)?),
                    None => None,
                };
                let role = s.member("role")?;
                let level = match s.reference("level")? {
                    Some(l) if role == Some("Heading") => Some(self.level(l, scope, &s)?),
                    Some(_) => {
                        return Err(s.invalid(format!(
                            "a level belongs to a heading (role Heading), not to {}",
                            role.map_or("an element without a role".into(), |r| format!(
                                "an element of role {r}"
                            ))
                        )));
                    }
                    None => None,
                };
                (
                    role,
                    s.member("control")?,
                    label,
                    (add, remove),
                    s.bool("decorative")?.unwrap_or(false),
                    level,
                )
            }
            None => (None, None, None, (None, None), false, None),
        };
        let heading = HEADINGS[level.unwrap_or(1) - 1];
        let variant = match el.reference("appearance")? {
            Some(a) => match ir.obj(a, "ui::Appearance")?.reference("variant")? {
                Some(v) => Some(self.runs(v, scope)?),
                None => None,
            },
            None => None,
        };
        // A link or a button holds no link, in its text or below it.
        let holds_links = !place.interactive
            && kind != "Link"
            && !matches!(control, Some("SubmitButton" | "ActionButton"));
        let text = match el.reference("text")? {
            Some(t) => Some(self.inline(t, scope, holds_links)?),
            None => None,
        };
        let field = match el.reference("field")? {
            Some(f) => Some(self.runs(f, scope)?),
            None => None,
        };
        let required = match el.reference("required")? {
            Some(r) => self.truth(r, scope, el)?,
            None => json!(true),
        };
        let value = match el.reference("value")? {
            Some(v) => Some(self.runs(v, scope)?),
            None => None,
        };
        let language = match el.reference("language")? {
            Some(l) => Some(self.language(l, scope, el)?),
            None => None,
        };
        // A code editor's and a code view's markers, lines and file, the Tab
        // key's indentation and a draft's first text (D105, D107, D110 to D112).
        let code = CodeRefs {
            markers: el.reference("markers")?,
            lines: el.reference("lines")?,
            file: el.reference("file")?,
            tab_indents: el.reference("tabIndents")?,
            view: false,
        };
        let initial = el.reference("initial")?;
        let children = el.references("children")?;
        let as_name = el.text("as")?;
        let control = control.unwrap_or("");
        let container = matches!(
            kind,
            "Column" | "Row" | "Grid" | "Stack" | "Scroll" | "Group"
        );

        // The rules of ui::Element the page relies on.
        if matches!(kind, "Image" | "Host") {
            return Err(el.unsupported(format!(
                "the kind {kind}: {}",
                if kind == "Image" {
                    "an image needs a source, which the IR does not have"
                } else {
                    "a host leaf is supplied by the application, which a static page has not"
                }
            )));
        }
        if decorative {
            return Err(el.invalid("only an image is decorative"));
        }
        if el.has("capability") {
            return Err(el.invalid("a capability belongs to a Host"));
        }
        if text.is_some() && kind != "Link" && !HOLDS_RUNS.contains(&kind) {
            return Err(el.invalid(format!("a {kind} holds no text")));
        }
        if HOLDS_RUNS.contains(&kind) && !children.is_empty() {
            return Err(el.invalid(format!("a {kind} holds runs, not children")));
        }
        // The structure of a document: a list holds list items, a table its
        // caption and rows, a row its cells, and each of these is a child of
        // its parent (calls, slots, repetitions and choices between them are
        // transparent).
        if let Some((what, holds)) = place.parent.as_ref().and_then(Parent::holds)
            && !holds.contains(&kind)
        {
            return Err(el.invalid(format!(
                "a {kind} in {what}, which holds elements of {}",
                kinds_named(holds)
            )));
        }
        let parent_of = match kind {
            "ListItem" => Some((
                "an OrderedList or an UnorderedList",
                matches!(place.parent, Some(Parent::List)),
            )),
            "Caption" | "TableRow" => {
                Some(("a Table", matches!(place.parent, Some(Parent::Table))))
            }
            "HeaderCell" | "Cell" => {
                Some(("a TableRow", matches!(place.parent, Some(Parent::Row))))
            }
            _ => None,
        };
        if let Some((parent, false)) = parent_of {
            return Err(el.invalid(format!("a {kind} is a child of {parent}")));
        }
        let document = DOCUMENT.contains(&kind);
        if document && (role.is_some() || label.is_some()) {
            return Err(el.unsupported(format!(
                "a {kind} with {}: the kind of a document's block is its semantics",
                if role.is_some() { "a role" } else { "a label" }
            )));
        }
        if el.has("destination") && kind != "Link" {
            return Err(el.invalid("a destination belongs to a Link"));
        }
        if el.has("enabled") && kind != "Button" {
            return Err(el.invalid("`enabled` belongs to a Button"));
        }
        if as_name.is_some() && control != "Form" {
            return Err(el.invalid("a form scope belongs to a Form"));
        }
        if field.is_some()
            && !matches!(
                control,
                "TextField"
                    | "NaturalField"
                    | "DecimalField"
                    | "DurationField"
                    | "CodeEditor"
                    | "Checkbox"
                    | "Choice"
                    | "OptionalField"
                    | "ListField"
                    | "MapField"
            )
        {
            return Err(el.invalid("a form key belongs to a control that holds a value"));
        }
        if el.has("required") && !matches!(control, "TextField" | "NaturalField" | "Choice") {
            return Err(el.invalid("`required` belongs to a control that may lack a value"));
        }
        if (buttons.0.is_some() || buttons.1.is_some())
            && !matches!(control, "ListField" | "MapField")
        {
            return Err(el.invalid(
                "the texts of the buttons that add and remove an entry (`addLabel`, \
                 `removeLabel`) belong to a ListField or a MapField",
            ));
        }
        if value.is_some() && control != "Option" {
            return Err(el.invalid("a value belongs to an Option"));
        }
        if (code.markers.is_some() || code.lines.is_some() || code.file.is_some())
            && !matches!(control, "CodeEditor" | "CodeView")
        {
            return Err(el.invalid(
                "the markers, the lines and the file (`markers`, `lines`, `file`) belong to a \
                 CodeEditor or a CodeView",
            ));
        }
        if code.tab_indents.is_some() && control != "CodeEditor" {
            return Err(
                el.invalid("the Tab key's indentation (`tabIndents`) belongs to a CodeEditor")
            );
        }
        if initial.is_some() && !matches!(control, "TextField" | "CodeEditor") {
            return Err(el.invalid(
                "a draft's first text from the data (`initial`) belongs to a TextField or a \
                 CodeEditor",
            ));
        }
        if language.is_some() && !(kind == "Text" && role == Some("Code") && control.is_empty()) {
            return Err(el.invalid("a language belongs to a code block, a Text of role Code"));
        }
        let container_control = matches!(
            control,
            "Form"
                | "Tabs"
                | "Tab"
                | "Dialog"
                | "Collection"
                | "Choice"
                | "OptionalField"
                | "ListField"
                | "MapField"
        );
        if container_control && !container {
            return Err(el.invalid(format!("the control {control} is declared on a {kind}")));
        }
        if !control.is_empty() && !container_control && kind != "Text" {
            return Err(el.invalid(format!("the control {control} is declared on a {kind}")));
        }
        // The messages of the cases the control meets (D83): the IR's texts,
        // which the runtime fills with machine values; the writer has none of
        // its own. A field and an entry control name every case; a form the
        // cases of its scope's `error`, when the page shows it.
        let what = format!("a {control}");
        let codes = messages::codes(control);
        let texts = match codes {
            None if !message_refs.is_empty() => {
                return Err(el.invalid(
                    "messages belong to a TextField, a NaturalField, a DecimalField, a \
                     DurationField, a ListField, a MapField, an OptionalField, a CodeEditor, a \
                     CodeView or a Form",
                ));
            }
            None => Map::new(),
            Some(codes) => self.message_texts(&message_refs, scope, codes, &what)?,
        };
        // A TextField names its one case, `changed`, where it takes a first
        // text from the data (D112).
        if let Some(codes) = codes
            && control != "Form"
            && (control != "TextField" || initial.is_some())
        {
            Self::require_messages(el, &texts, codes, &what)?;
        }
        let initial = match initial {
            Some(b) => self.initial(el, b, &what, scope)?,
            None => None,
        };

        // Events.
        let mut submit = None;
        let mut press = None;
        for eb in el.references("events")? {
            let eb = ir.obj(eb, "ui::EventBinding")?;
            let event = eb.req_member("event")?;
            let slot = match event {
                "Submit" if control == "Form" => &mut submit,
                "Press" if kind == "Button" || control == "ActionButton" => &mut press,
                "Submit" | "Press" => {
                    return Err(eb.invalid(format!(
                        "a {kind}{} does not raise {event}",
                        if control.is_empty() {
                            String::new()
                        } else {
                            format!(" with the control {control}")
                        }
                    )));
                }
                other => {
                    return Err(eb.unsupported(format!(
                        "the event {other}: the page binds Submit on a form and Press on a button"
                    )));
                }
            };
            if slot.is_some() {
                return Err(eb.invalid(format!("a second binding of {event}")));
            }
            if as_name.is_some() && eb.req_member("concurrency")? != "Exclusive" {
                return Err(eb.invalid("a form with a scope submits exclusively"));
            }
            *slot = Some(eb);
        }

        let need_label = |what: &str| -> Result<Json, Refusal> {
            label
                .clone()
                .ok_or_else(|| el.invalid(format!("a {what} needs a label")))
        };
        let need_field = |what: &str| -> Result<Json, Refusal> {
            field
                .clone()
                .ok_or_else(|| el.invalid(format!("a {what} needs a form key (`field`)")))
        };
        let text_nodes = || -> Vec<Json> { text.clone().unwrap_or_default() };
        let kind_class = |kind: &str| class(&[json!(kind)], &variant);
        let variant_class = |base: &[Json]| class(base, &variant);

        // A position is no stable key: a stateful or actionable node in a
        // live list keyed by position would hand its draft, focus or
        // selection to another item when the list moves.
        if let Some(by) = &place.by_position {
            let what = if as_name.is_some() {
                Some("a form scope".to_string())
            } else if submit.is_some() || press.is_some() {
                Some("an event binding".to_string())
            } else if matches!(
                control,
                "TextField"
                    | "NaturalField"
                    | "DecimalField"
                    | "DurationField"
                    | "CodeEditor"
                    | "CodeView"
                    | "Checkbox"
                    | "Choice"
                    | "Option"
                    | "Tabs"
                    | "Tab"
                    | "OptionalField"
                    | "ListField"
                    | "MapField"
            ) {
                Some(format!("the control {control}"))
            } else {
                None
            };
            if let Some(what) = what {
                return Err(el.invalid(format!(
                    "{what} in the live repetition `{by}`, which is keyed by position: a \
                     position is no stable key for a stateful or actionable node; key the \
                     repetition by a declared identity"
                )));
            }
        }

        // Children, with the place their control gives them.
        let mut scope_var = None;
        let child_scope = match as_name {
            Some(name) => {
                let var = self.fresh();
                let form_scope = match &submit {
                    Some(eb) => self.answer_type(eb)?.map(|answer| TypeRef::Named {
                        name: "ui::FormScope".into(),
                        args: vec![answer],
                    }),
                    None => None,
                };
                let inner = Scope {
                    env: bind(
                        &scope.env,
                        name,
                        Bound::Live(json!({ "p": [var.clone()] })),
                        form_scope,
                    ),
                    ..scope.clone()
                };
                scope_var = Some(var);
                inner
            }
            None => scope.clone(),
        };
        // An event binding sees the element's own form scope (`args: form.draft`).
        let submit = match submit {
            Some(eb) => Some(self.action(&eb, &child_scope)?),
            None => None,
        };
        let press = match press {
            Some(eb) => Some(self.action(&eb, &child_scope)?),
            None => None,
        };
        let parent = match (kind, control) {
            (_, "Tabs") => Some(Parent::Tabs(Rc::new(Cell::new(false)))),
            (_, "Choice") => Some(Parent::Choice {
                required: required.clone(),
            }),
            ("OrderedList" | "UnorderedList", _) => Some(Parent::List),
            ("Table", _) => Some(Parent::Table),
            ("TableRow", _) => Some(Parent::Row),
            _ => None,
        };
        let mut child_place = place.inside(parent);
        child_place.interactive |= matches!(kind, "Link" | "Button");
        if ENTRIES.contains(&control) {
            child_place = child_place.live();
        }
        let kids = self.bodies(&children, &child_scope, &child_place)?;

        let mut node = El::new("div", Some(local));
        match (kind, control) {
            (_, "Form") => {
                node.tag = "form";
                node.attr("class", kind_class(kind));
                node.attr("aria-label", need_label("Form")?);
                // The page shows the form scope's `error`: each failure has
                // the IR's message (D83).
                if let Some(var) = &scope_var
                    && reads(&kids, var, "error")
                {
                    Self::require_messages(
                        el,
                        &texts,
                        messages::codes("Form").unwrap_or(&[]),
                        &what,
                    )?;
                }
                if !texts.is_empty() {
                    node.extra
                        .insert("messages".into(), Json::Object(texts.clone()));
                }
                node.kids = kids;
            }
            (_, "Collection") => {
                node.tag = "ul";
                node.attr("class", kind_class(kind));
                node.attr("aria-label", need_label("Collection")?);
                node.kids = wrap_items(kids);
            }
            (_, "Choice") => {
                // The fieldset holds the form key and its radios are one group,
                // named by the Choice's instance path, so the choices of a
                // list's entries are groups of their own (D78).
                node.tag = "fieldset";
                node.attr("class", class(&[json!(kind), json!("ui-choice")], &variant));
                node.attr("name", need_field("Choice")?);
                node.attr("data-value", json!("member"));
                node.kids = vec![legend(need_label("Choice")?)];
                node.kids.extend(kids);
            }
            (_, "ListField" | "MapField") => {
                // A list of values (D78): an ordered list of entries, empty at
                // first, one per key of the writer's local state `items`; Add
                // appends a new key, an entry's Remove takes its key out, and
                // the draft reads the part `item` of each entry in their
                // order. A key is never used again, so an entry's controls
                // and its instance path stay with it. A map (D79) is such a
                // list whose entries hold the parts `key` and `value`, and
                // the empty element of its error message names an entry
                // whose key another entry holds.
                let map = control == "MapField";
                let var = self.fresh();
                let item = self.fresh();
                node.tag = "fieldset";
                node.attr(
                    "class",
                    class(
                        &[json!(kind), json!(if map { "ui-map" } else { "ui-list" })],
                        &variant,
                    ),
                );
                node.attr("name", need_field(control)?);
                node.attr("data-value", json!(if map { "map" } else { "list" }));
                if map {
                    node.attr("aria-describedby", json!([{ "path": 0, "s": "-error" }]));
                    node.attr("aria-errormessage", json!([{ "path": 0, "s": "-error" }]));
                }
                // The buttons show the texts the IR gives (D80); the writer
                // has none of its own.
                let need_button = |text: &Option<Json>, field: &str, what: &str| {
                    text.clone().ok_or_else(|| {
                        el.invalid(format!(
                            "a {control} needs the text of its button that {what} an entry \
                             (`{field}`)"
                        ))
                    })
                };
                let add_text = need_button(&buttons.0, "addLabel", "adds")?;
                let remove_text = need_button(&buttons.1, "removeLabel", "removes")?;
                let mut remove = El::new("button", Some(json!("remove")));
                remove.attr("type", json!("button"));
                remove.kids = vec![json!({ "t": remove_text })];
                remove.extra.insert(
                    "remove".into(),
                    json!({ "of": var, "key": { "p": [item] } }),
                );
                let mut entry = El::new("li", None);
                entry.attr("class", json!("ui-entry"));
                entry.attr("data-entry", json!(""));
                entry.kids = kids;
                entry.kids.push(remove.json());
                let mut add = El::new("button", None);
                add.attr("type", json!("button"));
                add.attr("id", json!([{ "path": 0, "s": "-add" }]));
                add.kids = vec![json!({ "t": add_text })];
                add.extra.insert("add".into(), json!(var));
                node.kids = vec![
                    legend(need_label(control)?),
                    json!({
                        "el": "ol",
                        "a": { "class": "ui-entries" },
                        "c": [{
                            "each": { "p": [var, "items"] },
                            "as": item,
                            "key": { "p": [item] },
                            "c": [entry.json()],
                        }],
                    }),
                    add.json(),
                ];
                if map {
                    node.kids.push(json!({
                        "el": "p",
                        "a": {
                            "id": [{ "path": 0, "s": "-error" }],
                            "class": "ui-error",
                            "role": "alert",
                        },
                    }));
                }
                node.extra.insert("local".into(), json!(var));
                // The IR's messages that name its entries and their cases,
                // and the label they fill (D83).
                node.extra
                    .insert("messages".into(), Json::Object(texts.clone()));
                node.extra.insert("label".into(), need_label(control)?);
            }
            (_, "OptionalField") => {
                // An optional value (D77): the checkbox in the legend tells
                // whether the person gives it, the entry below holds the
                // control of the value while it is checked, and the draft
                // reads it as the part `value` of the entry or, while it is
                // unchecked, as no value under the key. The writer's local
                // state `present` holds the checkbox's state.
                let var = self.fresh();
                node.tag = "fieldset";
                node.attr(
                    "class",
                    class(&[json!(kind), json!("ui-optional")], &variant),
                );
                node.attr("name", need_field("OptionalField")?);
                node.attr("data-value", json!("option"));
                let mut given = El::new("input", None);
                given.attr("type", json!("checkbox"));
                given.attr("id", json!([{ "path": 0, "s": "-given" }]));
                given.extra.insert("present".into(), json!(var));
                let label = need_label("OptionalField")?;
                node.kids = vec![
                    json!({
                        "el": "legend",
                        "c": [{ "el": "label", "c": [given.json(), { "t": label }] }],
                    }),
                    json!({
                        "if": { "p": [var, "present"] },
                        "c": [{ "el": "div", "a": { "class": "ui-entry", "data-entry": "" }, "c": kids }],
                    }),
                ];
                node.extra.insert("local".into(), json!(var));
                // The IR's messages that name its value and its case, and the
                // label they fill (D83).
                node.extra
                    .insert("messages".into(), Json::Object(texts.clone()));
                node.extra.insert("label".into(), label);
            }
            (_, "Tabs") => {
                node.tag = "fieldset";
                node.attr("class", class(&[json!(kind), json!("ui-tabs")], &variant));
                node.kids = vec![legend(need_label("Tabs")?)];
                node.kids.extend(kids);
            }
            (_, "Tab") => {
                let Some(Parent::Tabs(placed)) = &place.parent else {
                    return Err(el.invalid("a Tab is a direct child of Tabs"));
                };
                let first = !placed.get() && !place.live;
                placed.set(true);
                node.attr("class", class(&[json!(kind), json!("ui-tab")], &variant));
                let mut input = El::new("input", None);
                input.attr("type", json!("radio"));
                input.attr("id", json!([{ "path": 0, "s": "-tab" }]));
                input.attr("name", json!([{ "path": 1 }]));
                input.bools.insert("checked".into(), json!(first));
                let input = input.json();
                let tab_label = json!({
                    "el": "label",
                    "a": { "for": [{ "path": 0, "s": "-tab" }] },
                    "c": [{ "t": need_label("Tab")? }],
                });
                let panel = json!({ "el": "div", "a": { "class": "ui-panel" }, "c": kids });
                node.kids = vec![input, tab_label, panel];
            }
            (_, "Dialog") => {
                return Err(el.unsupported(
                    "the control Dialog: a dialog opens on a bound command, which the page does \
                     not bind yet",
                ));
            }
            (_, "") if container => {
                if !matches!(role, None | Some("Group")) {
                    return Err(el.unsupported(format!(
                        "a {kind} of role {} without its control",
                        role.unwrap_or_default()
                    )));
                }
                node.attr("class", kind_class(kind));
                node.kids = kids;
            }
            ("Text", "TextField" | "NaturalField" | "DecimalField" | "DurationField") => {
                // A decimal and a duration always need a value, which the
                // runtime reads as contracts §1 writes it when the form is
                // submitted; an entry it does not take is named in the
                // field's error message, which blocks the submission (D76).
                let checked = matches!(control, "DecimalField" | "DurationField");
                node.attr("class", variant_class(&[json!("ui-field")]));
                let mut input = El::new("input", None);
                input.attr("type", json!("text"));
                input.attr("id", json!([{ "path": 0, "s": "-input" }]));
                input.attr("name", need_field(control)?);
                input.attr(
                    "data-value",
                    json!(match control {
                        "NaturalField" => "nat",
                        "DecimalField" => "decimal",
                        "DurationField" => "duration",
                        _ => "text",
                    }),
                );
                match control {
                    "NaturalField" => {
                        input.attr("inputmode", json!("numeric"));
                        input.attr("pattern", json!("[0-9]+"));
                    }
                    "DecimalField" => input.attr("inputmode", json!("decimal")),
                    _ => {}
                }
                let mut described: Vec<Json> = Vec::new();
                if text.is_some() {
                    described.push(json!({ "path": 0, "s": "-hint" }));
                }
                if checked {
                    input.attr("aria-required", json!("true"));
                    input.attr("aria-errormessage", json!([{ "path": 0, "s": "-error" }]));
                    if !described.is_empty() {
                        described.push(json!(" "));
                    }
                    described.push(json!({ "path": 0, "s": "-error" }));
                } else {
                    input.bools.insert("required".into(), required.clone());
                }
                if !described.is_empty() {
                    input.attr("aria-describedby", Json::Array(described));
                }
                // The IR's messages of the entries the field does not take,
                // and the label they fill (D83); a TextField's of the change
                // of the data under its draft, where it takes its first text
                // from the data (D112).
                if codes.is_some() && (control != "TextField" || initial.is_some()) {
                    input
                        .extra
                        .insert("messages".into(), Json::Object(texts.clone()));
                    input.extra.insert("label".into(), need_label(control)?);
                }
                if let Some(first) = &initial {
                    input.extra.insert("initial".into(), first.clone());
                    node.attr("data-draft", json!(""));
                }
                let mut kids = vec![json!({
                    "el": "label",
                    "a": { "for": [{ "path": 0, "s": "-input" }] },
                    "c": [{ "t": need_label(control)? }],
                })];
                kids.push(input.json());
                if initial.is_some() {
                    kids.push(changed_note());
                }
                if let Some(t) = &text {
                    kids.push(json!({
                        "el": "p",
                        "a": { "id": [{ "path": 0, "s": "-hint" }] },
                        "c": t,
                    }));
                }
                if checked {
                    kids.push(json!({
                        "el": "p",
                        "a": {
                            "id": [{ "path": 0, "s": "-error" }],
                            "class": "ui-error",
                            "role": "alert",
                        },
                    }));
                }
                node.kids = kids;
            }
            ("Text", "CodeEditor" | "CodeView") => {
                // A code editor and a code view (D105, D111): the parts of
                // the writer the runtime fills, and the binding of their
                // markers, lines, file and Tab key.
                let view = control == "CodeView";
                if view && code.lines.is_none() {
                    return Err(el.invalid("a CodeView needs the lines it shows (`lines`)"));
                }
                let refs = CodeRefs { view, ..code };
                let editor = self.editor(el, &refs, &what, scope)?;
                let parts = CodeParts {
                    view,
                    highlight: editor.get("lines").is_some(),
                    label: need_label(control)?,
                    field: if view {
                        None
                    } else {
                        Some(need_field(control)?)
                    },
                    hint: text.clone(),
                    initial: initial.clone(),
                };
                node.attr(
                    "class",
                    variant_class(&[json!(if view {
                        "ui-editor ui-code-view"
                    } else {
                        "ui-editor"
                    })]),
                );
                if initial.is_some() {
                    node.attr("data-draft", json!(""));
                }
                node.kids = code_parts(parts, &texts)
                    .map_err(|why| el.invalid(format!("{what}: {why}")))?;
                node.extra.insert("editor".into(), editor);
                // The IR's texts of its list's heading, its severities, its
                // markers and a change under its draft (D105, D112).
                node.extra
                    .insert("messages".into(), Json::Object(texts.clone()));
            }
            ("Text", "Checkbox") => {
                node.tag = "label";
                node.attr("class", variant_class(&[json!("ui-checkbox")]));
                let mut input = El::new("input", None);
                input.attr("type", json!("checkbox"));
                input.attr("id", json!([{ "path": 0, "s": "-input" }]));
                input.attr("name", need_field("Checkbox")?);
                input.attr("data-value", json!("bool"));
                node.kids = vec![input.json()];
                node.kids.extend(text_nodes());
            }
            ("Text", "Option") => {
                let Some(Parent::Choice { required }) = &place.parent else {
                    return Err(el.invalid("an Option is a direct child of a Choice"));
                };
                node.tag = "label";
                node.attr("class", variant_class(&[json!("ui-option")]));
                let mut input = El::new("input", None);
                input.attr("type", json!("radio"));
                // The group of the radios is the Choice: its instance path, the
                // path of the element around this option (D78).
                input.attr("name", json!([{ "path": 1 }]));
                input.attr(
                    "value",
                    value.clone().unwrap_or_else(|| json!([{ "path": 0 }])),
                );
                input.bools.insert("required".into(), required.clone());
                node.kids = vec![input.json()];
                node.kids.extend(text_nodes());
            }
            ("Text", "SubmitButton" | "ActionButton") => {
                node.tag = "button";
                let submits = control == "SubmitButton";
                node.attr("type", json!(if submits { "submit" } else { "button" }));
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = text_nodes();
            }
            ("Text", "AccessNotice") => {
                node.tag = "p";
                node.attr("role", json!("status"));
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = text_nodes();
            }
            ("Text", "") => {
                let (tag, status) = match role {
                    Some("Heading") => (heading, false),
                    Some("Subheading") => ("h2", false),
                    None | Some("Paragraph") => ("p", false),
                    Some("Status") => ("p", true),
                    Some("Code") => ("pre", false),
                    Some(other) => {
                        return Err(el.unsupported(format!("a Text of role {other}")));
                    }
                };
                node.tag = tag;
                if status {
                    node.attr("role", json!("status"));
                }
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = if tag == "pre" {
                    let mut code = El::new("code", None);
                    if let Some(language) = &language {
                        code.attr("class", json!(format!("language-{language}")));
                    }
                    code.kids = text_nodes();
                    vec![code.json()]
                } else {
                    text_nodes()
                };
            }
            ("Heading", "") => {
                node.tag = match role {
                    None | Some("Heading") => heading,
                    Some("Subheading") => "h2",
                    Some(other) => {
                        return Err(el.unsupported(format!("a Heading of role {other}")));
                    }
                };
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = text_nodes();
            }
            ("Link", "") => {
                let d = ir.obj(
                    el.req_reference("destination")
                        .map_err(|_| el.invalid("a Link needs a destination"))?,
                    "ui::Destination",
                )?;
                node.tag = "a";
                self.link(&d, scope, &mut node)?;
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = text_nodes();
            }
            ("OrderedList" | "UnorderedList" | "TableRow", "") => {
                node.tag = match kind {
                    "OrderedList" => "ol",
                    "UnorderedList" => "ul",
                    _ => "tr",
                };
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = kids;
                // A header cell heads its column in a row of header cells,
                // else its row.
                if kind == "TableRow" {
                    let scope = if header_row(&node.kids) { "col" } else { "row" };
                    scope_headers(&mut node.kids, scope);
                }
            }
            ("Table", "") => {
                node.tag = "table";
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = table_parts(kids).ok_or_else(|| {
                    el.invalid(
                        "a Caption of a Table is its first child, once and outside any \
                         repetition or choice",
                    )
                })?;
            }
            ("Quote" | "ListItem" | "HeaderCell" | "Cell" | "Caption", "") => {
                node.tag = match kind {
                    "Quote" => "blockquote",
                    "ListItem" => "li",
                    "HeaderCell" => "th",
                    "Cell" => "td",
                    _ => "caption",
                };
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = text_nodes();
            }
            ("Button", "") => {
                node.tag = "button";
                node.attr("type", json!("button"));
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                if let Some(enabled) = el.reference("enabled")? {
                    let on = self.truth(enabled, scope, el)?;
                    let off = match on {
                        Json::Bool(b) => json!(!b),
                        e => json!({ "not": e }),
                    };
                    node.bools.insert("disabled".into(), off);
                }
                node.kids = kids;
            }
            (kind, control) => {
                return Err(el.unsupported(format!(
                    "a {kind}{}",
                    if control.is_empty() {
                        String::new()
                    } else {
                        format!(" with the control {control}")
                    }
                )));
            }
        }
        if let Some(var) = scope_var {
            node.extra.insert("scope".into(), json!(var));
        }
        if let Some(action) = submit {
            node.extra.insert("submit".into(), action);
        }
        if let Some(action) = press {
            node.extra.insert("press".into(), action);
        }
        Ok(vec![node.json()])
    }
}

/// An element node under construction.
struct El {
    tag: &'static str,
    id: Option<Json>,
    attrs: Map<String, Json>,
    bools: Map<String, Json>,
    kids: Vec<Json>,
    extra: Map<String, Json>,
}

impl El {
    fn new(tag: &'static str, id: Option<Json>) -> Self {
        El {
            tag,
            id,
            attrs: Map::new(),
            bools: Map::new(),
            kids: Vec::new(),
            extra: Map::new(),
        }
    }

    fn attr(&mut self, name: &str, parts: Json) {
        self.attrs.insert(name.into(), parts);
    }

    fn json(self) -> Json {
        let mut out = Map::new();
        out.insert("el".into(), json!(self.tag));
        if let Some(id) = self.id {
            out.insert("id".into(), id);
        }
        if !self.attrs.is_empty() {
            out.insert("a".into(), Json::Object(self.attrs));
        }
        let bools: Map<String, Json> = self
            .bools
            .into_iter()
            .filter(|(_, v)| *v != Json::Bool(false))
            .collect();
        if !bools.is_empty() {
            out.insert("b".into(), Json::Object(bools));
        }
        if !self.kids.is_empty() {
            out.insert("c".into(), Json::Array(self.kids));
        }
        out.extend(self.extra);
        Json::Object(out)
    }
}

/// Whether a binding of `nodes` reads the field `field` of the scope `var`:
/// a path `{"p": [var, field, ...]}` anywhere in them (D83: the page shows
/// a scope's `error`).
fn reads(nodes: &[Json], var: &str, field: &str) -> bool {
    fn walk(v: &Json, var: &str, field: &str) -> bool {
        match v {
            Json::Object(o) => {
                if let Some(Json::Array(p)) = o.get("p")
                    && p.first().and_then(Json::as_str) == Some(var)
                    && p.get(1).and_then(Json::as_str) == Some(field)
                {
                    return true;
                }
                o.values().any(|x| walk(x, var, field))
            }
            Json::Array(items) => items.iter().any(|x| walk(x, var, field)),
            _ => false,
        }
    }
    nodes.iter().any(|n| walk(n, var, field))
}

/// The default of the parameter `p` (D80): the text a call or a page that
/// gives no argument binds a Text parameter to; none when it is empty, and
/// a default of a parameter of another type is refused.
fn parameter_default<'m>(p: &Obj<'m, '_>) -> Result<Option<&'m str>, Refusal> {
    let d = p.text("default")?.unwrap_or_default();
    if d.is_empty() {
        return Ok(None);
    }
    let ty = p.req_text("valueType")?;
    if ty != "Text" {
        return Err(p.invalid(format!(
            "a default of a parameter of type {ty}: only a Text parameter takes one"
        )));
    }
    Ok(Some(d))
}

fn legend(label: Json) -> Json {
    json!({ "el": "legend", "c": [{ "t": label }] })
}

/// What the parts of a CodeEditor or a CodeView take (records/console-design.md
/// D105, D108, D111, D112): whether it is a view, its label, an editor's form
/// key, its hint (the body), an editor's first text from the data and whether
/// it highlights its text, given lines of classed runs (D111).
struct CodeParts {
    view: bool,
    highlight: bool,
    label: Json,
    field: Option<Json>,
    hint: Option<Vec<Json>>,
    initial: Option<Json>,
}

/// The note that the data's text changed under a person's draft (D112): an
/// element of the writer, empty until the runtime fills it with the IR's
/// message `changed`, announced as a status.
fn changed_note() -> Json {
    json!({
        "el": "p",
        "a": { "class": "ui-changed", "data-changed": "", "role": "status" },
    })
}

/// The parts of a CodeEditor or a CodeView (records/console-design.md D105,
/// D108, D111, D112). An editor: its label; its frame, the gutter of the line
/// numbers and the markers' icons beside the code, which is the textarea that
/// holds the draft under an overlay of the same text that shows the markers'
/// ranges and, given lines of classed runs, the text in its classes' colors;
/// the note of a change under its draft, where it takes its first text from
/// the data; its hint, the body; and the list of its markers' messages below
/// it, in a group the IR's heading names, each a button that moves the caret
/// to its marker's range. A view: its label, naming its frame; the gutter
/// beside its lines, which show the classed runs and the marks and take the
/// focus to scroll; its caption, the body; the list of its markers. The
/// gutter and an editor's overlay are hidden from assistive technology, which
/// reads the textarea or the view's lines, described by the list's messages:
/// the list itself bears no name, which a description would read in place
/// of its items. Each part the runtime fills is marked `data-editor`, each
/// piece it clones a `<template>` of its own (D12, D33): a line, a run of a
/// class, a mark, a line of the gutter, an item of the list. Why not, when
/// the heading is no text known when the page is built.
fn code_parts(p: CodeParts, texts: &Map<String, Json>) -> Result<Vec<Json>, String> {
    let heading: String = match texts.get("heading") {
        Some(Json::Array(parts)) => parts
            .iter()
            .map(Json::as_str)
            .collect::<Option<String>>()
            .ok_or("its heading holds a placeholder, which no case fills")?,
        _ => return Err("it names no heading (`headingMessage`)".into()),
    };
    let own = |suffix: &str| json!([{ "path": 0, "s": suffix }]);
    let template = |part: &str, piece: Json| json!({ "el": "template", "a": { "data-editor": part }, "c": [piece] });
    let mut described = Vec::new();
    if p.hint.is_some() {
        described.extend([json!({ "path": 0, "s": "-hint" }), json!(" ")]);
    }
    described.push(json!({ "path": 0, "s": "-markers" }));
    let icon = json!({ "el": "span", "a": { "class": "ui-editor-icon", "data-editor": "icon" } });
    let gutter = json!({
        "el": "div",
        "a": { "class": "ui-editor-gutter", "aria-hidden": "true" },
        "c": [
            { "el": "div", "a": { "class": "ui-editor-sizer", "data-editor": "sizer" } },
            { "el": "div", "a": { "class": "ui-editor-numbers", "data-editor": "numbers" } },
            template("gutter", json!({
                "el": "div",
                "a": { "class": "ui-editor-gutter-line" },
                "c": [
                    { "el": "span", "a": { "class": "ui-editor-number", "data-editor": "number" } },
                    icon,
                ],
            })),
        ],
    });
    let pieces = [
        template(
            "line",
            json!({ "el": "div", "a": { "class": "ui-editor-line" } }),
        ),
        template(
            "run",
            json!({ "el": "span", "a": { "class": "ui-editor-run" } }),
        ),
        template(
            "mark",
            json!({ "el": "mark", "a": { "class": "ui-editor-mark" } }),
        ),
    ];
    let mut code = vec![if p.view {
        json!({
            "el": "div",
            "a": {
                "class": "ui-code-lines",
                "data-editor": "overlay",
                "tabindex": "0",
                "aria-describedby": Json::Array(described.clone()),
            },
        })
    } else {
        json!({
            "el": "div",
            "a": { "class": "ui-editor-overlay", "aria-hidden": "true", "data-editor": "overlay" },
        })
    }];
    code.extend(pieces);
    let mut kids = Vec::new();
    let mut frame = json!({ "class": "ui-editor-frame" });
    if p.view {
        kids.push(json!({
            "el": "p",
            "a": { "id": own("-label"), "class": "ui-code-label" },
            "c": [{ "t": p.label }],
        }));
        frame = json!({ "class": "ui-editor-frame", "role": "group", "aria-labelledby": own("-label") });
    } else {
        let mut input = json!({
            "el": "textarea",
            "a": {
                "id": own("-input"),
                "class": "ui-editor-input",
                "name": p.field.ok_or("it needs a form key (`field`)")?,
                "data-value": "text",
                "data-editor": "input",
                "wrap": "off",
                "spellcheck": "false",
                "autocomplete": "off",
                "autocapitalize": "off",
                "aria-describedby": Json::Array(described),
            },
        });
        // Its first text from the data and the note of a change under the
        // draft, filled with the label (D112).
        if let Some(first) = p.initial.clone() {
            let changed = texts
                .get("changed")
                .ok_or("it names no note of a change under its draft (`changedMessage`)")?;
            input["initial"] = first;
            input["messages"] = json!({ "changed": changed });
            input["label"] = p.label.clone();
        }
        code.push(input);
        kids.push(json!({ "el": "label", "a": { "for": own("-input") }, "c": [{ "t": p.label }] }));
    }
    // An editor that highlights draws its text in the overlay, the
    // textarea's own transparent above it (D111).
    let mut area = json!({ "class": "ui-editor-code" });
    if p.highlight && !p.view {
        area["data-highlight"] = json!("");
    }
    kids.push(json!({
        "el": "div",
        "a": frame,
        "c": [gutter, { "el": "div", "a": area, "c": code }],
    }));
    if p.initial.is_some() {
        kids.push(changed_note());
    }
    if let Some(hint) = p.hint {
        kids.push(
            json!({ "el": "p", "a": { "id": own("-hint"), "class": "ui-editor-hint" }, "c": hint }),
        );
    }
    kids.push(json!({
        "el": "div",
        "a": {
            "class": "ui-editor-markers",
            "role": "group",
            "aria-labelledby": own("-markers-heading"),
        },
        "c": [
            {
                "el": "p",
                "a": { "id": own("-markers-heading"), "class": "ui-editor-heading" },
                "c": [{ "t": heading }],
            },
            {
                "el": "ol",
                "a": { "id": own("-markers"), "class": "ui-editor-list", "data-editor": "list" },
            },
            template("marker", json!({
                "el": "li",
                "a": { "class": "ui-editor-item" },
                "c": [
                    icon,
                    {
                        "el": "button",
                        "a": { "type": "button", "class": "ui-editor-marker", "data-editor": "button" },
                    },
                ],
            })),
        ],
    }));
    Ok(kids)
}

/// The class attribute: the given names, then the variant.
fn class(base: &[Json], variant: &Option<Json>) -> Json {
    let mut parts: Vec<Json> = Vec::new();
    for (i, b) in base.iter().enumerate() {
        if i > 0 {
            parts.push(json!(" "));
        }
        parts.push(b.clone());
    }
    if let Some(v) = variant {
        if !parts.is_empty() {
            parts.push(json!(" "));
        }
        match v {
            Json::Array(items) => parts.extend(items.iter().cloned()),
            other => parts.push(other.clone()),
        }
    }
    parts_json(parts)
}

/// Staged nodes with each run of adjacent text nodes joined into one, whose
/// parts are joined as [`parts_json`] joins them.
fn merge_texts(nodes: Vec<Json>) -> Vec<Json> {
    let mut out = Vec::new();
    let mut parts: Option<Vec<Json>> = None;
    for node in nodes {
        match node.get("t") {
            Some(Json::Array(items)) => parts.get_or_insert_default().extend(items.iter().cloned()),
            Some(part) => parts.get_or_insert_default().push(part.clone()),
            None => {
                if let Some(p) = parts.take() {
                    out.push(json!({ "t": parts_json(p) }));
                }
                out.push(node);
            }
        }
    }
    if let Some(p) = parts {
        out.push(json!({ "t": parts_json(p) }));
    }
    out
}

/// Parts with adjacent texts joined; one text alone is that text.
fn parts_json(parts: Vec<Json>) -> Json {
    let mut out: Vec<Json> = Vec::new();
    for p in parts {
        match (out.last_mut(), &p) {
            (Some(Json::String(prev)), Json::String(next)) => prev.push_str(next),
            _ => out.push(p),
        }
    }
    match out.as_slice() {
        [] => json!(""),
        [Json::String(s)] => json!(s),
        _ => Json::Array(out),
    }
}

/// A link to a document of the site, named from the site's root directory
/// as a page's file is, an anchor of the page, or both:
/// `^(([A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.html)?(#[A-Za-z0-9_.-]*)?$`, the rule
/// `localPageLink` of `ui::Destination` as the runtime holds a live `href`
/// to it (`LOCAL_LINK`).
pub(crate) fn local_link(href: &str) -> bool {
    let (document, anchor) = match href.split_once('#') {
        Some((d, a)) => (d, Some(a)),
        None => (href, None),
    };
    let name = |b: u8| b.is_ascii_alphanumeric() || b == b'_' || b == b'-';
    let segment = |s: &str| !s.is_empty() && s.bytes().all(name);
    let html = |f: &str| f.strip_suffix(".html").is_some_and(segment);
    let document_ok = document.is_empty()
        || match document.rsplit_once('/') {
            None => html(document),
            Some((dirs, file)) => html(file) && dirs.split('/').all(segment),
        };
    let anchor_ok = anchor.is_none_or(|a| a.bytes().all(|b| name(b) || b == b'.'));
    document_ok && anchor_ok
}

/// A local link as the page at `root` below the site's root directory
/// writes it: a document of the site up `root`, an anchor of the page as
/// it is.
fn from_root(root: &str, href: &str) -> String {
    if href.is_empty() || href.starts_with('#') {
        href.to_string()
    } else {
        format!("{root}{href}")
    }
}

/// The tag of a staged element node.
fn tag_of(node: &Json) -> Option<&str> {
    node.get("el").and_then(Json::as_str)
}

/// The staged children of a node.
fn kids_of(node: &Json) -> &[Json] {
    node.get("c")
        .and_then(Json::as_array)
        .map_or(&[], Vec::as_slice)
}

/// The tags of a row's cells, through the items of expanded repetitions and
/// keyed calls; none when a cell is live (in a template) or a node is no
/// element.
fn cell_tags(nodes: &[Json]) -> Option<Vec<&str>> {
    let mut out = Vec::new();
    for n in nodes {
        match tag_of(n) {
            Some(tag) => out.push(tag),
            None if n.get("seg").is_some() => out.extend(cell_tags(kids_of(n))?),
            None => return None,
        }
    }
    Some(out)
}

/// Whether a row's staged cells are header cells, every one, known when the
/// page is built.
fn header_row(cells: &[Json]) -> bool {
    cell_tags(cells).is_some_and(|tags| !tags.is_empty() && tags.iter().all(|t| *t == "th"))
}

/// Gives every header cell of `nodes` the scope `scope`, also the cells of
/// expanded repetitions and of templates.
fn scope_headers(nodes: &mut [Json], scope: &str) {
    for n in nodes {
        let Some(node) = n.as_object_mut() else {
            continue;
        };
        match node.get("el").and_then(Json::as_str) {
            Some("th") => {
                let attributes = node.entry("a").or_insert_with(|| json!({}));
                attributes["scope"] = json!(scope);
            }
            Some(_) => {}
            None => {
                if let Some(Json::Array(kids)) = node.get_mut("c") {
                    scope_headers(kids, scope);
                }
            }
        }
    }
}

/// Whether a staged element `tag` stands in `nodes` or in their groups.
fn holds_tag(nodes: &[Json], tag: &str) -> bool {
    nodes.iter().any(|n| match tag_of(n) {
        Some(t) => t == tag,
        None => holds_tag(kids_of(n), tag),
    })
}

/// A table's staged children as its parts: the caption, when its first
/// child is one, the leading rows of header cells known when the page is
/// built as `thead`, and every other row, template or item as `tbody`; none
/// when a caption stands anywhere else.
fn table_parts(mut kids: Vec<Json>) -> Option<Vec<Json>> {
    let caption = (kids.first().and_then(tag_of) == Some("caption")).then(|| kids.remove(0));
    if holds_tag(&kids, "caption") {
        return None;
    }
    let head = kids
        .iter()
        .take_while(|k| tag_of(k) == Some("tr") && header_row(kids_of(k)))
        .count();
    let body = kids.split_off(head);
    let mut out: Vec<Json> = caption.into_iter().collect();
    if !kids.is_empty() {
        out.push(json!({ "el": "thead", "c": kids }));
    }
    if !body.is_empty() {
        out.push(json!({ "el": "tbody", "c": body }));
    }
    Some(out)
}

/// An external address, an absolute http or https URL: `^https?://`, a host
/// of dot-separated labels of letters, digits and `-`, an optional port of
/// 1 to 5 digits, then a path, query or fragment of URL characters, the rule
/// `externalLink` of `ui::Destination` as the runtime holds a live address
/// to it (`EXTERNAL_LINK`). No user name, no other scheme.
pub(crate) fn external_link(href: &str) -> bool {
    let Some(rest) = href
        .strip_prefix("https://")
        .or_else(|| href.strip_prefix("http://"))
    else {
        return false;
    };
    let (authority, tail) = rest.split_at(rest.find(['/', '?', '#']).unwrap_or(rest.len()));
    let (host, port) = match authority.split_once(':') {
        Some((host, port)) => (host, Some(port)),
        None => (authority, None),
    };
    let label =
        |l: &str| !l.is_empty() && l.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-');
    let port_ok =
        port.is_none_or(|p| (1..=5).contains(&p.len()) && p.bytes().all(|b| b.is_ascii_digit()));
    let tail_ok = tail
        .bytes()
        .all(|b| b.is_ascii_alphanumeric() || b"._~:/?#[]@!$&'()*+,;=%-".contains(&b));
    host.split('.').all(label) && port_ok && tail_ok
}

/// A code block's language, safe in a class: a letter or a digit, then at
/// most 31 letters, digits and `_+#.-` (rule codeLanguage).
pub(crate) fn code_language(language: &str) -> bool {
    let mut bytes = language.bytes();
    bytes.next().is_some_and(|b| b.is_ascii_alphanumeric())
        && language.len() <= 32
        && bytes.all(|b| b.is_ascii_alphanumeric() || b"_+#.-".contains(&b))
}

/// Each item of a collection in its own list item: every element and text,
/// and the items of each repetition, choice or query.
fn wrap_items(nodes: Vec<Json>) -> Vec<Json> {
    nodes
        .into_iter()
        .map(|mut node| {
            let obj = node.as_object_mut().expect("a node is an object");
            let groups = obj.contains_key("each")
                || obj.contains_key("if")
                || obj.contains_key("seg")
                || obj.contains_key("query");
            if groups {
                if let Some(Json::Array(kids)) = obj.remove("c") {
                    obj.insert("c".into(), Json::Array(wrap_items(kids)));
                }
                node
            } else {
                json!({ "el": "li", "c": [node] })
            }
        })
        .collect()
}

/// The path of a route as parts, literal text and whole-segment
/// placeholders, which must be fields of the use, and as its segments
/// (records/console-design.md D67): any relative path of spec
/// docs/routes.md §3's grammar, refused by name otherwise.
fn route_path(route: &Obj, fields: &[&str]) -> Result<(Json, Vec<Segment>), Refusal> {
    let path = route.req_text("path")?;
    let segments = routes::template(path).map_err(|problem| {
        route.refuse(
            INVALID_ROUTE,
            format!("the path `{path}`: {problem} (spec docs/routes.md §3)"),
        )
    })?;
    let mut parts = Vec::new();
    for (i, segment) in segments.iter().enumerate() {
        if i > 0 {
            parts.push(json!("/"));
        }
        match segment {
            Segment::Field(field) => {
                if !fields.contains(&field.as_str()) {
                    return Err(route.invalid(format!(
                        "the placeholder `{{{field}}}` is no field of its use"
                    )));
                }
                parts.push(json!({ "f": field }));
            }
            Segment::Name(name) => parts.push(json!(name)),
        }
    }
    Ok((parts_json(parts), segments))
}

/// The query parameters of a use's route with the values its arguments
/// bind (`.model/http.spec`): `[name, kind, value]` in the route's order,
/// `kind` the tagged value's kind (`text`, `nat`, `bool`) and `value` a
/// constant of the program or `{"f": field}`, a field of the use. A
/// parameter is bound once; one given twice is `bad-input` to the service.
fn query_parameters(
    route: &Obj,
    u: &Obj,
    key: &str,
    fields: &[&str],
) -> Result<Vec<Json>, Refusal> {
    let ir_route = route.name();
    let mut declared: Vec<(&str, &str, &str)> = Vec::new();
    for p in route.references("queryParameters")? {
        let p = route.ir().obj(p, "ui::Parameter")?;
        if !p.text("default")?.unwrap_or_default().is_empty() {
            return Err(p.invalid(NO_DEFAULT));
        }
        let name = p.req_text("name")?;
        let ty = p.req_text("valueType")?;
        let kind = match ty {
            "Text" => "text",
            "Natural" => "nat",
            "Bool" => "bool",
            other => {
                return Err(route.unsupported(format!(
                    "the query parameter `{name}` of type {other}: a query parameter is a Text, a \
                     Natural or a Bool"
                )));
            }
        };
        if !parameter_name(name) {
            return Err(route.invalid(format!(
                "the query parameter `{name}` is no parameter name ^[A-Za-z_][A-Za-z0-9_]*$: the \
                 service takes each argument of a query by its parameter's name, and a name \
                 `fact.<f>` as a fact, true or false, not as a tagged value"
            )));
        }
        if declared.iter().any(|(n, ..)| *n == name) {
            return Err(route.invalid(format!(
                "the query parameter `{name}` is declared twice; a parameter given twice is \
                 bad-input"
            )));
        }
        declared.push((name, kind, ty));
    }
    let mut bound: BTreeMap<&str, Json> = BTreeMap::new();
    for a in u.references("queryArguments")? {
        let a = u.ir().obj(a, "ui::Argument")?;
        let name = a.req_text("parameter")?;
        let Some(&(_, kind, ty)) = declared.iter().find(|(n, ..)| *n == name) else {
            return Err(a.invalid(format!(
                "query argument `{name}` of the use `{key}`: its route `{ir_route}` declares no \
                 query parameter `{name}`"
            )));
        };
        let at = || format!("query argument `{name}` of the use `{key}`");
        let value = match a.req_member("form")? {
            "Literal" => {
                let text = a.req_text("literal")?;
                if kind != "text" {
                    return Err(a.invalid(format!(
                        "{}: the text \"{text}\" is no {ty}, the type of the query parameter",
                        at()
                    )));
                }
                json!({ "v": text })
            }
            "Binding" => {
                let b = a.ir().obj(a.req_reference("value")?, "ui::Binding")?;
                let text = b.req_text("expression")?;
                let deps = b.texts("dependencies")?;
                let ast = expr::parse(text, &deps).map_err(|e| b.unsupported(e))?;
                match (ast, kind) {
                    (Ast::Path(p), _) if p.len() == 1 && fields.contains(&p[0].as_str()) => {
                        json!({ "f": p[0] })
                    }
                    (Ast::Path(_), _) => {
                        return Err(a.invalid(format!(
                            "{}: `{text}` is no field of the use and no constant",
                            at()
                        )));
                    }
                    (Ast::Text(s), "text") => json!({ "v": s }),
                    (Ast::Nat(n), "nat") => json!({ "n": n.to_string() }),
                    (Ast::Bool(v), "bool") => json!({ "v": v }),
                    (Ast::Text(_) | Ast::Nat(_) | Ast::Bool(_) | Ast::Member(_), _) => {
                        return Err(a.invalid(format!(
                            "{}: `{text}` is no {ty}, the type of the query parameter",
                            at()
                        )));
                    }
                    _ => {
                        return Err(a.unsupported(format!(
                            "{}: `{text}` is neither a constant nor a field of the use",
                            at()
                        )));
                    }
                }
            }
            other => return Err(a.unsupported(format!("the argument form {other}"))),
        };
        if bound.insert(name, value).is_some() {
            return Err(u.invalid(format!(
                "query argument `{name}` is given twice; a parameter given twice is bad-input"
            )));
        }
    }
    let mut out = Vec::new();
    for (name, kind, ty) in declared {
        let Some(value) = bound.remove(name) else {
            return Err(u.invalid(format!(
                "no argument for the query parameter `{name}` of type {ty} of its route \
                 `{ir_route}`"
            )));
        };
        out.push(json!([name, kind, value]));
    }
    Ok(out)
}

/// Whether `name` names a parameter of a query's signature, as the service
/// reads a URL parameter of `GET api/<c>/{id}/queries/{query}` (spec
/// `docs/e2e.md` §4, `docs/build.md` §5): an identifier. Any other name is
/// no argument of it; `fact.<f>` is a fact.
fn parameter_name(name: &str) -> bool {
    let mut chars = name.chars();
    chars
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
        && chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
}

/// The fields of a use whose values its query parameters take.
fn query_fields(http_use: &Json) -> Vec<String> {
    http_use["query"]
        .as_array()
        .into_iter()
        .flatten()
        .filter_map(|q| q[2]["f"].as_str().map(String::from))
        .collect()
}

fn placeholders(http_use: &Json) -> Vec<String> {
    match &http_use["path"] {
        Json::Array(parts) => parts
            .iter()
            .filter_map(|p| p["f"].as_str().map(String::from))
            .collect(),
        _ => Vec::new(),
    }
}

fn body_inputs(http_use: &Json) -> Vec<String> {
    http_use["body"]
        .as_array()
        .into_iter()
        .flatten()
        .filter(|m| m[1] != "empty")
        .filter_map(|m| m[0].as_str().map(String::from))
        .collect()
}

/// A build-time value as a refusal names it.
fn described(v: &PVal) -> String {
    match v {
        PVal::Text(s) => format!("the text \"{s}\""),
        PVal::Nat(n) => format!("the natural {n}"),
        PVal::Bool(b) => format!("the Boolean {b}"),
        PVal::Member(m) => format!("the member {m}"),
        PVal::Absent => "no value".into(),
        PVal::List(_) | PVal::Record(_) => "a list or a record".into(),
    }
}

/// A build-time scalar as a literal of the program.
fn literal(v: &PVal) -> Option<Json> {
    Some(match v {
        PVal::Absent => json!({ "none": true }),
        PVal::Text(s) => json!({ "v": s }),
        PVal::Bool(b) => json!({ "v": b }),
        PVal::Nat(n) => json!({ "n": n.to_string() }),
        PVal::Member(m) => json!({ "m": m }),
        PVal::List(_) | PVal::Record(_) => return None,
    })
}

/// A parsed expression resolved in `scope`: a constant where every operand
/// is known at build time, else an expression of the program.
fn resolve(ast: &Ast, scope: &Scope) -> Result<Staged, String> {
    Ok(match ast {
        Ast::Path(path) => {
            let root = &path[0];
            match lookup(&scope.env, root) {
                None => {
                    return Err(format!(
                        "`{root}` names nothing in scope in {}",
                        scope.component
                    ));
                }
                Some(Bound::Value(v)) => {
                    let mut at = v.clone();
                    for (i, field) in path[1..].iter().enumerate() {
                        at = match at {
                            PVal::Absent => PVal::Absent,
                            PVal::Record(fields) => match fields.get(field) {
                                Some(v) => v.clone(),
                                None => {
                                    return Err(format!(
                                        "`{}` has no field `{field}`",
                                        path[..=i].join(".")
                                    ));
                                }
                            },
                            _ => {
                                return Err(format!(
                                    "`{}` is no record, so it has no field `{field}`",
                                    path[..=i].join(".")
                                ));
                            }
                        };
                    }
                    Staged::Const(at)
                }
                Some(Bound::Live(e)) => {
                    if path.len() == 1 {
                        Staged::Live(e.clone())
                    } else if let Some(Json::Array(p)) = e.get("p") {
                        let mut p = p.clone();
                        p.extend(path[1..].iter().map(|f| json!(f)));
                        Staged::Live(json!({ "p": p }))
                    } else {
                        return Err(format!("`{root}` is bound to an expression without fields"));
                    }
                }
            }
        }
        Ast::Text(s) => Staged::Const(PVal::text(s)),
        Ast::Nat(n) => Staged::Const(PVal::Nat(*n)),
        Ast::Bool(b) => Staged::Const(PVal::Bool(*b)),
        Ast::Member(m) => Staged::Const(PVal::Member(m.clone())),
        Ast::Eq(a, b) | Ast::Ne(a, b) => {
            let eq = matches!(ast, Ast::Eq(..));
            let (a, b) = (resolve(a, scope)?, resolve(b, scope)?);
            match (a, b) {
                (Staged::Const(a), Staged::Const(b)) => {
                    let same = a.same(&b);
                    Staged::Const(from_truth(if eq { same } else { same.map(|s| !s) }))
                }
                (a, b) => Staged::Live(json!({
                    (if eq { "eq" } else { "ne" }): [live(a)?, live(b)?]
                })),
            }
        }
        Ast::And(a, b) | Ast::Or(a, b) => {
            let is_and = matches!(ast, Ast::And(..));
            let (a, b) = (resolve(a, scope)?, resolve(b, scope)?);
            match (a, b) {
                (Staged::Const(a), Staged::Const(b)) => Staged::Const(from_truth(if is_and {
                    expr::and(a.truth(), b.truth())
                } else {
                    expr::or(a.truth(), b.truth())
                })),
                (a, b) => Staged::Live(json!({
                    (if is_and { "and" } else { "or" }): [live(a)?, live(b)?]
                })),
            }
        }
        Ast::Not(a) => match resolve(a, scope)? {
            Staged::Const(a) => Staged::Const(from_truth(a.truth().map(|t| !t))),
            a => Staged::Live(json!({ "not": live(a)? })),
        },
    })
}

fn live(s: Staged) -> Result<Json, String> {
    match s {
        Staged::Live(e) => Ok(e),
        Staged::Const(v) => {
            literal(&v).ok_or_else(|| "a build-time list or record beside a live value".into())
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_local_link_is_a_document_of_the_site_or_an_anchor_of_the_page() {
        for (href, local) in [
            ("index.html", true),
            ("guide.html#start", true),
            ("#top", true),
            ("", true),
            ("docs/guide.html", true),
            ("docs/a-b/c_d.html#e.f", true),
            ("https://example.org", false),
            ("mailto:someone@example.org", false),
            ("//example.org/index.html", false),
            ("/index.html", false),
            ("docs//guide.html", false),
            ("docs/", false),
            ("../index.html", false),
            ("./index.html", false),
            ("docs.v2/guide.html", false),
            ("docs/.html", false),
            (".html", false),
            ("a.html#b#c", false),
        ] {
            assert_eq!(local_link(href), local, "{href}");
        }
    }

    #[test]
    fn a_local_link_is_written_from_the_page_s_directory() {
        assert_eq!(from_root("", "guide.html"), "guide.html");
        assert_eq!(from_root("../", "index.html"), "../index.html");
        assert_eq!(
            from_root("../../", "docs/guide.html#top"),
            "../../docs/guide.html#top"
        );
        assert_eq!(from_root("../", "#top"), "#top");
        assert_eq!(from_root("../", ""), "");
    }

    #[test]
    fn a_code_language_is_a_name_safe_in_a_class() {
        for (language, safe) in [
            ("rust", true),
            ("c++", true),
            ("c#", true),
            ("objective-c", true),
            ("vb.net", true),
            ("shell_session", true),
            ("TypeScript", true),
            ("x".repeat(32).as_str(), true),
            ("x".repeat(33).as_str(), false),
            ("", false),
            ("-rust", false),
            ("rust lang", false),
            ("rust\"", false),
            ("<b>", false),
            ("ruby/rails", false),
            ("é", false),
        ] {
            assert_eq!(code_language(language), safe, "{language}");
        }
    }

    #[test]
    fn an_external_address_is_an_absolute_http_or_https_url() {
        for (href, external) in [
            ("https://example.org", true),
            ("http://example.org/", true),
            (
                "https://docs.example.org:8443/guide/a-b_c.html?q=1&r=%20#top",
                true,
            ),
            ("https://example.org/a(b)!$'*+,;=~@:[x]", true),
            ("https://", false),
            ("https://example..org", false),
            ("https://.example.org", false),
            ("https://user@example.org", false),
            ("https://example.org:123456", false),
            ("https://example.org:", false),
            ("https://exa mple.org", false),
            ("https://example.org/a b", false),
            ("https://example.org/\"x\"", false),
            ("https://example.org/<x>", false),
            ("https://example.org\\x", false),
            ("HTTPS://example.org", false),
            ("ftp://example.org", false),
            ("javascript:alert(1)", false),
            ("//example.org", false),
            ("guide.html", false),
        ] {
            assert_eq!(external_link(href), external, "{href}");
        }
    }
}
