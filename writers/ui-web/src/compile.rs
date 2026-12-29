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
//!   "submit"?: action, "changes"?: true, "press"?: action, "local"?: var, "present"?: var,
//!   "add"?: var, "remove"?: {"of": var, "key": expr}, "messages"?:
//!   messages, "label"?: parts, "marks"?: {"current"?: expr, "enabled"?:
//!   expr, "taken"?: expr, "maybe"?: expr, "failing"?: expr}, "editor"?:
//!   editor, "fragments"?: [text], "names"?: parts}` (`marks`: the live marks
//!   of a Graph's SVG, records/console-design.md D121, D123, D168;
//!   `changes`: a form that sends its submission as the person changes an
//!   entry, records/page-decisions.md D246;
//!   `fragments`: IDs of places at the start of the element, D218; `names`: a
//!   live text whose names the runtime writes as code, D237),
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
//!   `{"dec": numeral}` (a decimal's canonical numeral) and `{"dur":
//!   digits}` (a duration's milliseconds, records/console-design.md D148),
//!   `{"m": member}`, `{"none": true}`, `{"eq" | "ne" | "and" | "or": [a, b]}`,
//!   `{"not": e}`, `{"istrue": e}`, `{"count": e}` (the number of items of
//!   a list or entries of a map, records/console-design.md D140),
//!   `{"count": [e, x]}` (the number of items equal to `x` of the list
//!   the path `e` reads, which reads its further fields in each item of a
//!   list, D178; with `of` as a comparison has),
//!   `{"lt" | "le" | "gt" | "ge": [a, b]}` (an ordering, D141); a
//!   comparison of a decimal or a duration names that kind, `"of":
//!   "decimal" | "duration"`, which the runtime reads both sides as (D148).
//! - local state (records/console-design.md D77, D78): an entry control's
//!   element binds `local`, a record of the runtime's own whose field
//!   `present` tells whether an optional value is given and `items` lists
//!   the keys of a list's entries; the checkbox of an OptionalField binds
//!   `present` to set it, a list's Add button `add` (the local state) to
//!   append a new key, and an entry's Remove button `remove` (`{"of": var,
//!   "key": expr}`) to take its key out.
//! - editor (records/console-design.md D129 to D135): `{"markers"?: expr,
//!   "lines"?: expr, "file"?: expr, "tab"?: bool, "view"?: true}` on the
//!   element of a CodeEditor or a CodeView, the live lists of the markers it
//!   draws and of the lines of classed runs it shows, the file whose markers
//!   it draws, an editor's Tab key and a view's mark; its parts are elements
//!   and `<template>`s of the writer, marked `data-editor`, which the
//!   runtime clones and fills.
//! - initial (D136, D244): an expression on the input of a TextField or the
//!   textarea of a CodeEditor, the text of the data its draft takes until
//!   the person edits it, or on the fieldset of a Choice, the value of the
//!   option it takes until the person chooses, beside the `messages`
//!   (`changed`) and the `label`; the field's wrapper, or the fieldset, is
//!   marked `data-draft` and holds the note.
//! - action: `{"use": name, "args": {parameter: expr}, "exclusive": bool}`.
//! - use: `{"method", "path": [text | {"f": field}], "query"?: [[name,
//!   "text" | "nat" | "bool", expr | {"f": field}]], "body": [[member,
//!   "empty" | "record" | "value"]], "answer", "refresh"?, "after", "timeout"?,
//!   "unread"?, "values"?}`: `values` is `spec-model/2` for a use whose
//!   `ui::HttpUse.values` is SpecModel2, left out for spec-model/1.
//!   `"page": true` marks the use the page answers itself (D212).

use std::cell::{Cell, RefCell};
use std::cmp::Ordering;
use std::collections::{BTreeMap, BTreeSet};
use std::rc::Rc;

use serde_json::{Map, Value as Json, json};
use spec_model::TypeRef;

use crate::Refusal;
use crate::answer::Answers;
use crate::declared;
use crate::diagram;
use crate::expr::{self, Ast, NO_ABSENT, PVal, from_truth};
use crate::figure;
use crate::images::Picture;
use crate::markdown;
use crate::messages;
use crate::model::{Ir, Obj};
use crate::records::{self, NO_UNKNOWN, Unread};
use crate::ring::Shape;
use crate::routes::{self, FrontEnd, INVALID_ROUTE, Segment, held};
use crate::run::Runs;
use crate::stage::{self, Ground};
use crate::types;
use spec_protocol::BinaryFile;

/// Calls nest at most this deep; a component that calls itself is refused.
const MAX_DEPTH: usize = 64;

/// The controls whose children are the template of an entry: an option's
/// one entry, which the page shows while it holds a value, a list's
/// entries, one per item, and a map's, one per key and value
/// (records/console-design.md D77 to D79).
const ENTRIES: [&str; 3] = ["OptionalField", "ListField", "MapField"];

/// The type of the markers a CodeEditor draws (records/console-design.md
/// D129): a list of `ui::Marker` (`.model/editor.spec`), or of a record type
/// of the same fields.
const MARKERS: &str = "List<ui::Marker>";

/// The type of the lines a CodeView shows and a CodeEditor highlights
/// (records/console-design.md D135): a list of `ui::CodeLine`, or of a
/// record type of the same fields.
const LINES: &str = "List<ui::CodeLine>";

/// The bindings of a CodeEditor's or a CodeView's element (D129 to D136).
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

/// The element kinds that hold runs (`.model/ir.spec`): each of them no
/// children, but those of [`HOLDS_EITHER`].
const HOLDS_RUNS: [&str; 11] = [
    "Text",
    "Heading",
    "ListItem",
    "Quote",
    "HeaderCell",
    "Cell",
    "Caption",
    "Bar",
    "RingPart",
    "DescriptionTerm",
    "DescriptionDetails",
];

/// The element kinds that hold runs or children, not both
/// (records/console-design.md D143, D215).
const HOLDS_EITHER: [&str; 3] = ["Cell", "ListItem", "DescriptionDetails"];

/// The landmarks of a page (records/console-design.md D106): the roles of a
/// container written as its banner, its content information, its main
/// content and a set of links, each with its tag.
const LANDMARKS: [(&str, &str); 4] = [
    ("Header", "header"),
    ("Footer", "footer"),
    ("Main", "main"),
    ("Navigation", "nav"),
];

/// The element kinds of a document's blocks (records/console-design.md D52
/// to D54, D111), whose kind is their semantics: they take no role, and of
/// them a Table alone takes a label (D228).
const DOCUMENT: [&str; 13] = [
    "OrderedList",
    "UnorderedList",
    "ListItem",
    "Quote",
    "Table",
    "TableRow",
    "HeaderCell",
    "Cell",
    "Caption",
    "DescriptionList",
    "DescriptionGroup",
    "DescriptionTerm",
    "DescriptionDetails",
];

/// A compiled page: its nodes, the HTTP uses they name and the declared
/// types of those uses' answers ([`crate::answer`]).
pub(crate) struct Program {
    pub(crate) root: Vec<Json>,
    /// The entries of the live program's `runs`: the programs the page
    /// runs, by the index its scopes, actions and bases name them
    /// (records/run-host-design.md §4.1).
    pub(crate) runs: Vec<Json>,
    /// The instances of those runs, in the same order.
    pub(crate) run_instances: Vec<String>,
    pub(crate) uses: BTreeMap<String, Json>,
    pub(crate) types: BTreeMap<String, Json>,
    /// Whether the page holds its Main (D106), so its root is no `main`.
    pub(crate) main: bool,
    /// Whether the page holds its own Header (D106), and whether that holds
    /// its Brand (D118), which an overlay's brand fills.
    pub(crate) header: bool,
    pub(crate) brand: bool,
    /// Whether a use exchanges values of spec-model/2 (`ui::HttpUse.values`).
    pub(crate) model2: bool,
    /// Whether the page draws a graph known at run time alone, which the
    /// runtime places with ui-layout's wasm module (D125, D165).
    pub(crate) live_graph: bool,
}

/// The brand of a branding overlay as a page's Brand shows it (D118): its
/// name, and the address of its logo from the page, when it has one.
pub(crate) struct BrandFill {
    pub(crate) name: String,
    pub(crate) logo: Option<String>,
}

/// What a name is bound to: a value known when the page is built, an
/// expression of the program, or the parts of a message whose placeholders
/// the runtime fills from live values, such as a field of a row, which a
/// text run or an accessible name shows (records/console-design.md D146).
#[derive(Clone)]
enum Bound {
    Value(PVal),
    Live(Json),
    Parts(Vec<Json>),
}

/// A name in scope: what it is bound to and its declared type, when the
/// model gives one ([`crate::types`]). `stored` is set where what the name
/// is bound to holds a value of the model's records (D170): it names the
/// argument of the page that gives the records, which a refusal names
/// (D172).
struct Frame {
    name: String,
    bound: Bound,
    ty: Option<TypeRef>,
    stored: Option<Rc<str>>,
    parent: Env,
}

type Env = Option<Rc<Frame>>;

fn bind(env: &Env, name: &str, bound: Bound, ty: Option<TypeRef>) -> Env {
    bind_stored(env, name, bound, ty, None)
}

/// [`bind`] for a name whose value holds a value of the model's records
/// where `stored` names the argument of the page that gives them.
fn bind_stored(
    env: &Env,
    name: &str,
    bound: Bound,
    ty: Option<TypeRef>,
    stored: Option<Rc<str>>,
) -> Env {
    Some(Rc::new(Frame {
        name: name.to_string(),
        bound,
        ty,
        stored,
        parent: env.clone(),
    }))
}

/// The reads of the model's records while one page is compiled
/// (records/console-design.md D172): how often a binding or a message read
/// a name bound to a value of them, and the argument of the page that gave
/// the records of the last read. What is composed between two counts holds
/// a value of the records when the counts differ: a value reaches a text
/// by a name alone, and a name bound to a value composed from such names
/// is itself bound as one ([`bind_stored`]).
#[derive(Default)]
struct Reads {
    count: Cell<u64>,
    through: RefCell<Option<Rc<str>>>,
}

impl Reads {
    fn count(&self) -> u64 {
        self.count.get()
    }

    /// The argument of the page whose records a name read last since the
    /// count was `before`; none when no name read any since.
    fn since(&self, before: u64) -> Option<Rc<str>> {
        if self.count.get() == before {
            None
        } else {
            self.through.borrow().clone()
        }
    }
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

/// The content a call gives one slot, with the scope it was written in.
#[derive(Clone)]
struct Fill {
    scope: Scope,
    bodies: Vec<String>,
}

/// What a body sees by its names: the component's arguments and the items
/// and scopes around it, and the slot fills of the call. `reads` is the
/// page's count of reads of the model's records, one for every scope of a
/// page (D172).
#[derive(Clone)]
struct Scope {
    env: Env,
    component: String,
    declared: Rc<BTreeSet<String>>,
    slots: Rc<BTreeMap<String, Fill>>,
    depth: usize,
    reads: Rc<Reads>,
}

impl Scope {
    /// What `name` is bound to, read for its value by a binding or a
    /// message: a read of a name bound to a value of the model's records
    /// is counted (D172).
    fn read(&self, name: &str) -> Option<&Bound> {
        let frame = frame(&self.env, name)?;
        if let Some(through) = &frame.stored {
            self.reads.count.set(self.reads.count.get() + 1);
            *self.reads.through.borrow_mut() = Some(through.clone());
        }
        Some(&frame.bound)
    }
}

/// What an element's position gives it, through calls and slots: the
/// control it is directly inside of, whether it is live, the live
/// repetition keyed by position it is in, if any, whether it is inside a
/// link or a button, which holds no link, the landmark it is inside of
/// (D106), whether it is inside of a log, which scrolls as one box (D228),
/// the use the form it is inside of submits to (D145), the facets that the
/// filters of its Filtered choose by, if it is in one, and whether a live
/// repetition in there repeats it (D187).
#[derive(Clone, Default)]
struct Place {
    parent: Option<Parent>,
    live: bool,
    by_position: Option<String>,
    interactive: bool,
    landmark: Option<&'static str>,
    log: bool,
    form: Option<Rc<FormUse>>,
    filtered: Option<Rc<RefCell<BTreeSet<String>>>>,
    repeated: bool,
}

/// The use a form submits to, and whether it exchanges values of
/// spec-model/2 (`ui::HttpUse.values`, D144), which the controls in the form
/// see: an IntegerField sends a value spec-model/1 has not (D145).
struct FormUse {
    name: String,
    model2: bool,
}

#[derive(Clone)]
enum Parent {
    /// The tab set; `placed` tells whether its first tab is placed.
    Tabs(Rc<Cell<bool>>),
    /// The choice: whether an option is required, and whether it is a list
    /// that opens (records/page-decisions.md D247).
    Choice { required: Json, opens: bool },
    /// An ordered or unordered list, which holds list items.
    List,
    /// A table, which holds its caption and its rows.
    Table,
    /// A row of a table, which holds header cells and cells.
    Row,
    /// A bar list, which holds bars (D107).
    Bars,
    /// A ring or a strip, which holds its parts (D181, D238).
    Ring,
    /// A description list, which holds description groups (D111).
    Descriptions,
    /// A description group, which holds a term and its details.
    DescriptionGroup,
    /// A disclosure, whose first part may be its summary (D186).
    Disclosure,
    /// The summary of a disclosure, which holds texts and pictures.
    Summary,
    /// A filter; `placed` tells whether its first option is placed (D187).
    Filter(Rc<Cell<bool>>),
}

impl Parent {
    /// What a parent of a document's structure holds, when it holds
    /// elements of given kinds only: a list its list items, a table its
    /// caption and rows, a row its cells, a description list its groups,
    /// a group its terms and details.
    fn holds(&self) -> Option<(&'static str, &'static [&'static str])> {
        match self {
            Parent::List => Some(("a list", &["ListItem"])),
            Parent::Table => Some(("a table", &["Caption", "TableRow"])),
            Parent::Row => Some(("a row", &["HeaderCell", "Cell"])),
            Parent::Bars => Some(("a bar list", &["Bar"])),
            Parent::Ring => Some(("a ring or a strip", &["RingPart"])),
            Parent::Descriptions => Some(("a description list", &["DescriptionGroup"])),
            Parent::DescriptionGroup => Some((
                "a description group",
                &["DescriptionTerm", "DescriptionDetails"],
            )),
            Parent::Summary => Some(("a summary", &["Text", "Heading", "Image"])),
            Parent::Tabs(_) | Parent::Choice { .. } | Parent::Disclosure | Parent::Filter(_) => {
                None
            }
        }
    }
}

/// The nodes of a page's Brand that an overlay's brand fills (D118): its
/// logo, decorative beside its name, then its name. Apart from the element's
/// compile, whose frame each level of a page's nesting takes.
#[inline(never)]
fn brand_nodes(fill: &BrandFill) -> Vec<Json> {
    let mut kids = Vec::new();
    if let Some(src) = &fill.logo {
        let mut logo = El::new("img", None);
        logo.attr("class", json!("ui-brand-logo"));
        logo.attr("src", json!(src));
        logo.attr("alt", json!(""));
        kids.push(logo.json());
    }
    let mut name = El::new("span", None);
    name.attr("class", json!("ui-brand-name"));
    name.kids = vec![json!({ "t": fill.name })];
    kids.push(name.json());
    kids
}

/// What an element of `kind` holds: a kind of [`HOLDS_EITHER`] and a link
/// (records/console-design.md D203) runs or children, not both; another kind
/// of [`HOLDS_RUNS`] its runs and no children; every other kind children and
/// no runs. Apart from the element's compile, whose frame each level of a
/// page's nesting takes.
#[inline(never)]
fn holds(el: &Obj, kind: &str, text: bool, children: bool) -> Result<(), Refusal> {
    let runs = HOLDS_RUNS.contains(&kind);
    if text && kind != "Link" && !runs {
        return Err(el.invalid(format!("a {kind} holds no text")));
    }
    let either = kind == "Link" || HOLDS_EITHER.contains(&kind);
    if either && text && children {
        return Err(el.invalid(format!("a {kind} holds runs or children, not both")));
    }
    if runs && !either && children {
        return Err(el.invalid(format!("a {kind} holds runs, not children")));
    }
    Ok(())
}

/// The past of a figure (records/console-design.md D219): its line, or the
/// expression of the points the runtime draws it of.
enum Past {
    Known(crate::line::Line),
    Live(Json),
}

/// Refuses a figure anywhere but in a Cell, two in one, one beside what the
/// Cell holds (`filled`), and what belongs to a figure without one
/// (records/console-design.md D222).
fn figure_place(el: &Obj, kind: &str, filled: bool) -> Result<(), Refusal> {
    let given = ["number", "duration", "total"].map(|name| el.has(name));
    let figures = given.into_iter().filter(|g| *g).count();
    Err(el.invalid(if figures > 0 && kind != "Cell" {
        "a figure (`number`, `duration`, `total`) belongs to a Cell"
    } else if figures > 1 {
        "a Cell shows one figure: a `number`, a `duration` or the `total` of its column"
    } else if figures > 0 && filled {
        "a Cell that shows a figure holds no text and no children"
    } else if (el.has("unit") || el.has("digits")) && !(given[0] || given[2]) {
        "`unit` and `digits` belong to a `number` or a `total`"
    } else if el.bool("sorts")?.unwrap_or(false) && kind != "HeaderCell" {
        "`sorts` belongs to a HeaderCell"
    } else {
        return Ok(());
    }))
}

/// What a Time shows (records/console-design.md D221): its text and how long
/// that is in milliseconds, or the times the runtime says.
enum Spoken {
    Text(String, Option<u64>),
    Live(Json),
}

/// The text of a message of a live program, its placeholders `names` filled
/// with `values`.
pub(crate) fn filled(parts: &Json, names: &[&str], values: &[String]) -> String {
    let value = |p: &Json| {
        let at = names.iter().position(|n| p["ph"] == *n);
        values[at.expect("a placeholder the message may hold")].as_str()
    };
    let parts = parts.as_array().expect("the parts of a message");
    parts
        .iter()
        .map(|p| p.as_str().unwrap_or_else(|| value(p)))
        .collect()
}

/// What a Table or a Collection without a row or an entry says (D225): its
/// message `empty`, unless it has none or an empty one.
fn said_empty(texts: &Map<String, Json>) -> Option<String> {
    let text = filled(texts.get("empty")?, &[], &[]);
    (!text.is_empty()).then_some(text)
}

/// Bare text runs that are all an element holds lie in it as its own runs
/// would: without the `span` that keeps them one node beside others (D215).
fn unwrapped(mut kids: Vec<Json>) -> Vec<Json> {
    if let [Json::Object(only)] = kids.as_mut_slice()
        && only.len() == 2
        && only.get("el").is_some_and(|el| el == "span")
        && let Some(Json::Array(runs)) = only.get_mut("c")
    {
        return std::mem::take(runs);
    }
    kids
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
    /// The name of the page being compiled, which a refusal of a value of
    /// the model's records names (records/console-design.md D170).
    page: String,
    /// The way up from the page's directory to the site's root directory:
    /// `""`, or `../` once per directory (records/console-design.md D58).
    root: String,
    /// The page's file from the site's root directory, which a link to the
    /// page itself is known by (records/console-design.md D180).
    file: String,
    /// The paths of the front end ui-web writes, which no call takes.
    front: &'i FrontEnd,
    /// The pictures of the model's Images, by resource instance
    /// (records/console-design.md D161).
    pictures: &'i BTreeMap<String, Picture>,
    /// The resource bytes carried by the writer request (markdown documents, etc.).
    resources: &'i [BinaryFile],
    /// Whether the page is written as a single file, whose raster images
    /// are data URLs (D104, D161).
    single: bool,
    vars: usize,
    uses: BTreeMap<String, Json>,
    /// For each use, its route's instance, the segments of its path and the
    /// use's fields.
    paths: BTreeMap<String, (String, Vec<Segment>, Vec<String>)>,
    use_names: BTreeMap<String, String>,
    answers: Answers,
    /// The page's Main, once the compile met it (D106).
    main: bool,
    /// Whether a use exchanges values of spec-model/2.
    model2: bool,
    /// Whether the page draws a graph known at run time alone (D165).
    live_graph: bool,
    /// The refusal of the first Header or Footer, should the page hold no
    /// Main: the page's own `main` would hold it, where it is no landmark.
    outside_main: Option<Refusal>,
    /// The page's Header and its Brand, once the compile met them (D118).
    header: bool,
    brand: bool,
    /// The overlay's brand, which fills the page's Brand.
    fill: Option<&'i BrandFill>,
    /// What the page gives its Stages (D236).
    ground: Option<&'i Ground<'i>>,
    /// The digest of the request the page is written for, which an entry's
    /// parameter of type `ui::Model` shows (records/console-design.md D171);
    /// none when the writer is called on a model without a request.
    digest: Option<&'i str>,
    /// The form scope and the submission a call of a form binds, which the
    /// root element of its body takes (records/console-design.md D142).
    forward: Option<Box<Forward>>,
    /// The action a call of a button binds on Press, which the root element
    /// of its body takes (records/run-host-design.md §3.1).
    press: Option<Json>,
    /// The program runs of the model (records/run-host-design.md §4.1).
    runs: Option<&'i Runs>,
    /// The runs the page names, by instance, in the order it names them:
    /// each an index of the live program's `runs`.
    page_runs: Vec<String>,
}

/// What a call of a form gives the form its body is (D142): the name of its
/// scope, the variable the live program binds it to, and the action it
/// submits, resolved where the call stands with the scope in reach.
struct Forward {
    name: String,
    var: String,
    submit: Json,
    /// Whether the form sends itself as an entry changes (D246).
    changes: bool,
}

impl<'m, 'i> Compiler<'m, 'i> {
    /// A compiler of a page whose file lies `root` below the site's root
    /// directory, beside the files `front` of the front end, its Images
    /// showing `pictures`, written into a single file when `single`.
    pub(crate) fn new(
        ir: &'i Ir<'m>,
        root: &str,
        front: &'i FrontEnd,
        pictures: &'i BTreeMap<String, Picture>,
        resources: &'i [BinaryFile],
        single: bool,
    ) -> Self {
        Compiler {
            ir,
            page: String::new(),
            root: root.to_string(),
            file: String::new(),
            front,
            pictures,
            resources,
            single,
            vars: 0,
            uses: BTreeMap::new(),
            paths: BTreeMap::new(),
            use_names: BTreeMap::new(),
            answers: Answers::default(),
            main: false,
            model2: false,
            live_graph: false,
            outside_main: None,
            header: false,
            brand: false,
            fill: None,
            ground: None,
            digest: None,
            forward: None,
            press: None,
            runs: None,
            page_runs: Vec::new(),
        }
    }

    /// The compiler with what the page gives its Stages
    /// (records/console-design.md D236).
    pub(crate) fn with_ground(mut self, ground: &'i Ground<'i>) -> Self {
        self.ground = Some(ground);
        self
    }

    /// The compiler with the digest `digest` of the writer's request, the
    /// digest of the model the page is built from (D171).
    pub(crate) fn with_digest(mut self, digest: Option<&'i str>) -> Self {
        self.digest = digest;
        self
    }

    /// The compiler with the program runs `runs` of the model, which the
    /// page's Program scopes, run actions and bases name
    /// (records/run-host-design.md §4.1).
    pub(crate) fn with_runs(mut self, runs: &'i Runs) -> Self {
        self.runs = Some(runs);
        self
    }

    /// The index in the page's `runs` of the program run `instance`, which
    /// the page names from here on.
    fn run_index(&mut self, instance: &str, at: &Obj) -> Result<usize, Refusal> {
        if let Some(i) = self.page_runs.iter().position(|r| r == instance) {
            return Ok(i);
        }
        let known = self
            .runs
            .is_some_and(|r| r.by_instance.contains_key(instance));
        if !known {
            return Err(at.invalid(format!(
                "the program run `{instance}` is no run the writer read"
            )));
        }
        self.page_runs.push(instance.to_string());
        Ok(self.page_runs.len() - 1)
    }

    /// The compiler with the brand `fill` of a branding overlay, which fills
    /// the page's Brand (D118).
    pub(crate) fn with_brand(mut self, fill: Option<&'i BrandFill>) -> Self {
        self.fill = fill;
        self
    }

    /// The program of the page `page`: its entry's parameters bound to the
    /// page's arguments, plain values known when the page is built and the
    /// records of the model (D170), a parameter of type `ui::Service` to the
    /// value `service` gives, and one of type `ui::Model` to the model the
    /// page is built from (D171).
    pub(crate) fn page(
        mut self,
        page: &Obj<'m, 'i>,
        service: &mut dyn FnMut() -> Result<PVal, Refusal>,
    ) -> Result<Program, Refusal> {
        let ir = self.ir;
        self.page = page.name().to_string();
        self.file = page.req_text("file")?.to_string();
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
            } else if ty == "ui::Model" {
                if let Some(arg) = given.get(name) {
                    return Err(arg.invalid(format!(
                        "argument `{name}` of the page `{}`: the parameter `{name}` of type \
                         ui::Model takes the model the page is built from, no argument",
                        page.name()
                    )));
                }
                self.built_from(page, name, symbol)?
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
            // A parameter the page gives the model's records is bound as
            // one: a read of its name is counted (D172).
            let stored = match given.get(name) {
                Some(arg) => matches!(arg.req_member("form")?, "Record" | "Instances" | "Declared"),
                None => false,
            };
            env = bind_stored(
                &env,
                name,
                Bound::Value(value),
                types::parse(ty),
                stored.then(|| Rc::from(name)),
            );
        }
        let scope = Scope {
            env,
            component: symbol.to_string(),
            declared: Rc::new(self.declared_slots(&entry)?),
            slots: Rc::new(BTreeMap::new()),
            depth: 0,
            reads: Rc::new(Reads::default()),
        };
        let root = self.body(entry.req_reference("body")?, &scope, &Place::default())?;
        if !self.main
            && let Some(refusal) = self.outside_main
        {
            return Err(refusal);
        }
        self.bases(page)?;
        let runs = match self.runs {
            Some(all) => self
                .page_runs
                .iter()
                .map(|r| all.by_instance[r].json.clone())
                .collect(),
            None => Vec::new(),
        };
        Ok(Program {
            root,
            runs,
            run_instances: self.page_runs,
            uses: self.uses,
            types: self.answers.types,
            main: self.main,
            header: self.header,
            brand: self.brand,
            model2: self.model2,
            live_graph: self.live_graph,
        })
    }

    /// The value of the entry's parameter `name` of type `ui::Model`
    /// (records/console-design.md D171): the model the page is built from,
    /// which has its digest alone, the digest the writer's request carries
    /// (spec-plugin/3 `WriterRequest.digest`). The writer computes none
    /// beside it; called on a model without a request, it shows the model's
    /// own (`Model::digest`). A digest that is not `sha256:` and 64
    /// hexadecimal digits is refused by the page and the digest: a page
    /// shows no other text as the digest of its model.
    fn built_from(&self, page: &Obj<'m, 'i>, name: &str, symbol: &str) -> Result<PVal, Refusal> {
        let digest = match self.digest {
            Some(digest) => digest.to_string(),
            None => self.ir.model().digest(),
        };
        if !sha256_digest(&digest) {
            return Err(page.invalid(format!(
                "the parameter `{name}` of its entry {symbol} takes the model the page is built \
                 from, and the request's digest `{digest}` is not `sha256:` and 64 hexadecimal \
                 digits"
            )));
        }
        Ok(PVal::record(vec![("digest", PVal::text(digest))]))
    }

    /// The page's bases (records/run-host-design.md §8): each sends the
    /// requests of a use the page calls to a listener of a run in the page,
    /// in place of the page's origin; one base per use.
    fn bases(&mut self, page: &Obj<'m, 'i>) -> Result<(), Refusal> {
        let ir = self.ir;
        for b in page.references("bases")? {
            let b = ir.obj(b, "ui::ApiBase")?;
            let u = ir.obj(b.req_reference("use")?, "ui::HttpUse")?;
            let key = u.req_text("name")?;
            let instance = b.req_reference("run")?;
            let listener = b.req_text("listener")?;
            if !self.uses.contains_key(key) {
                return Err(b.invalid(format!(
                    "it sends the use `{key}` to the run `{instance}`, and no call of the page `{}` \
                     makes it",
                    page.name()
                )));
            }
            let index = self.run_index(instance, &b)?;
            let run = &self.runs.expect("a run read").by_instance[instance];
            if !run.listeners.iter().any(|l| l == listener) {
                return Err(b.invalid(format!(
                    "it sends the use `{key}` to the listener `{listener}` of the run `{}`, which \
                     declares {}",
                    run.name,
                    if run.listeners.is_empty() {
                        "no listener".to_string()
                    } else {
                        format!("the listeners {}", run.listeners.join(", "))
                    }
                )));
            }
            let use_json = self.uses.get_mut(key).expect("a use of the page");
            if use_json.get("base").is_some() {
                return Err(b.invalid(format!("the use `{key}` has a second base on the page")));
            }
            use_json["base"] = json!({ "run": index, "listener": listener });
        }
        Ok(())
    }

    /// The value the page's argument `arg` gives the entry's parameter
    /// `name` of type `ty`: a literal text or a binding of a constant for a
    /// plain value, one instance of the model for a record type (form
    /// Record) and every instance of a record type for a list of it (form
    /// Instances; records/console-design.md D170); a value of another type
    /// is refused by name.
    fn entry_value(
        &mut self,
        page: &Obj<'m, 'i>,
        arg: &Obj<'m, 'i>,
        name: &str,
        ty: &str,
    ) -> Result<PVal, Refusal> {
        let at = || format!("argument `{name}` of the page `{}`", page.name());
        match arg.req_member("form")? {
            "Record" => return self.entry_record(page, arg, name, ty),
            "Instances" => return self.entry_instances(page, arg, name, ty),
            "Declared" => return self.entry_declared(page, arg, name, ty),
            _ => {}
        }
        if !matches!(ty, "Text" | "Natural" | "Bool") {
            return Err(arg.unsupported(format!(
                "{}: the parameter `{name}` of type {ty}: an entry's parameter takes a plain \
                 value (Text, Natural, Bool) from a literal or a binding, one record of the \
                 model from an argument of form Record, every record of a type from one of form \
                 Instances, a system as the model declares it from one of form Declared, the \
                 service view for a ui::Service, or the model the page is built from for a \
                 ui::Model",
                at()
            )));
        }
        let constant = Scope {
            env: None,
            component: format!("the arguments of the page `{}`", page.name()),
            declared: Rc::new(BTreeSet::new()),
            slots: Rc::new(BTreeMap::new()),
            depth: 0,
            reads: Rc::new(Reads::default()),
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

    /// The record type the type text `ty` names, with its type arguments,
    /// when the model declares it.
    fn record_type(&self, ty: &str) -> Option<(String, Vec<TypeRef>)> {
        match types::parse(ty)? {
            TypeRef::Named { name, args }
                if !matches!(name.as_str(), "Option" | "List" | "Set" | "Map")
                    && self
                        .ir
                        .type_decl(&name)
                        .is_some_and(|d| d.closed.is_empty()) =>
            {
                Some((name, args))
            }
            _ => None,
        }
    }

    /// No field of another form on an argument of the form `form`, an order
    /// only on one of the form Instances (D189), which alone has records to
    /// put in one, and systems only on one of the form Declared (D235):
    /// `order` and `declared` are lists, empty when none is given.
    fn no_other_form(&self, arg: &Obj<'m, 'i>, form: &str, others: &[&str]) -> Result<(), Refusal> {
        let ordered = form != "Instances" && !arg.references("order")?.is_empty();
        let declares = form != "Declared" && !arg.references("declared")?.is_empty();
        let list = ordered
            .then_some(&"order")
            .or(declares.then_some(&"declared"));
        match others.iter().find(|f| arg.has(f)).or(list) {
            Some(other) => Err(arg.invalid(format!("an argument of form {form} holds `{other}`"))),
            None => Ok(()),
        }
    }

    /// The instance an argument of form Record gives a parameter of a
    /// record type (records/console-design.md D170): the one its `record`
    /// names, as spec resolves a name in the page's unit, which is of
    /// exactly the parameter's type. A name of no instance, and one of an
    /// instance of another type, is refused by the argument, the name and
    /// the type.
    fn entry_record(
        &self,
        page: &Obj<'m, 'i>,
        arg: &Obj<'m, 'i>,
        name: &str,
        ty: &str,
    ) -> Result<PVal, Refusal> {
        let at = || format!("argument `{name}` of the page `{}`", page.name());
        self.no_other_form(arg, "Record", &["literal", "value", "message", "filter"])?;
        let Some((record_ty, args)) = self.record_type(ty) else {
            return Err(arg.invalid(format!(
                "{}: an argument of form Record gives a parameter of a record type one instance \
                 of it, and the parameter `{name}` is of type {ty}",
                at()
            )));
        };
        let record = arg.req_text("record")?;
        let Some(instance) = records::named(self.ir, page.package(), record) else {
            return Err(arg.invalid(format!(
                "{}: `{record}` names no instance of the model; an argument of form Record names \
                 one instance of its parameter's type, {ty}",
                at()
            )));
        };
        if instance.ty != record_ty || instance.args != args {
            let given = types::text(&TypeRef::Named {
                name: instance.ty.clone(),
                args: instance.args.clone(),
            });
            return Err(arg.invalid(format!(
                "{}: `{record}` is a {given}, and the parameter `{name}` takes a {ty}",
                at()
            )));
        }
        Ok(PVal::Instance(instance.name.as_str().into()))
    }

    /// What an argument of form Declared gives a parameter of type
    /// `ui::System` or a list of it (records/console-design.md D235): the
    /// systems its `declared` names, in that order, as the model declares
    /// them (module `declared`). A level needs the record spec makes of a
    /// system that refines another, and no request carries it yet.
    fn entry_declared(
        &self,
        page: &Obj<'m, 'i>,
        arg: &Obj<'m, 'i>,
        name: &str,
        ty: &str,
    ) -> Result<PVal, Refusal> {
        let at = || format!("argument `{name}` of the page `{}`", page.name());
        let others = ["literal", "value", "message", "record", "filter"];
        self.no_other_form(arg, "Declared", &others)?;
        let (item, list) = match types::parse(ty) {
            Some(TypeRef::Named { name: list, args }) if list == "List" && args.len() == 1 => {
                (types::text(&args[0]), true)
            }
            _ => (ty.to_string(), false),
        };
        match item.as_str() {
            "ui::System" => {}
            "ui::Level" => {
                return Err(arg.unsupported(format!(
                    "{}: the parameter `{name}` of type {ty}: the request carries no record of \
                     the levels of the model",
                    at()
                )));
            }
            _ => {
                return Err(arg.invalid(format!(
                    "{}: an argument of form Declared gives a parameter of type ui::System or \
                     ui::Level, or a list of one of them, what the model declares, and the \
                     parameter `{name}` is of type {ty}",
                    at()
                )));
            }
        }
        let Some(records) = self.ir.records() else {
            return Err(arg.unsupported(format!(
                "{}: a request of spec-plugin/3 carries no declaration of a system; one of \
                 spec-plugin/4 does",
                at()
            )));
        };
        let mut systems = Vec::new();
        for d in arg.references("declared")? {
            let d = self.ir.obj(d, "ui::Declared")?;
            systems.push(declared::system(&d, records.model)?);
        }
        if list {
            return Ok(PVal::list(systems));
        }
        match <[PVal; 1]>::try_from(systems) {
            Ok([one]) => Ok(one),
            Err(all) => Err(arg.invalid(format!(
                "{}: it names {} systems, and the parameter `{name}` of type {ty} takes one",
                at(),
                all.len()
            ))),
        }
    }

    /// The instances an argument of form Instances gives a parameter of
    /// type `List<T>` (records/console-design.md D170): every instance of
    /// exactly the record type `T` that its `filter` is true for when it has
    /// one (D185), in the model's order or the one of its keys (D189).
    fn entry_instances(
        &mut self,
        page: &Obj<'m, 'i>,
        arg: &Obj<'m, 'i>,
        name: &str,
        ty: &str,
    ) -> Result<PVal, Refusal> {
        self.no_other_form(arg, "Instances", &["literal", "value", "message", "record"])?;
        let item = match types::parse(ty) {
            Some(TypeRef::Named { name: list, args }) if list == "List" && args.len() == 1 => {
                self.record_type(&types::text(&args[0]))
            }
            _ => None,
        };
        let Some((record_ty, args)) = item else {
            return Err(arg.invalid(format!(
                "argument `{name}` of the page `{}`: an argument of form Instances gives a \
                 parameter of type List<T> every instance of the record type T, and the \
                 parameter `{name}` is of type {ty}",
                page.name()
            )));
        };
        let mut taken = records::instances(self.ir, &record_ty, &args);
        if let Some(record) = records::of_an_installed_package(self.ir, &taken) {
            return Err(arg.unsupported(format!(
                "argument `{name}` of the page `{}`: `{record}` is a record of an installed \
                 package, and spec gives a page only those of its records that the project leads \
                 to, so a list of every {record_ty} can lack some",
                page.name()
            )));
        }
        let ty = TypeRef::Named {
            name: record_ty,
            args,
        };
        if let Some(filter) = arg.reference("filter")? {
            taken = self.chosen(page, filter, name, &ty, taken)?;
        }
        // The last key first: a stable sort keeps the order a later key
        // gave the records an earlier one finds equal.
        for key in arg.references("order")?.into_iter().rev() {
            taken = self.in_order(page, key, name, &ty, taken)?;
        }
        Ok(PVal::list(taken))
    }

    /// The records of `all`, of type `ty`, that the binding `filter` of the
    /// argument `name` is true for (records/console-design.md D185). A
    /// result that is no Boolean is refused: a list with too much or too
    /// little in it would look like a right one.
    fn chosen(
        &mut self,
        page: &Obj<'m, 'i>,
        filter: &str,
        name: &str,
        ty: &TypeRef,
        all: Vec<PVal>,
    ) -> Result<Vec<PVal>, Refusal> {
        let values = self.of_each(page, filter, "filter", name, ty, &all)?;
        let mut out = Vec::new();
        for (record, value) in all.into_iter().zip(values) {
            match value.and_then(|v| v.truth()) {
                Some(true) => out.push(record),
                Some(false) => {}
                None => {
                    let b = self.ir.obj(filter, "ui::Binding")?;
                    return Err(b.invalid(format!(
                        "`{}` on the page `{}` is no Boolean, so it chooses no record for the \
                         argument `{name}`",
                        b.req_text("expression")?,
                        self.page
                    )));
                }
            }
        }
        Ok(out)
    }

    /// The records of `all`, of type `ty`, in the order of the key `key` of
    /// the argument `name` (records/console-design.md D189); two that are
    /// equal by it keep their order. A value that has no place among the
    /// others is refused: the rows would stand anywhere.
    fn in_order(
        &mut self,
        page: &Obj<'m, 'i>,
        key: &str,
        name: &str,
        ty: &TypeRef,
        all: Vec<PVal>,
    ) -> Result<Vec<PVal>, Refusal> {
        let key = self.ir.obj(key, "ui::OrderKey")?;
        let by = key.req_reference("by")?;
        let descending = key.bool("descending")?.unwrap_or(false);
        let values = self.of_each(page, by, "order", name, ty, &all)?;
        let mut rows: Vec<(PVal, PVal)> = Vec::with_capacity(all.len());
        for (record, value) in all.into_iter().zip(values) {
            let value = value.filter(|v| {
                rows.first()
                    .map_or(v, |(first, _)| first)
                    .place(v)
                    .is_some()
            });
            let Some(value) = value else {
                let b = self.ir.obj(by, "ui::Binding")?;
                return Err(b.invalid(format!(
                    "`{}` on the page `{}` is no Boolean, text, number, decimal or duration, so \
                     it puts no record of the argument `{name}` in order",
                    b.req_text("expression")?,
                    self.page
                )));
            };
            rows.push((value, record));
        }
        rows.sort_by(|(a, _), (b, _)| {
            let place = a.place(b).unwrap_or(Ordering::Equal);
            if descending { place.reverse() } else { place }
        });
        Ok(rows.into_iter().map(|(_, record)| record).collect())
    }

    /// The value of the binding `binding`, the `what` of the argument
    /// `name`, for each of `records`, which are of type `ty`: it reads one
    /// record at a time under the name [`RECORD`]. No value where it is
    /// known only at run time. A member the compared field's type does not
    /// declare is refused.
    fn of_each(
        &mut self,
        page: &Obj<'m, 'i>,
        binding: &str,
        what: &str,
        name: &str,
        ty: &TypeRef,
        records: &[PVal],
    ) -> Result<Vec<Option<PVal>>, Refusal> {
        let b = self.ir.obj(binding, "ui::Binding")?;
        let text = b.req_text("expression")?;
        let ast = parsed(&b, &self.page)?;
        if let Some((member, path, of)) = strange_member(&ast, ty, self.ir) {
            // The name of a closed set does not say its members, which the
            // reader's refusal of the same mistake lists too.
            let members = match types::unwrap_option(&of) {
                TypeRef::Named { name, .. } => self.ir.type_decl(name).map(|d| d.closed.join(", ")),
                _ => None,
            };
            let members = members.filter(|m| !m.is_empty());
            return Err(b.invalid(format!(
                "`{text}` on the page `{}`: `{member}` is no member of {}, the type of `{path}`{}",
                self.page,
                types::text(&of),
                members.map_or(String::new(), |m| format!(": {m}"))
            )));
        }
        let mut out = Vec::new();
        for record in records {
            let scope = Scope {
                env: bind_stored(
                    &None,
                    RECORD,
                    Bound::Value(record.clone()),
                    Some(ty.clone()),
                    Some(Rc::from(name)),
                ),
                component: format!(
                    "the {what} of the argument `{name}`, page `{}`",
                    page.name()
                ),
                declared: Rc::new(BTreeSet::new()),
                slots: Rc::new(BTreeMap::new()),
                depth: 0,
                reads: Rc::new(Reads::default()),
            };
            out.push(match self.stage(binding, &scope)? {
                Staged::Const(v) => Some(v),
                Staged::Live(_) => None,
            });
        }
        Ok(out)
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
            "Program" => "program",
            other => return Err(body.unsupported(format!("the body form {other}"))),
        };
        for other in [
            "element", "call", "runs", "choose", "repeat", "slot", "query", "program",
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
            "Program" => self.program(&ir.obj(record, "ui::ProgramScope")?, scope, place),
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
        let ast = parsed(&b, &self.page)?;
        let before = scope.reads.count();
        // A value of the model's records that a page cannot read is refused
        // by the page, the path and the field (D170), and so is an unknown
        // result over one that would stand beside a live value.
        let staged = resolve(&ast, scope, self.ir).map_err(|e| match e {
            Unresolved::Expression(why) => b.invalid(format!("`{text}`: {why}")),
            Unresolved::Unsupported(why) => {
                b.unsupported(format!("`{text}` on the page `{}`: {why}", self.page))
            }
            Unresolved::Record(path, Unread::Invalid(why) | Unread::Unknown(why)) => {
                b.invalid(format!("`{path}` on the page `{}`: {why}", self.page))
            }
            Unresolved::Record(path, Unread::Unsupported(why)) => {
                b.unsupported(format!("`{path}` on the page `{}`: {why}", self.page))
            }
            Unresolved::Unknown(why) => {
                b.invalid(format!("`{text}` on the page `{}`: {why}", self.page))
            }
        })?;
        // The unknown result of an expression over a value of the model's
        // records is refused here, where it arises, so no writer of a value
        // receives it: a text run, a placeholder of a message, a key, a
        // choice (D170). An expression that is no path and has no value is
        // such a result: an ordering, `not`, `and` or `or` that spec leaves
        // unknown (docs/records.md:411 and :414 at the writers' pin) and a
        // count of a value that has no number of items. Where `and` and
        // `or` are known beside an unknown operand, the result is a
        // Boolean and passes. An unknown over the service view alone stays
        // the writer's, as the runtime evaluates a live value. Such a
        // result as an operand beside a live value is refused in
        // [`resolve`], before the program holds it.
        if unknown_over_records(&ast, &staged, scope, before) {
            return Err(b.invalid(format!(
                "`{text}` on the page `{}`: {}, so the result is unknown in the model, and \
                 {NO_UNKNOWN}",
                self.page,
                unknown(&ast, scope, self.ir)
            )));
        }
        Ok(staged)
    }

    /// A binding as an expression of the program.
    fn expression(&mut self, binding: &str, scope: &Scope) -> Result<Json, Refusal> {
        match self.stage(binding, scope)? {
            Staged::Live(e) => Ok(e),
            Staged::Const(v) => literal(&v).ok_or_else(|| {
                self.ir
                    .obj(binding, "ui::Binding")
                    .map(|b| b.unsupported(NO_LITERAL))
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

    /// Whether a Disclosure is open at first (`ui::Element.opened`, D241), a
    /// Bool known when the page is built. Apart from the element's compile,
    /// as `rows`.
    #[inline(never)]
    fn opened(&mut self, el: &Obj<'m, 'i>, scope: &Scope, control: &str) -> Result<bool, Refusal> {
        let Some(opened) = el.reference("opened")? else {
            return Ok(false);
        };
        let opened = match self.stage(opened, scope)? {
            Staged::Const(PVal::Absent) => return Ok(false),
            Staged::Const(PVal::Bool(b)) => b,
            Staged::Const(v) => {
                return Err(el.invalid(format!(
                    "whether a Disclosure is open at first (`opened`) is {}: a Bool",
                    described(&v)
                )));
            }
            Staged::Live(_) => {
                return Err(el.unsupported(
                    "whether a Disclosure is open at first (`opened`) known only at run time: from \
                     then on the person opens and closes it, so a choice by the data stands \
                     between two Disclosures",
                ));
            }
        };
        if control != "Disclosure" {
            return Err(el.invalid("open at first (`opened`) belongs to a Disclosure"));
        }
        Ok(opened)
    }

    /// Whether what an ActionButton chose holds now (`ui::Element.pressed`,
    /// D245), the text of its `aria-pressed`: a Bool known when the page is
    /// built or an expression that says `false` while the data does not know,
    /// and none for a button that is not one that stays pressed. Apart from the
    /// element's compile, as `rows`.
    #[inline(never)]
    fn stays(
        &mut self,
        el: &Obj<'m, 'i>,
        scope: &Scope,
        control: &str,
    ) -> Result<Option<Json>, Refusal> {
        let Some(pressed) = el.reference("pressed")? else {
            return Ok(None);
        };
        if control != "ActionButton" {
            return Err(el.invalid("staying pressed (`pressed`) belongs to an ActionButton"));
        }
        match self.stage(pressed, scope)? {
            Staged::Const(PVal::Absent) => Ok(None),
            Staged::Const(PVal::Bool(b)) => Ok(Some(json!(if b { "true" } else { "false" }))),
            Staged::Const(v) => Err(el.invalid(format!(
                "whether an ActionButton is pressed (`pressed`) is {}: a Bool",
                described(&v)
            ))),
            Staged::Live(e) => Ok(Some(json!([{ "x": { "istrue": e } }]))),
        }
    }

    /// How many lines a TextField shows (`ui::Element.rows`, D240), a Natural
    /// of at least 1 known when the page is built, or none for a field of one
    /// line; of a Choice 1, for a list that opens, or none where it shows
    /// every option (records/page-decisions.md D247). Apart from the
    /// element's compile, whose frame each level of a page's nesting takes.
    #[inline(never)]
    fn rows(
        &mut self,
        el: &Obj<'m, 'i>,
        scope: &Scope,
        control: &str,
    ) -> Result<Option<u64>, Refusal> {
        let Some(rows) = el.reference("rows")? else {
            return Ok(None);
        };
        let rows = match self.stage(rows, scope)? {
            Staged::Const(PVal::Absent) => return Ok(None),
            Staged::Const(PVal::Nat(n @ 1..)) => n,
            Staged::Const(v) => {
                return Err(el.invalid(format!(
                    "the lines of a TextField (`rows`) are {}: a Natural of at least 1",
                    described(&v)
                )));
            }
            Staged::Live(_) => {
                return Err(el.unsupported(
                    "lines of a TextField (`rows`) known only at run time: they are the field's \
                     attribute, written when the page is built",
                ));
            }
        };
        match control {
            "TextField" => Ok(Some(rows)),
            "Choice" if rows == 1 => Ok(Some(rows)),
            "Choice" => Err(el.unsupported(format!(
                "a Choice of {rows} lines (`rows`): a choice shows every option, or with \
                 rows={{1}} the chosen one in a list that opens"
            ))),
            _ => {
                Err(el.invalid("lines (`rows`) belong to a TextField, or as rows={1} to a Choice"))
            }
        }
    }

    /// The language of a code block (`ui::Element.language`), known when the
    /// page is built and safe in a class: `^[A-Za-z0-9][A-Za-z0-9_+#.-]{0,31}$`
    /// (rule codeLanguage, records/console-design.md D57).
    /// The tone of an element (`ui::Appearance`, records/console-design.md
    /// D100, D101): its `tone`, neutral, ok, info, warn or error, known when the page
    /// is built; or, with a mapping `tones`, the tone the mapping gives the
    /// value `tone` names, written when the page is built where the value is
    /// known then, and else left to the runtime, which reads the mapping.
    fn tone(&mut self, app: &Obj, scope: &Scope, owner: &Obj) -> Result<Option<Tone>, Refusal> {
        let value = match app.reference("tone")? {
            Some(t) => self.runs(t, scope)?,
            None if app.has("tones") => {
                return Err(owner
                    .invalid("a mapping of tones (`tones`) without the value it maps (`tone`)"));
            }
            None => return Ok(None),
        };
        let Some(mapping) = app.reference("tones")? else {
            return match value {
                Json::String(text) if TONES.contains(&text.as_str()) => Ok(Some(Tone::Fixed(text))),
                Json::String(text) => Err(owner.invalid(format!(
                    "the tone `{text}`: a tone is neutral, ok, info, warn or error"
                ))),
                _ => Err(owner.unsupported(
                    "a tone known only at run time without a mapping of tones: a live value \
                     takes its tone from `tones`, whose entries give each value its tone",
                )),
            };
        };
        let (cases, default) = match self.runs(mapping, scope)? {
            Json::String(text) => tones(&text)
                .map_err(|why| owner.invalid(format!("the mapping of tones `{text}`: {why}")))?,
            _ => {
                return Err(owner.unsupported(
                    "a mapping of tones known only at run time: it is written when the page is \
                     built",
                ));
            }
        };
        Ok(Some(match value {
            Json::String(text) => Tone::Fixed(match cases.get(&text) {
                Some(Json::String(t)) => t.clone(),
                _ => default,
            }),
            parts => Tone::Live(json!({ "of": parts, "cases": cases, "default": default })),
        }))
    }

    /// The use the submission `submit` of a form names, and whether it
    /// exchanges values of spec-model/2 (D144), which the controls in the
    /// form see (D145); none for a form that submits nothing.
    /// Apart from the element's compile, whose frame each level of a page's
    /// nesting takes.
    #[inline(never)]
    fn form_use(&self, submit: Option<&Json>) -> Option<Rc<FormUse>> {
        let name = submit?.get("use")?.as_str()?;
        let model2 = self
            .uses
            .get(name)
            .is_some_and(|u| u.get("values").is_some());
        Some(Rc::new(FormUse {
            name: name.to_string(),
            model2,
        }))
    }

    /// The emphasis of a button (`ui::Appearance.emphasis`,
    /// records/console-design.md D142): primary, secondary or quiet, known
    /// when the page is built, as its look is written then.
    /// Apart from the element's compile, whose frame each level of a page's
    /// nesting takes.
    #[inline(never)]
    fn emphasis(&mut self, el: &Obj<'m, 'i>, scope: &Scope) -> Result<Option<String>, Refusal> {
        let Some(a) = el.reference("appearance")? else {
            return Ok(None);
        };
        let Some(runs) = self.ir.obj(a, "ui::Appearance")?.reference("emphasis")? else {
            return Ok(None);
        };
        let owner = el;
        match self.runs(runs, scope)? {
            Json::String(text) if EMPHASES.contains(&text.as_str()) => Ok(Some(text)),
            Json::String(text) => Err(owner.invalid(format!(
                "the emphasis `{text}`: a button's emphasis is primary, secondary or quiet"
            ))),
            _ => Err(owner.unsupported(
                "an emphasis known only at run time: a button's look is written when the page is \
                 built",
            )),
        }
    }

    /// A button's emphasis on its node (D142): a primary button has the look
    /// of its variant, and another emphasis is its attribute
    /// `data-emphasis`, which the style sheet reads; an emphasis belongs to
    /// a button. Apart from the element's compile, whose frame each level of
    /// a page's nesting takes.
    #[inline(never)]
    fn button_emphasis(
        &mut self,
        el: &Obj<'m, 'i>,
        scope: &Scope,
        control: &str,
        node: &mut El,
    ) -> Result<(), Refusal> {
        let Some(emphasis) = self.emphasis(el, scope)? else {
            return Ok(());
        };
        if !matches!(control, "SubmitButton" | "ActionButton") {
            return Err(
                el.invalid("an emphasis belongs to a button, a SubmitButton or an ActionButton")
            );
        }
        if emphasis != "primary" {
            node.attr("data-emphasis", json!(emphasis));
        }
        Ok(())
    }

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
    /// D129 to D135), `what` naming it: `markers`, the live list of the markers
    /// it draws, and `lines`, the live list of its lines of classed runs, each a
    /// field path whose declared type fits `List<ui::Marker>` and
    /// `List<ui::CodeLine>`, or absent (an Option parameter left out, D134);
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
                Staged::Const(PVal::Absent | PVal::StoredAbsent) => {}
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
    /// is unsupported, as its items come from the data (D129, D135).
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
            Staged::Const(PVal::Absent | PVal::StoredAbsent) => Ok(None),
            Staged::Const(_) => Err(el.unsupported(format!(
                "the {kind} `{text}` of {what} known when the page is built: they come from the \
                 data, a field of a Query's answer"
            ))),
        }
    }

    /// The past the binding `b` of the Line `el` gives (records/console-design.md
    /// D219): the line of points known when the page is built, or the expression
    /// of points the runtime draws.
    fn past(&mut self, el: &Obj<'m, 'i>, b: &'m str, scope: &Scope) -> Result<Past, Refusal> {
        let text = self.ir.obj(b, "ui::Binding")?.req_text("expression")?;
        let refuse = |why: String| el.invalid(format!("the points `{text}` of a Line: {why}"));
        let Some(given) = self.binding_type(b, scope)? else {
            return Err(refuse("a field path of no type the model declares".into()));
        };
        types::points(self.ir, &given).map_err(refuse)?;
        let items = match self.stage(b, scope)? {
            Staged::Live(e) => return Ok(Past::Live(e)),
            Staged::Const(PVal::Absent | PVal::StoredAbsent) => Rc::default(),
            Staged::Const(PVal::List(items)) => items,
            Staged::Const(v) => return Err(refuse(format!("{} is no list", described(&v)))),
        };
        let mut points = Vec::new();
        for item in items.iter() {
            let field =
                |name: &str| match read_fields(item.clone(), &[name.to_string()], 0, self.ir) {
                    Ok(PVal::Absent | PVal::StoredAbsent) => Ok(None),
                    Ok(
                        v @ (PVal::Text(_)
                        | PVal::Nat(_)
                        | PVal::Below(_)
                        | PVal::Decimal(_)
                        | PVal::Number(_)
                        | PVal::Duration(_)),
                    ) => Ok(v.shown()),
                    Ok(v) => Err(refuse(format!(
                        "the `{name}` of a point is {}",
                        described(&v)
                    ))),
                    Err(
                        Unresolved::Expression(why)
                        | Unresolved::Unsupported(why)
                        | Unresolved::Unknown(why)
                        | Unresolved::Record(
                            _,
                            Unread::Invalid(why) | Unread::Unknown(why) | Unread::Unsupported(why),
                        ),
                    ) => Err(refuse(why)),
                };
            points.push(crate::line::Point {
                at: field("at")?.ok_or_else(|| refuse("a point without its time (`at`)".into()))?,
                value: field("value")?,
            });
        }
        crate::line::line(&points).map(Past::Known).map_err(refuse)
    }

    /// What the Time `el` shows (records/console-design.md D221): its text, when
    /// the page is built with every time it needs, or the times the runtime
    /// says and counts on. The clock of a reader is known to the runtime alone.
    #[inline(never)]
    fn time(&mut self, el: &Obj<'m, 'i>, scope: &Scope) -> Result<Spoken, Refusal> {
        let mut given: BTreeMap<&str, Staged> = BTreeMap::new();
        for name in ["since", "until", "asOf", "at"] {
            let Some(b) = el.reference(name)? else {
                continue;
            };
            let text = self.ir.obj(b, "ui::Binding")?.req_text("expression")?;
            let refuse = |why: String| {
                el.invalid(format!(
                    "`{name}` of a Time, `{text}`, is {why}: a time is a Natural, milliseconds \
                     since 1970 in UTC"
                ))
            };
            let ty = self
                .binding_type(b, scope)?
                .ok_or_else(|| refuse("a field path of no type the model declares".into()))?;
            if types::text(types::unwrap_option(&ty)) != "Natural" {
                return Err(refuse(format!("a {}", types::text(&ty))));
            }
            match self.stage(b, scope)? {
                Staged::Const(PVal::Absent | PVal::StoredAbsent) => {}
                Staged::Const(v) if !matches!(v, PVal::Nat(_)) => {
                    return Err(refuse(described(&v)));
                }
                staged => {
                    given.insert(name, staged);
                }
            }
        }
        let known = |name: &str| match given.get(name) {
            Some(Staged::Const(PVal::Nat(n))) => Some(*n),
            _ => None,
        };
        let live = |name: &str| given.contains_key(name) && known(name).is_none();
        if !given.contains_key("since") && !given.contains_key("at") {
            return Ok(Spoken::Text(String::new(), None));
        }
        if let Some(since) = known("since")
            && !live("until")
            && !live("asOf")
            && let Some(end) = known("until").or(known("asOf"))
        {
            let runs = known("until").is_none();
            let ms = end.saturating_sub(since);
            return Ok(Spoken::Text(crate::time::span(ms, runs), Some(ms)));
        }
        let times: Map<String, Json> = given
            .into_iter()
            .map(|(name, staged)| {
                let e = match staged {
                    Staged::Live(e) => e,
                    Staged::Const(v) => literal(&v).expect("a natural is a literal"),
                };
                (name.to_string(), e)
            })
            .collect();
        Ok(Spoken::Live(Json::Object(times)))
    }

    /// What the Cell `el` shows of a figure (records/console-design.md D222):
    /// its children, what `node` carries of it written there; none of a Cell
    /// without one. A total is written by its Table, which knows the rows.
    #[inline(never)]
    fn figure(
        &mut self,
        el: &Obj<'m, 'i>,
        texts: &Map<String, Json>,
        scope: &Scope,
        node: &mut El,
    ) -> Result<Option<Vec<Json>>, Refusal> {
        let mut say = Map::new();
        if let Some(unit) = el.reference("unit")? {
            let unit = self.runs(unit, scope)?;
            if unit != json!("") {
                say.insert("unit".into(), unit);
            }
        }
        if let Some(b) = el.reference("digits")? {
            match self.stage(b, scope)? {
                Staged::Const(PVal::Absent | PVal::StoredAbsent) => {}
                Staged::Const(PVal::Nat(n)) if n <= 9 => {
                    say.insert("digits".into(), json!(n));
                }
                Staged::Const(v) => {
                    return Err(el.invalid(format!(
                        "the `digits` of a figure are {}: how many stand after its point, a \
                         Natural of at most 9",
                        described(&v)
                    )));
                }
                Staged::Live(_) => {
                    return Err(el.unsupported(
                        "the `digits` of a figure known only at run time: the author gives them \
                         when the page is built",
                    ));
                }
            }
        }
        for code in ["unknown", "missing", "largest"] {
            if let Some(text) = texts.get(code) {
                say.insert(code.into(), text.clone());
            }
        }
        if let Some(of) = el.member("total")? {
            node.attr("data-total", json!(of.to_lowercase()));
            node.extra.insert("total".into(), Json::Object(say));
            return Ok(Some(Vec::new()));
        }
        let (name, takes, b) = match (el.reference("number")?, el.reference("duration")?) {
            (Some(b), _) => (
                "number",
                &["Natural", "Decimal", "Number", "Text", "Value"][..],
                b,
            ),
            (None, Some(b)) => ("duration", &["Natural", "Duration"][..], b),
            (None, None) => return Ok(None),
        };
        let text = self.ir.obj(b, "ui::Binding")?.req_text("expression")?;
        let refuse = |why: String| {
            el.invalid(format!(
                "the {name} `{text}` of a Cell is {why}: a figure is a {}{}",
                takes.join(", a "),
                if name == "duration" {
                    ", in milliseconds"
                } else {
                    ""
                }
            ))
        };
        let ty = self
            .binding_type(b, scope)?
            .ok_or_else(|| refuse("a field path of no type the model declares".into()))?;
        if !takes.contains(&types::text(types::unwrap_option(&ty)).as_str()) {
            return Err(refuse(format!("a {}", types::text(&ty))));
        }
        let duration = name == "duration";
        if duration {
            node.attr("data-duration", json!(""));
        }
        let units = match self.stage(b, scope)? {
            Staged::Live(e) => {
                say.insert(name.into(), e);
                node.attr("data-figure", json!(""));
                node.extra.insert("figure".into(), Json::Object(say));
                return Ok(Some(Vec::new()));
            }
            Staged::Const(PVal::Absent | PVal::StoredAbsent) => None,
            Staged::Const(v) => {
                let numeral = match &v {
                    PVal::Duration(ms) => Some(ms.to_string()),
                    v => v.shown(),
                };
                let units = numeral.as_deref().and_then(figure::units);
                Some(units.ok_or_else(|| refuse(described(&v)))?)
            }
        };
        node.attr(
            "data-figure",
            json!(units.map(figure::numeral).unwrap_or_default()),
        );
        Ok(Some(match units {
            Some(units) => figure::said(units, &figure::Form::of(&say, duration)),
            None => vec![json!({ "t": filled(&say["unknown"], &[], &[]) })],
        }))
    }

    /// The first text a TextField's or a CodeEditor's draft takes from the data
    /// (`initial`, D136), or the value of a Choice's first option (D244): an expression of the program, a text known when the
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
            Staged::Const(PVal::Absent | PVal::StoredAbsent) => Ok(None),
            Staged::Const(v) => Err(el.invalid(format!(
                "the first text of {what} is {}; a draft's first text is a Text",
                described(&v)
            ))),
        }
    }

    /// The value of an argument: its literal text, its binding, or the text
    /// of its message filled when the page is built (D83). A message with a
    /// placeholder known only at run time is a text to show, which a call
    /// binds its parameter to (D146), and no value here.
    fn argument(&mut self, arg: &Obj<'m, 'i>, scope: &Scope) -> Result<Staged, Refusal> {
        let form = arg.req_member("form")?;
        if !matches!(form, "Record" | "Instances" | "Declared") {
            self.no_other_form(arg, form, &["filter"])?;
        }
        match form {
            "Literal" => Ok(Staged::Const(PVal::text(arg.req_text("literal")?))),
            "Binding" => self.stage(arg.req_reference("value")?, scope),
            "Message" => match self.message(arg.req_reference("message")?, scope)? {
                Json::String(text) => Ok(Staged::Const(PVal::Text(text))),
                _ => Err(arg.unsupported(format!(
                    "the message given for `{}` holds a placeholder known only at run time: such \
                     a message is a text the page shows, which a call's parameter takes for a \
                     text run or an accessible name, and no value of an action, a query or a page",
                    arg.req_text("parameter")?
                ))),
            },
            // The model's records are given to a page's entry alone (D170).
            form @ ("Record" | "Instances" | "Declared") => Err(arg.invalid(format!(
                "the argument form {form} gives an entry's parameter what the model holds, in an \
                 argument of a page; a call, an action and a message take a literal, a binding or \
                 a message"
            ))),
            other => Err(arg.unsupported(format!("the argument form {other}"))),
        }
    }

    /// What a call binds its parameter to for the argument `arg`: its value,
    /// or the parts of a message whose placeholders the runtime fills, given
    /// as a message or passed on by name from the caller's own parameter
    /// (records/console-design.md D146).
    fn argument_bound(&mut self, arg: &Obj<'m, 'i>, scope: &Scope) -> Result<Bound, Refusal> {
        match arg.req_member("form")? {
            "Message" => {
                return Ok(match self.message(arg.req_reference("message")?, scope)? {
                    Json::String(text) => Bound::Value(PVal::Text(text)),
                    Json::Array(parts) => Bound::Parts(parts),
                    part => Bound::Parts(vec![part]),
                });
            }
            "Binding" => {
                if let Some(parts) = self.message_named(arg.req_reference("value")?, scope)? {
                    return Ok(Bound::Parts(parts));
                }
            }
            _ => {}
        }
        Ok(match self.argument(arg, scope)? {
            Staged::Const(v) => Bound::Value(v),
            Staged::Live(e) => Bound::Live(e),
        })
    }

    /// The parts of the message a binding names, when it is one name bound
    /// to a message whose placeholders the runtime fills (D146).
    fn message_named(&self, binding: &str, scope: &Scope) -> Result<Option<Vec<Json>>, Refusal> {
        let b = self.ir.obj(binding, "ui::Binding")?;
        Ok(match self.path_of(&b)?.as_deref() {
            Some([name]) => match scope.read(name) {
                Some(Bound::Parts(parts)) => Some(parts.clone()),
                _ => None,
            },
            _ => None,
        })
    }

    /// The text of the `ui::Message` `name` (records/console-design.md D83):
    /// its `key` names a Text in scope, a parameter whose value is its
    /// default or a caller's argument, and each argument gives the
    /// placeholder of its name a value. Filled when the page is built where
    /// every value is known then, a text; else its parts, the runtime
    /// filling a placeholder whose value is live, such as a field of a row,
    /// for each row (D146).
    fn message(&mut self, name: &str, scope: &Scope) -> Result<Json, Refusal> {
        let ir = self.ir;
        let m = ir.obj(name, "ui::Message")?;
        let key = m.req_text("key")?;
        let text = match scope.read(key) {
            Some(Bound::Value(PVal::Text(t))) => t.clone(),
            Some(Bound::Value(v)) => {
                return Err(m.invalid(format!(
                    "the message `{key}` is {}; a message's text is a Text",
                    described(v)
                )));
            }
            Some(Bound::Live(_) | Bound::Parts(_)) => {
                return Err(m.unsupported(format!(
                    "the message `{key}` known only at run time: a message's text is known when \
                     the page is built, and only its placeholders may be live"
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
                Staged::Const(v) => json!(v.shown().ok_or_else(|| {
                    a.invalid(format!(
                        "the placeholder `{{{placeholder}}}` of the message `{key}`: a list or a \
                         record has no text"
                    ))
                })?),
                Staged::Live(e) => json!({ "x": e }),
            };
            if values.insert(placeholder, value).is_some() {
                return Err(a.invalid(format!(
                    "the placeholder `{{{placeholder}}}` of the message `{key}` is given twice"
                )));
            }
        }
        messages::fill_parts(&text, &values)
            .map(parts_json)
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
            Staged::Const(v) => literal(&v).ok_or_else(|| arg.unsupported(NO_LITERAL)),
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
                match self.run_part(&run, scope)? {
                    Json::Array(parts) => out.extend(parts),
                    part => out.push(part),
                }
            }
        }
        Ok(())
    }

    /// The text of a run of form Literal, Binding or Message as a part, or
    /// as parts for a message whose placeholders the runtime fills (D146).
    fn run_part(&mut self, run: &Obj<'m, 'i>, scope: &Scope) -> Result<Json, Refusal> {
        match run.req_member("form")? {
            "Literal" => Ok(json!(run.req_text("literal")?)),
            "Binding" => {
                let binding = run.req_reference("binding")?;
                if let Some(parts) = self.message_named(binding, scope)? {
                    return Ok(Json::Array(parts));
                }
                match self.stage(binding, scope)? {
                    Staged::Const(v) => {
                        Ok(json!(v.shown().ok_or_else(|| {
                            run.invalid("a list or a record has no text")
                        })?))
                    }
                    Staged::Live(e) => Ok(json!({ "x": e })),
                }
            }
            // A message, filled when the page is built (D83) or, where a
            // placeholder is live, by the runtime (D146).
            "Message" => self.message(run.req_reference("message")?, scope),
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
    /// around its text, `em`, `strong`, `code`, or `a` to its destination, and
    /// a run of the form Names as its pieces, which the runtime writes into a
    /// `span` when it knows them (D237).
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
            let inline = run.member("inline")?.unwrap_or("Plain");
            let tag = match inline {
                "Plain" | "Names" => None,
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
                match self.run_part(&run, scope)? {
                    Json::String(text) if inline == "Names" => content = names_of(&text),
                    parts if inline == "Names" => {
                        let parts = match parts {
                            Json::Array(parts) => parts,
                            part => vec![part],
                        };
                        content.push(json!({ "el": "span", "names": parts }));
                    }
                    parts => content.push(json!({ "t": parts })),
                }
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
    /// document of the site, an anchor of the page or a file the build ships
    /// beside them, a `std::core::Resource` of placement Product (rule
    /// localPageLink, records/console-design.md D108), or an external address,
    /// an absolute http or https URL, a local server's among them (rule
    /// externalLink, D56, D108), which opens with `rel="noopener"` and no
    /// target. A known href that breaks its rule, or names a file the build
    /// does not ship, is refused by name; a live one the runtime holds to its
    /// rule (`ext` marks a live external address), which takes no file: a
    /// file is checked against the build's inputs when the page is built.
    /// An external address that holds a value of the model's records is
    /// refused as not built, by the page and the argument that gives the
    /// records: the form in which a value enters an external address is not
    /// decided (D172). An `href` may hold one.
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
        let before = scope.reads.count();
        let href = self.runs(href, scope)?;
        // An external address is literal text for now: the form in which a
        // value of the model's records enters one is not decided (D172).
        if external && let Some(through) = scope.reads.since(before) {
            return Err(d.unsupported(format!(
                "an external address that holds a value of the model's records, which the \
                 argument `{through}` of the page `{}` gives: an external address is literal \
                 text for now, the screen's or its page's, and the form in which a value of a \
                 record enters one is not decided",
                self.page
            )));
        }
        match &href {
            Json::String(text) if external && !external_link(text) => {
                return Err(d.invalid(format!(
                    "the external address `{text}`: an external address is an absolute http or \
                     https URL (rule externalLink)"
                )));
            }
            Json::String(text) if !external && local_file(text) => {
                if !shipped(self.ir, text)? {
                    return Err(d.invalid(unshipped(text)));
                }
            }
            Json::String(text) if !external && !local_link(text) => {
                return Err(d.invalid(format!(
                    "the href `{text}`: a destination's href is a document of the site, an \
                     anchor of the page or a file the build ships beside them (rule \
                     localPageLink); an address outside the site is an external destination, an \
                     absolute http or https URL"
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
        // A link to the page itself says so (D180): an assistive technology
        // names it the current page, and the style sheet shows it.
        let current = !external && matches!(&href, Json::String(text) if *text == self.file);
        let href = match href {
            Json::String(text) if !external => json!(from_root(&self.root, &text)),
            other => other,
        };
        a.attr("href", href);
        if current {
            a.attr("aria-current", json!("page"));
        }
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
            // items (D129): a CodeEditor's markers.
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
                let given = types::unwrap_option(&given);
                // Points hold times and values in the types of their unit (D219).
                match types::text(wanted).as_str() {
                    types::POINTS => types::points(ir, given),
                    _ => types::fits(ir, given, wanted),
                }
                .map_err(|why| call.invalid(format!("argument `{name}` of {symbol}: {why}")))?;
            }
            // An argument composed from a name bound to a value of the
            // model's records binds its parameter as one (D172).
            let before = scope.reads.count();
            let bound = self.argument_bound(&arg, scope)?;
            env = bind_stored(&env, name, bound, declared, scope.reads.since(before));
        }
        // A Text or a Value parameter the call gives no argument binds its
        // default (D80, D141), the text its component declares; a parameter
        // of type `Option<T>` is absent (D105).
        for (name, d) in defaults {
            if !given.contains(name) {
                env = bind(
                    &env,
                    name,
                    Bound::Value(PVal::text(d)),
                    parameters.get(name).and_then(|ty| types::parse(ty)),
                );
            }
        }
        for (name, ty) in &parameters {
            if !given.contains(name) && ty.starts_with("Option<") {
                env = bind(&env, name, Bound::Value(PVal::Absent), types::parse(ty));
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
        // A call of a form binds its scope for the content it gives and the
        // action it submits on the form its body is (D142).
        let press = self.press_of(call, &component, scope)?;
        let forward = match press {
            Some(_) => None,
            None => self
                .forward_of(call, &component, scope, &mut slots)?
                .map(Box::new),
        };
        let callee = Scope {
            env,
            component: symbol.to_string(),
            declared: Rc::new(declared),
            slots: Rc::new(slots),
            depth: scope.depth + 1,
            reads: scope.reads.clone(),
        };
        self.forward = forward;
        self.press = press;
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

    /// The action a call of a button binds on Press (`Call.events`,
    /// records/run-host-design.md §3.1), none when it binds no Press: the
    /// body of its component is one element, a Text of the control
    /// ActionButton, and the call binds Press once and no scope.
    #[inline(never)]
    fn press_of(
        &mut self,
        call: &Obj<'m, 'i>,
        component: &Obj<'m, 'i>,
        scope: &Scope,
    ) -> Result<Option<Json>, Refusal> {
        let ir = self.ir;
        let events = call.references("events")?;
        let [event] = events.as_slice() else {
            return Ok(None);
        };
        let eb = ir.obj(event, "ui::EventBinding")?;
        if eb.req_member("event")? != "Press" {
            return Ok(None);
        }
        let symbol = component.req_text("symbol")?;
        if call.has("as") {
            return Err(call.invalid(format!(
                "a call of {symbol} binds a scope (`as`) beside Press: a scope belongs to a form's Submit"
            )));
        }
        let body = ir.obj(component.req_reference("body")?, "ui::Body")?;
        let root = match body.req_member("form")? {
            "Element" => Some(ir.obj(body.req_reference("element")?, "ui::Element")?),
            _ => None,
        };
        let control = match root
            .as_ref()
            .map(|r| r.reference("semantics"))
            .transpose()?
        {
            Some(Some(s)) => ir.obj(s, "ui::Semantics")?.member("control")?,
            _ => None,
        };
        if root.is_none() || control != Some("ActionButton") {
            return Err(call.invalid(format!(
                "a call of {symbol} binds Press on the root of its body, which is no ActionButton"
            )));
        }
        Ok(Some(self.action(&eb, scope)?))
    }

    /// The form scope and the submission a call binds (`Call.as`,
    /// `Call.events`, records/console-design.md D142), none when it binds
    /// neither: the body of its component is one element, a form that binds
    /// neither of its own; the call binds Submit, or Change in its place
    /// (records/page-decisions.md D246), once, exclusively, with its
    /// scope, which each slot fill of the call sees as the content of a
    /// form's own scope does, and its action sees too.
    /// Apart from the call's compile, whose frame each level of a page's
    /// nesting takes.
    #[inline(never)]
    fn forward_of(
        &mut self,
        call: &Obj<'m, 'i>,
        component: &Obj<'m, 'i>,
        scope: &Scope,
        slots: &mut BTreeMap<String, Fill>,
    ) -> Result<Option<Forward>, Refusal> {
        let ir = self.ir;
        let name = call.text("as")?;
        let events = call.references("events")?;
        if name.is_none() && events.is_empty() {
            return Ok(None);
        }
        let symbol = component.req_text("symbol")?;
        let (Some(name), [event]) = (name, events.as_slice()) else {
            return Err(call.invalid(format!(
                "a call of {symbol} binds a form scope (`as`) and one Submit or Change together, \
                 or neither"
            )));
        };
        let eb = ir.obj(event, "ui::EventBinding")?;
        let event = eb.req_member("event")?;
        if !matches!(event, "Submit" | "Change") {
            return Err(eb.unsupported(format!(
                "the event {event}: a call binds Submit or Change on the form its component's \
                 body is"
            )));
        }
        if eb.req_member("concurrency")? != "Exclusive" {
            return Err(eb.invalid("a form with a scope submits exclusively"));
        }
        let body = ir.obj(component.req_reference("body")?, "ui::Body")?;
        let root = match body.req_member("form")? {
            "Element" => Some(ir.obj(body.req_reference("element")?, "ui::Element")?),
            _ => None,
        };
        let control = match root
            .as_ref()
            .map(|r| r.reference("semantics"))
            .transpose()?
        {
            Some(Some(s)) => ir.obj(s, "ui::Semantics")?.member("control")?,
            _ => None,
        };
        let Some(root) = root.filter(|_| control == Some("Form")) else {
            return Err(call.invalid(format!(
                "a call of {symbol} binds a form scope and {event} on the root of its body, which \
                 is no Form"
            )));
        };
        if root.has("as") || !root.references("events")?.is_empty() {
            return Err(root.invalid(format!(
                "the form of {symbol} binds a scope or an event of its own, which a call that \
                 binds its scope and {event} would hide"
            )));
        }
        let var = self.fresh();
        let form_scope = self.answer_type(&eb)?.map(|answer| TypeRef::Named {
            name: "ui::FormScope".into(),
            args: vec![answer],
        });
        let bound = Bound::Live(json!({ "p": [var.clone()] }));
        for fill in slots.values_mut() {
            fill.scope.env = bind(&fill.scope.env, name, bound.clone(), form_scope.clone());
        }
        let around = Scope {
            env: bind(&scope.env, name, bound, form_scope),
            ..scope.clone()
        };
        let submit = self.action(&eb, &around)?;
        Ok(Some(Forward {
            name: name.to_string(),
            var,
            submit,
            changes: event == "Change",
        }))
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
        let predicate = choose.req_reference("predicate")?;
        let before = scope.reads.count();
        let staged = self.stage(predicate, scope)?;
        // A condition is a guard, and a guard that is no Boolean is unknown
        // (spec docs/records.md:414 at the writers' pin). A choice whose
        // condition reads a value of the model's records and is unknown is
        // refused; it does not take its else branch (D170).
        if let Staged::Const(v) = &staged
            && v.truth().is_none()
            && scope.reads.since(before).is_some()
        {
            let b = self.ir.obj(predicate, "ui::Binding")?;
            let text = b.req_text("expression")?;
            return Err(b.invalid(format!(
                "`{text}` on the page `{}`: `{text}` is {}, so the condition of the choice is \
                 unknown in the model, and {NO_UNKNOWN}",
                self.page,
                match v {
                    PVal::StoredAbsent => "absent in the model's records".to_string(),
                    PVal::Absent => "without a value".to_string(),
                    other => format!("{}, no Boolean", described(other)),
                }
            )));
        }
        match staged {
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
        // The items of a list composed from a name bound to a value of the
        // model's records are bound as such values (D172).
        let before = scope.reads.count();
        let staged = self.stage(collection, scope)?;
        let stored = scope.reads.since(before);
        match staged {
            // An absent list shows no item, as an absent option shows
            // nothing: of the service view and, stored, of the model's
            // records (D170).
            Staged::Const(PVal::Absent | PVal::StoredAbsent) => Ok(Vec::new()),
            Staged::Const(PVal::List(items)) => {
                let mut out = Vec::new();
                let mut seen = BTreeSet::new();
                for (index, value) in items.iter().enumerate() {
                    let inner = Scope {
                        env: bind_stored(
                            &scope.env,
                            item,
                            Bound::Value(value.clone()),
                            item_ty.clone(),
                            stored.clone(),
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
                    env: bind_stored(
                        &scope.env,
                        item,
                        Bound::Live(json!({ "p": [var] })),
                        item_ty.clone(),
                        stored,
                    ),
                    ..scope.clone()
                };
                let mut inner_place = place.live();
                inner_place.repeated = true;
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
        match parsed(binding, &self.page)? {
            Ast::Path(p) => Ok(Some(p)),
            _ => Ok(None),
        }
    }

    /// The declared type of the field path `path` in `scope`, when the model
    /// gives its root a type and every field one.
    fn path_type(&self, path: &[String], scope: &Scope) -> Option<TypeRef> {
        path_type(path, scope, self.ir)
    }

    /// The declared type of a binding that is a field path. A path that the
    /// declared types do not have is refused by name ([`undeclared`]).
    fn binding_type(&self, binding: &str, scope: &Scope) -> Result<Option<TypeRef>, Refusal> {
        let b = self.ir.obj(binding, "ui::Binding")?;
        let Some(path) = self.path_of(&b)? else {
            return Ok(None);
        };
        if let Some(why) = undeclared(&path, scope, self.ir, false) {
            return Err(b.invalid(format!("`{}`: {why}", b.req_text("expression")?)));
        }
        Ok(self.path_type(&path, scope))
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
                        "{} declares no rule that the items of `{field}` are distinct \
                         (`spec01::unique(self.{field})` among its `#[rules]`, or `check \
                         unique({field})` in spec 0.1)",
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
                        "{} declares no rule that `{field}` is its identity \
                         (`identity(self.{field})` among its `#[rules]`, or `check \
                         identity({field})` in spec 0.1)",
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
        let path = match self.uses[&name].get("page") {
            Some(_) => None,
            None => self.call_path(&name, &args, query)?,
        };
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
        if let Some(answer) = use_obj.text("answer")? {
            let mut read = BTreeSet::new();
            nodes.iter().for_each(|n| read_of(n, &var, &mut read));
            self.answers.read(ir, answer, &read, &use_obj)?;
        }
        let mut out = json!({ "query": name, "args": args, "as": var, "c": nodes });
        if let Some(path) = path {
            out["path"] = path;
        }
        if !texts.is_empty() {
            out["messages"] = Json::Object(texts);
        }
        Ok(vec![out])
    }

    /// A Program scope (records/run-host-design.md §4.1): its body is a
    /// template the runtime fills once in the scope of the page's run of the
    /// program run it names, a `ui::RunState` bound under `as`, with the
    /// messages of the run's error.
    fn program(
        &mut self,
        scope_obj: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let instance = scope_obj.req_reference("run")?;
        let index = self.run_index(instance, scope_obj)?;
        let as_name = scope_obj.req_text("as")?;
        let var = self.fresh();
        let inner = Scope {
            env: bind(
                &scope.env,
                as_name,
                Bound::Live(json!({ "p": [var] })),
                Some(TypeRef::Named {
                    name: "ui::RunState".into(),
                    args: Vec::new(),
                }),
            ),
            ..scope.clone()
        };
        let what = format!("the Program of `{as_name}`");
        let texts = self.message_texts(
            &scope_obj.references("messages")?,
            scope,
            messages::RUN,
            &what,
        )?;
        let nodes = self.body(scope_obj.req_reference("body")?, &inner, &place.live())?;
        if reads(&nodes, &var, "error") {
            Self::require_messages(scope_obj, &texts, messages::RUN, &what)?;
        }
        let mut out = json!({ "program": index, "as": var, "c": nodes });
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
            // The times the page measures of itself, which its runtime
            // answers (records/console-design.md D212).
            if query && u.text("answer")? == Some(PAGE_TIMES) {
                if !fields.is_empty()
                    || !u.references("after")?.is_empty()
                    || !u.references("queryArguments")?.is_empty()
                    || u.duration("refresh")?.is_some()
                    || u.duration("timeout")?.is_some()
                {
                    return Err(u.unsupported(
                        "`fields`, `after`, `queryArguments`, `refresh` or `timeout` beside the times a \
                         page measures: the page reads them again after each render",
                    ));
                }
                self.answers.add(ir, PAGE_TIMES, &u)?;
                self.uses.insert(
                    key.clone(),
                    json!({ "page": true, "method": "GET", "path": "", "after": [], "answer": PAGE_TIMES }),
                );
                return Ok(key);
            }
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
        self.paths.insert(
            key.clone(),
            (
                route.name().to_string(),
                segments,
                fields.iter().map(|f| f.to_string()).collect(),
            ),
        );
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
        let query_parameters = query_parameters(&route, &u, &key, &fields, &self.page)?;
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
        // A plan of a whole path has none of its own: each call gives its
        // path (records/console-design.md D160).
        if let Some(path) = path {
            out.insert("path".into(), path);
        }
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
        // The keys its answer carries that the page does not read and its
        // answer type does not name (records/console-design.md D109); the
        // decoder refuses every other such key by name.
        let unread = u.texts("unread")?;
        if let Some(bad) = unread.iter().find(|k| k.is_empty()) {
            return Err(u.invalid(format!("an unread key `{bad}` that is empty")));
        }
        if !unread.is_empty() {
            out.insert("unread".into(), json!(unread));
        }
        // The model of the tagged values it exchanges (D144): spec-model/1
        // unless the use names spec-model/2.
        if u.member("values")? == Some("SpecModel2") {
            out.insert("values".into(), json!("spec-model/2"));
            self.model2 = true;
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
        // An action on a run in the page starts or stops it
        // (records/run-host-design.md §3.1).
        if let Some(instance) = action.reference("run")? {
            if action.has("transport") {
                return Err(action.invalid("an action has a transport or a run, never both"));
            }
            if !action.references("parameters")?.is_empty()
                || !binding.references("arguments")?.is_empty()
            {
                return Err(action.invalid(format!(
                    "the action {action_name} on a run takes no parameters"
                )));
            }
            let command = match action.member("command")? {
                Some("Start") => "start",
                Some("Stop") => "stop",
                Some(other) => return Err(action.invalid(format!("the command {other}"))),
                None => {
                    return Err(action.invalid(format!(
                        "the action {action_name} on a run names no command (Start or Stop)"
                    )));
                }
            };
            let index = self.run_index(instance, &action)?;
            let exclusive = binding.req_member("concurrency")? == "Exclusive";
            return Ok(json!({ "run": index, "command": command, "exclusive": exclusive }));
        }
        if action.has("command") {
            return Err(action.invalid(format!(
                "the action {action_name} names a command and no run"
            )));
        }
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
        let path = self.call_path(&name, &args, binding)?;
        let exclusive = binding.req_member("concurrency")? == "Exclusive";
        let mut out = json!({ "use": name, "args": args, "exclusive": exclusive });
        if let Some(path) = path {
            out["path"] = path;
        }
        Ok(out)
    }

    /// Holds the path the call `at` of the use `name` sends with `args` to
    /// the paths spec docs/routes.md §3.1 holds (records/console-design.md
    /// D67): each placeholder is the value `args` gives it when the page is
    /// built, or any segment when its value is known only at run time. For
    /// a plan of a whole path, `{field...}`, the call's value of the field,
    /// known when the page is built, is the path, a relative path of
    /// routes.md §3 whose placeholders name fields of the use the call
    /// gives; its parts are the call's own (D160).
    fn call_path(
        &self,
        name: &str,
        args: &Map<String, Json>,
        at: &Obj,
    ) -> Result<Option<Json>, Refusal> {
        let (route, segments, fields) = &self.paths[name];
        let route = self.ir.obj(route, "ui::HttpRoutePlan")?;
        let called = |at: &Obj| format!("{} `{}`", at.type_name(), at.name());
        let spliced;
        let (segments, own) = match segments.as_slice() {
            [Segment::Path(field)] => {
                let whole = format!("{{{field}...}}");
                let Some(value) = args.get(field) else {
                    return Err(at.invalid(format!(
                        "no argument for the whole path `{whole}` of `{name}`"
                    )));
                };
                let Some(text) = value.get("v").and_then(Json::as_str) else {
                    return Err(at.invalid(format!(
                        "the whole path `{whole}` of `{name}` is filled when the page is built, and \
                         the call gives {value}, a value known only at run time or no text"
                    )));
                };
                spliced = routes::template(text)
                    .and_then(|segments| {
                        if segments.iter().any(|s| matches!(s, Segment::Path(_))) {
                            Err("a whole path holds no placeholder of another".to_string())
                        } else {
                            Ok(segments)
                        }
                    })
                    .map_err(|problem| {
                        route.refuse(
                            INVALID_ROUTE,
                            format!(
                                "the path `{text}`, which {} gives the whole path `{whole}`: \
                                 {problem}",
                                called(at)
                            ),
                        )
                    })?;
                let mut parts = Vec::new();
                for (i, segment) in spliced.iter().enumerate() {
                    if i > 0 {
                        parts.push(json!("/"));
                    }
                    match segment {
                        Segment::Name(n) => parts.push(json!(n)),
                        Segment::Field(f) => {
                            if !fields.contains(f) {
                                return Err(at.invalid(format!(
                                    "the path `{text}` of `{name}` has the placeholder `{{{f}}}`, \
                                     which is no field of the use"
                                )));
                            }
                            if !args.contains_key(f) {
                                return Err(at.invalid(format!(
                                    "no argument for the placeholder `{{{f}}}` of the path \
                                     `{text}` of `{name}`"
                                )));
                            }
                            parts.push(json!({ "f": f }));
                        }
                        Segment::Path(_) => unreachable!("refused above"),
                    }
                }
                (spliced.as_slice(), Some(parts_json(parts)))
            }
            _ => (segments.as_slice(), None),
        };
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
                Segment::Path(_) => unreachable!("a whole path is spliced above"),
            }
        }
        match held(&call, &shown.join("/"), self.front) {
            Some((code, reason)) => {
                Err(route.refuse(code, format!("{reason}; called by {}", called(at))))
            }
            None => Ok(own),
        }
    }

    // ---- Elements ----------------------------------------------------------

    /// A Graph's region (records/console-design.md D121): a named,
    /// keyboard-scrollable group around the SVG of its diagram. Apart from
    /// the element's compile, whose frame each level of a page's nesting
    /// takes.
    #[inline(never)]
    fn graph_region(
        &mut self,
        el: &Obj<'m, 'i>,
        role: Option<&str>,
        label: &Option<Json>,
        variant: &Option<Json>,
        scope: &Scope,
        node: &mut El,
    ) -> Result<(), Refusal> {
        if let Some(r) = role {
            return Err(el.unsupported(format!("a Graph of role {r}")));
        }
        let label = label
            .clone()
            .ok_or_else(|| el.invalid("a Graph needs a label"))?;
        let d = self.ir.obj(el.req_reference("diagram")?, "ui::Diagram")?;
        node.attr("class", class(&[json!("ui-graph")], variant));
        node.attr("role", json!("group"));
        node.attr("tabindex", json!("0"));
        node.attr("aria-label", label);
        node.kids = self.graph(&d, scope)?;
        Ok(())
    }

    /// A Stage's region (records/console-design.md D236): a named group that
    /// says in words what the drawing shows, then the frame of the drawing and
    /// the button that ends it, both hidden until the runtime hears that the
    /// frame can draw.
    #[inline(never)]
    fn stage_region(
        &mut self,
        el: &Obj<'m, 'i>,
        role: Option<&str>,
        label: &Option<Json>,
        variant: &Option<Json>,
        scope: &Scope,
        node: &mut El,
    ) -> Result<(), Refusal> {
        if let Some(r) = role {
            return Err(el.unsupported(format!("a Stage of role {r}")));
        }
        let ir = self.ir;
        let d = ir.obj(el.req_reference("drawing")?, "ui::Drawing")?;
        let said = |what: &str, text: Option<Json>| match text {
            Some(Json::String(text)) if !text.trim().is_empty() => Ok(text),
            None | Some(Json::String(_)) => Err(el.invalid(format!("a Stage needs {what}"))),
            Some(_) => Err(el.unsupported(format!(
                "a Stage needs {what} when the page is built, and it is known at run time alone"
            ))),
        };
        let label = said("its name (`label`)", label.clone())?;
        let about = self.runs(d.req_reference("about")?, scope)?;
        let about = said(
            "the text that says what its drawing shows (`about`)",
            Some(about),
        )?;
        let stop = self.runs(d.req_reference("stop")?, scope)?;
        let stop = said(
            "the words of the button that ends its script (`stop`)",
            Some(stop),
        )?;
        let mut known = |field: &str| -> Result<Option<PVal>, Refusal> {
            let Some(binding) = d.reference(field)? else {
                return Ok(None);
            };
            match self.stage(binding, scope)? {
                Staged::Const(v) => Ok(Some(v)),
                Staged::Live(_) => Err(d.unsupported(format!(
                    "the `{field}` of a Stage known at run time alone: the page gives its drawing \
                     what is known when it is built, and sends it nothing else"
                ))),
            }
        };
        let value = known("value")?.unwrap_or(PVal::Absent);
        let value = stage::value(ir, &value)
            .map_err(|why| d.invalid(format!("the value of a Stage: {why}")))?;
        let entries = match known("entries")? {
            None => None,
            Some(PVal::List(items)) => {
                let binding = d.req_reference("entries")?;
                let item = self.binding_type(binding, scope)?;
                let item = item.as_ref().and_then(types::item);
                let keys = stage::keys(ir, &items, item.as_ref())
                    .map_err(|why| d.invalid(format!("the entries of a Stage: {why}")))?;
                Some(keys)
            }
            Some(v) => {
                return Err(d.invalid(format!(
                    "the entries of a Stage are a list, not {}",
                    described(&v)
                )));
            }
        };
        let within = d.reference("within")?;
        if entries.is_some() != within.is_some() {
            return Err(d.invalid(
                "a Stage names the entries a reader can choose (`entries`) and the element that \
                 repeats them (`within`): both or neither",
            ));
        }
        let mut binding = json!({});
        if let (Some(keys), Some(within)) = (entries, within) {
            let within = self.runs(within, scope)?;
            binding["within"] = json!(said("the ID of `within`", Some(within))?);
            binding["entries"] = json!(keys);
        }
        let source = d.req_reference("script")?;
        let ground = self
            .ground
            .ok_or_else(|| d.unsupported("a Stage on a page that gives none its ground"))?;
        let script = ground.scripts.get(source).ok_or_else(|| {
            d.invalid(format!("the script of the resource `{source}` is unknown"))
        })?;

        node.attr("class", class(&[json!("ui-stage")], variant));
        node.attr("role", json!("group"));
        node.attr("aria-label", json!(label));
        let mut words = El::new("p", None);
        words.attr("class", json!("ui-stage-about"));
        words.kids = vec![json!({ "t": about })];
        let mut frame = El::new("iframe", None);
        frame.attr("class", json!("ui-stage-frame"));
        frame.attr("title", json!(label));
        frame.attr("sandbox", json!("allow-scripts"));
        frame.attr("allow", json!(""));
        frame.attr("referrerpolicy", json!("no-referrer"));
        frame.attr(
            "srcdoc",
            json!(stage::document(ground, script, &value, &label)),
        );
        let mut button = El::new("button", None);
        button.attr("type", json!("button"));
        button.kids = vec![json!({ "t": stop })];
        let mut view = El::new("div", None);
        view.attr("class", json!("ui-stage-view"));
        view.bools.insert("hidden".into(), json!(true));
        view.kids = vec![frame.json(), button.json()];
        node.kids = vec![words.json(), view.json()];
        node.extra.insert("stage".into(), binding);
        Ok(())
    }

    /// The children of a Graph's region for its diagram `d`
    /// (records/console-design.md D121 to D125). A graph known when the page is
    /// built is placed by `ui_layout::diagram::graph_place` and drawn from
    /// the positions' JSON ([`diagram`]) as one SVG, its nodes and edges
    /// named by the IR's messages, its marks written when they are known and
    /// bound for the runtime when they are live (`marks`). A graph known at
    /// run time alone needs ui-layout's wasm module beside the runtime, which
    /// the writer answers when it carries it ([`crate::LayoutModule`], D125,
    /// D165): it is an empty SVG bound as
    /// `graph` (its value, the IR's messages as parts and the labels' line
    /// height), which the runtime fills with clones of the parts the template
    /// beside it holds and places with the module, and the paragraph that
    /// says why it is not drawn when it cannot be; the runtime sets its
    /// marks, live ones and those known when the page is built, once it is
    /// drawn, and a mark left out marks nothing (D166). The marks of an
    /// edge's state, `enabled`, `maybe` and `failing`, share no index, and an
    /// edge's name says its state; after the drawing, the legend lists the
    /// marks a node or an edge carries (D168).
    fn graph(&mut self, d: &Obj<'m, 'i>, scope: &Scope) -> Result<Vec<Json>, Refusal> {
        let ir = self.ir;
        let (graph, value) = match self.stage(d.req_reference("graph")?, scope)? {
            Staged::Const(v) => (
                Some(
                    diagram::graph_of(&v)
                        .map_err(|why| d.invalid(format!("the graph of a Graph: {why}")))?,
                ),
                None,
            ),
            Staged::Live(_) if !self.front.serves(crate::LAYOUT_WASM) => {
                return Err(d.unsupported(format!(
                    "a state graph known only at run time: the runtime places it with ui-layout's \
                     wasm module, {} and its glue {} beside app.js, which this writer does not \
                     carry: spec-ui builds them in, and a single file is the page alone; a graph known when the page is built is drawn",
                    crate::LAYOUT_WASM,
                    crate::LAYOUT_MODULE
                )));
            }
            Staged::Live(e) => {
                self.live_graph = true;
                (None, Some(e))
            }
        };
        // The texts of its nodes and edges (D121), each known when the page
        // is built and filled with the machine values of its node or edge.
        let mut texts: BTreeMap<&str, String> = BTreeMap::new();
        for r in d.references("messages")? {
            let m = ir.obj(r, "ui::MessageText")?;
            let code = m.req_text("code")?;
            let Some((code, given)) = diagram::MESSAGES.iter().find(|(c, _)| *c == code) else {
                return Err(m.invalid(format!(
                    "the message `{code}`: a Graph names {}",
                    messages::listed(diagram::MESSAGES)
                )));
            };
            let text = match self.runs(m.req_reference("text")?, scope)? {
                Json::String(text) => text,
                _ => {
                    return Err(m.unsupported(format!(
                        "the message `{code}` of a Graph known only at run time: its nodes and \
                         edges are named when the page is built"
                    )));
                }
            };
            messages::parts_json(&text, given)
                .map_err(|why| m.invalid(format!("the message `{code}` of a Graph: {why}")))?;
            if texts.insert(*code, text).is_some() {
                return Err(m.invalid(format!("the message `{code}` of a Graph is given twice")));
            }
        }
        // The marks: known when the page is built, or live. One known when
        // the page is built is checked as a drawn graph's; of a graph known at
        // run time alone it is the literal the runtime applies once the graph
        // is drawn, and one left out, known absent, is no mark (D166). The
        // marks of an edge's state, `enabled`, `maybe` and `failing`, share
        // no index (D168): two known when the page is built that share one
        // are refused here, the runtime refuses the others.
        let mut marks = diagram::Marks::default();
        let mut live = Map::new();
        let mut bound: Vec<&str> = Vec::new();
        for mark in diagram::MARKS {
            let Some(binding) = d.reference(mark)? else {
                continue;
            };
            let value = match self.stage(binding, scope)? {
                Staged::Live(e) => {
                    live.insert(mark.into(), e);
                    bound.push(mark);
                    continue;
                }
                Staged::Const(v) => v,
            };
            let wrong = || {
                d.invalid(format!(
                    "the mark `{mark}` of a Graph is {}: {}",
                    described(&value),
                    match mark {
                        "current" => "the id of a node, a Text",
                        "taken" => "the index of a transition, a Natural",
                        _ => "the indices of transitions, a List<Natural>",
                    }
                ))
            };
            match (mark, &value) {
                ("current", PVal::Text(t)) => marks.current = Some(Some(t.clone())),
                ("current", PVal::Absent | PVal::StoredAbsent) => marks.current = Some(None),
                ("taken", PVal::Absent | PVal::StoredAbsent) => marks.taken = Some(None),
                ("taken", PVal::Nat(n)) => marks.taken = Some(Some(*n)),
                ("enabled" | "maybe" | "failing", PVal::Absent | PVal::StoredAbsent) => {}
                ("enabled" | "maybe" | "failing", PVal::List(items)) => {
                    let mut set = BTreeSet::new();
                    for item in items.iter() {
                        match item {
                            PVal::Nat(n) => {
                                set.insert(*n);
                            }
                            _ => return Err(wrong()),
                        }
                    }
                    match mark {
                        "enabled" => marks.enabled = Some(set),
                        "maybe" => marks.maybe = Some(set),
                        _ => marks.failing = Some(set),
                    }
                }
                _ => return Err(wrong()),
            }
            if !matches!(value, PVal::Absent | PVal::StoredAbsent) {
                bound.push(mark);
            }
        }
        if let Some((t, a, b)) = marks.shared() {
            return Err(d.invalid(format!(
                "the transition {t} is in both the marks `{a}` and `{b}` of a Graph: an index lies \
                 in at most one of `enabled`, `maybe` and `failing` (records/console-design.md \
                 D168)"
            )));
        }
        // An edge takes its state at run time when one of the state marks is
        // live: the runtime then sets the state from every state mark, those
        // known when the page is built among them (D168).
        let states_live = diagram::STATES.iter().any(|s| live.contains_key(*s));
        for mark in diagram::MARKS {
            let applied = graph.is_none() || (states_live && diagram::STATES.contains(&mark));
            if applied
                && !live.contains_key(mark)
                && let Some(literal) = marks.literal(mark)
            {
                live.insert(mark.into(), literal);
            }
        }
        if graph.is_some() && states_live {
            for state in diagram::STATES {
                marks.forget(state);
            }
        }
        // The texts of its nodes and edges (D121), of its edges in the states
        // it binds and of its legend's entries (D168), each known when the
        // page is built and filled with the machine values of its node or
        // edge.
        let mut text = |code: &str| {
            texts.remove(code).ok_or_else(|| {
                d.invalid(format!(
                    "a Graph needs the IR's message that {} (`{code}Message`)",
                    match code {
                        "node" => "names its nodes",
                        "initial" => "names its initial node",
                        "edge" => "names its edges",
                        "maybe" => "names an edge whose guard is undecided, of the mark `maybe`",
                        "failing" => "names an edge whose guard failed, of the mark `failing`",
                        "layout" => "says why a graph known at run time alone is not drawn",
                        _ => "is its legend's entry of a mark it binds",
                    }
                ))
            })
        };
        let texts = diagram::Texts {
            node: text("node")?,
            initial: text("initial")?,
            edge: text("edge")?,
            maybe: if bound.contains(&"maybe") {
                Some(text("maybe")?)
            } else {
                None
            },
            failing: if bound.contains(&"failing") {
                Some(text("failing")?)
            } else {
                None
            },
        };
        let layout = match value {
            Some(_) => Some(text("layout")?),
            None => None,
        };
        let mut keys = Vec::new();
        for mark in &bound {
            let shown = graph
                .as_ref()
                .is_some_and(|g| !live.contains_key(*mark) && marks.carried(g, mark));
            keys.push((*mark, text(diagram::legend_code(mark).as_str())?, shown));
        }
        let legend = diagram::legend(&keys);
        let Some(graph) = graph else {
            // A graph known at run time alone (D125): its value, the IR's
            // messages as parts, each checked against its placeholders above,
            // and the labels' line height, beside the live marks.
            let mut parts = Map::new();
            for (code, text) in [
                ("node", Some(&texts.node)),
                ("initial", Some(&texts.initial)),
                ("edge", Some(&texts.edge)),
                ("maybe", texts.maybe.as_ref()),
                ("failing", texts.failing.as_ref()),
                ("layout", layout.as_ref()),
            ] {
                let Some(text) = text else {
                    continue;
                };
                let given = diagram::MESSAGES
                    .iter()
                    .find(|(c, _)| *c == code)
                    .map(|(_, g)| *g)
                    .unwrap_or(&[]);
                let p = messages::parts_json(text, given)
                    .map_err(|why| d.invalid(format!("the message `{code}` of a Graph: {why}")))?;
                parts.insert(code.into(), p);
            }
            let mut out = diagram::live_parts();
            out[0]["graph"] = json!({
                "value": value,
                "messages": parts,
                "line": diagram::LINE,
            });
            if !live.is_empty() {
                out[0]["marks"] = Json::Object(live);
            }
            out.extend(legend);
            return Ok(out);
        };
        let request = diagram::request(&graph);
        let placed = ui_layout::diagram::graph_place(&request);
        if !placed.error.is_empty() {
            return Err(d.invalid(format!("the graph of a Graph: {}", placed.error)));
        }
        let fit = &placed.value.fit;
        if fit.layout.is_none() {
            return Err(d.unsupported(format!(
                "the graph of a Graph: the layout library refuses it as unsupported ({}): {}",
                fit.reason,
                match fit.reason.as_str() {
                    "invalid-extent" => "a graph without a node",
                    "invalid-label" => "a label box that is no box",
                    "pitch-limit" => "its node labels need a pitch above 112 units",
                    _ => "a reason the writer does not know",
                }
            )));
        }
        if placed.value.unplaced >= 0 {
            return Err(d.unsupported(format!(
                "the graph of a Graph: the layout library finds no clear place for the label of \
                 edge {} within its widenings (label-limit, records/console-design.md D124)",
                placed.value.unplaced + 1
            )));
        }
        let positions = diagram::positions_json(&placed.value);
        let mut svg = diagram::draw(&positions, &graph, &texts, &marks, states_live)
            .map_err(|why| d.invalid(format!("the graph of a Graph: {why}")))?;
        if !live.is_empty() {
            svg["marks"] = Json::Object(live);
        }
        let mut out = vec![svg];
        out.extend(legend);
        Ok(out)
    }

    /// An element (§4.1): its checks, its semantics, its events and the scope
    /// it gives its content ([`Compiler::element_before`]), its children
    /// compiled at the place it gives them, then its node
    /// ([`Compiler::element_node`]). Each half has a frame of its own, which
    /// the recursion through the children does not hold: a level of a page's
    /// nesting takes this frame, a box of what the node needs, and the frames
    /// of `bodies` and `body` (records/console-design.md D137, D149).
    fn element(
        &mut self,
        el: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Vec<Json>, Refusal> {
        let before = self.element_before(el, scope, place)?;
        let kids = self.bodies(&before.children, &before.child_scope, &before.child_place)?;
        self.element_node(el, scope, place, before, kids)
    }

    /// The half of an element before its children (D149): the rules of
    /// `ui::Element` the page relies on, its semantics, its messages, its
    /// events, the scope its content sees and the place its children take.
    #[inline(never)]
    fn element_before(
        &mut self,
        el: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
    ) -> Result<Box<Before<'m>>, Refusal> {
        let ir = self.ir;
        // The form scope and the submission a call of this form binds
        // (D142): the root element of the called body takes them.
        let forward = self.forward.take();
        let pressed = self.press.take();
        let id = el.req_text("id")?;
        if id.is_empty() {
            return Err(el.invalid("an empty ID"));
        }
        let kind = el.req_member("kind")?;
        if el.has("layout") {
            return Err(el.unsupported(
                "a layout request: layout is computed by the layout library, whose \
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
        // The tone of a badge or a trend (records/console-design.md D100), or
        // the value its mapping gives a tone, at run time when the value is
        // live (D101).
        let tone = match el.reference("appearance")? {
            Some(a) => self.tone(&ir.obj(a, "ui::Appearance")?, scope, el)?,
            None => None,
        };
        // A link or a button holds no link, in its text or below it.
        let holds_links = !place.interactive
            && kind != "Link"
            && !matches!(
                control,
                Some("SubmitButton" | "ActionButton" | "CopyButton")
            );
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
        let facet = match el.reference("facet")? {
            Some(f) => facet_name(&self.runs(f, scope)?).map_err(|why| el.invalid(why))?,
            None => None,
        };
        // The accessible name of a Disclosure apart from the label its
        // summary shows (D152): a text, or the parts of a message filled for
        // each row; none when empty.
        let accessible_name = match el.reference("semantics")? {
            Some(s) => match ir.obj(s, "ui::Semantics")?.reference("accessibleName")? {
                Some(n) => match self.runs(n, scope)? {
                    Json::String(text) if text.is_empty() => None,
                    parts => Some(parts),
                },
                None => None,
            },
            None => None,
        };
        // Whether a Disclosure's action is available (D173): a Boolean known
        // when the page is built, or an expression of the program the
        // runtime evaluates on each change; none when absent, which leaves
        // it to the Available notes the disclosure holds (D116).
        let available = match el.reference("available")? {
            Some(a) => match self.stage(a, scope)? {
                Staged::Const(PVal::Absent) => None,
                Staged::Const(PVal::Bool(b)) => Some(json!(b)),
                Staged::Const(v) => {
                    return Err(el.invalid(format!(
                        "the availability of a Disclosure is {}; it is a Bool",
                        described(&v)
                    )));
                }
                Staged::Live(e) => Some(json!({ "istrue": e })),
            },
            None => None,
        };
        // The closed set of a Choice's members, which a member of
        // spec-model/2 names (D150): a text known when the page is built,
        // none when empty or absent, or the parts of one known only at run
        // time, such as a parameter's enum in the data, which the runtime
        // writes as the fieldset's attribute and reads when it drafts (D151).
        let closed_set = match el.reference("closedSet")? {
            Some(c) => match self.runs(c, scope)? {
                Json::String(text) if text.is_empty() => None,
                parts => Some(parts),
            },
            None => None,
        };
        // A meter's range, parts and best value (D105), each a number.
        let mut numbers = Vec::new();
        for name in METER {
            if let Some(r) = el.reference(name)? {
                numbers.push((name, self.runs(r, scope)?));
            }
        }
        let meter = kind == "Text" && role == Some("Meter");
        let markdown = kind == "Text" && role.is_some_and(|r| r.eq_ignore_ascii_case("markdown"));
        // A code editor's and a code view's markers, lines and file, the Tab
        // key's indentation and a draft's first text (D129, D131, D134 to D136).
        let code = CodeRefs {
            markers: el.reference("markers")?,
            lines: el.reference("lines")?,
            file: el.reference("file")?,
            tab_indents: el.reference("tabIndents")?,
            view: false,
        };
        let initial = el.reference("initial")?;
        let children = el.references("children")?;
        let as_name = match &forward {
            Some(f) => Some(f.name.as_str()),
            None => el.text("as")?,
        };
        let control = control.unwrap_or("");
        let container = matches!(
            kind,
            "Column" | "Row" | "Grid" | "Stack" | "Scroll" | "Group"
        );

        // The rules of ui::Element the page relies on.
        if kind == "Host" {
            return Err(el.unsupported(
                "the kind Host: a host leaf is supplied by the application, which a static page \
                 has not",
            ));
        }
        let rows = self.rows(el, scope, control)?;
        let opened = self.opened(el, scope, control)?;
        let stays = self.stays(el, scope, control)?;
        if decorative && kind != "Image" {
            return Err(el.invalid("only an image is decorative"));
        }
        // An image shows the picture of its source, a resource the build
        // ships (D161), and only an image has one.
        let source = el.reference("source")?;
        if source.is_some() && kind != "Image" {
            return Err(el.invalid("a source belongs to an Image"));
        }
        if kind == "Image" && source.is_none() {
            return Err(el.invalid(
                "an image shows the picture of its source, a std::core::Resource of placement \
                 Product the build ships: it names none",
            ));
        }
        if el.has("capability") {
            return Err(el.invalid("a capability belongs to a Host"));
        }
        holds(el, kind, text.is_some(), !children.is_empty())?;
        // A link or a button holds no other interactive element (§4, D203):
        // a press would answer to both.
        if place.interactive
            && (matches!(kind, "Link" | "Button" | "Stage")
                || !matches!(control, "" | "AccessNotice" | "FilterCount"))
        {
            return Err(el.invalid(format!(
                "a {} inside a link or a button: an interactive element holds no other",
                if control.is_empty() { kind } else { control }
            )));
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
            "Bar" => Some(("a BarList", matches!(place.parent, Some(Parent::Bars)))),
            "RingPart" => Some((
                "a Ring or a Strip",
                matches!(place.parent, Some(Parent::Ring)),
            )),
            "DescriptionGroup" => Some((
                "a DescriptionList",
                matches!(place.parent, Some(Parent::Descriptions)),
            )),
            "DescriptionTerm" | "DescriptionDetails" => Some((
                "a DescriptionGroup",
                matches!(place.parent, Some(Parent::DescriptionGroup)),
            )),
            _ => None,
        };
        if let Some((parent, false)) = parent_of {
            return Err(el.invalid(format!("a {kind} is a child of {parent}")));
        }
        // A summary is what a person presses to open its disclosure, so
        // nothing in it answers a press of its own (D186).
        if matches!(place.parent, Some(Parent::Summary))
            && kind == "Text"
            && (!control.is_empty()
                || !matches!(role, None | Some("Paragraph" | "Heading" | "Subheading")))
        {
            return Err(el.invalid(
                "a Summary holds texts, headings and pictures, no control, status or code",
            ));
        }
        if control == "Summary" {
            if !matches!(place.parent, Some(Parent::Disclosure)) {
                return Err(el.invalid("a Summary is the first part of a Disclosure"));
            }
            if label.is_some() {
                return Err(el.invalid("a Summary has no label: it is named by what it holds"));
            }
        }
        let document = DOCUMENT.contains(&kind);
        if document && (role.is_some() || label.is_some() && kind != "Table") {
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
        if el.has("diagram") != (kind == "Graph") {
            return Err(el.invalid(if kind == "Graph" {
                "a Graph needs its diagram, the graph it draws"
            } else {
                "a diagram belongs to a Graph"
            }));
        }
        if el.has("drawing") != (kind == "Stage") {
            return Err(el.invalid(if kind == "Stage" {
                "a Stage needs its drawing, the script that makes it"
            } else {
                "a drawing belongs to a Stage"
            }));
        }
        let points = el.reference("points")?;
        if points.is_some() != (kind == "Line") {
            return Err(el.invalid(if kind == "Line" {
                "a Line needs its points (`points`)"
            } else {
                "points belong to a Line"
            }));
        }
        if kind == "Line" && !children.is_empty() {
            return Err(el.invalid("a Line holds no children: it draws its points"));
        }
        if kind == "Line" && (role.is_some() || label.is_some()) {
            return Err(el.unsupported(format!(
                "a Line with {}: its text is its message `past`",
                if role.is_some() { "a role" } else { "a label" }
            )));
        }
        let timed = |name: &str| el.has(name);
        if (timed("since") || timed("at")) != (kind == "Time") {
            return Err(el.invalid(if kind == "Time" {
                "a Time shows how long something took (`since`) or when it was (`at`)"
            } else {
                "a time belongs to a Time"
            }));
        }
        if timed("at") && timed("since") || !timed("since") && (timed("until") || timed("asOf")) {
            return Err(el.invalid(
                "a Time shows how long something took, `since` with `until` and `asOf`, or when \
                 it was, `at`: one of the two",
            ));
        }
        if kind == "Time" && !children.is_empty() {
            return Err(el.invalid("a Time holds no children: it shows its times"));
        }
        if kind == "Time" && (role.is_some() || label.is_some()) {
            return Err(el.unsupported(format!(
                "a Time with {}: its text is what it shows",
                if role.is_some() { "a role" } else { "a label" }
            )));
        }
        figure_place(el, kind, text.is_some() || !children.is_empty())?;
        if kind == "Graph" && !children.is_empty() {
            return Err(el.invalid("a Graph holds no children: it draws its diagram"));
        }
        if kind == "Stage" && !children.is_empty() {
            return Err(el.invalid("a Stage holds no children: its script draws it"));
        }
        if as_name.is_some() && control != "Form" {
            return Err(el.invalid("a form scope belongs to a Form"));
        }
        if field.is_some()
            && !matches!(
                control,
                "TextField"
                    | "NaturalField"
                    | "IntegerField"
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
        if value.is_some()
            && !matches!(control, "Option" | "CopyButton")
            && !meter
            && !markdown
            && !matches!(kind, "Bar" | "RingPart")
        {
            return Err(el.invalid(
                "a value belongs to an Option, a CopyButton, a meter (a Text of role Meter), a Bar \
                 or a RingPart",
            ));
        }
        if !numbers.is_empty() && !(meter && control.is_empty()) {
            return Err(el.invalid(
                "a range, a low or high part and a best value (min, max, low, high, optimum)                  belong to a meter, a Text of role Meter",
            ));
        }
        if matches!(kind, "BarList" | "Bar") && role.is_some() {
            return Err(el.unsupported(format!(
                "a {kind} with a role: the kind of a bar list and of a bar is its semantics"
            )));
        }
        if matches!(kind, "Ring" | "RingPart" | "Strip") && role.is_some() {
            return Err(el.unsupported(format!(
                "a {kind} with a role: the kind of a ring, of a strip and of its part is its semantics"
            )));
        }
        // A code block takes a label, the name of the box its lines scroll in
        // (D228).
        let text_alone = matches!(kind, "Text" | "Heading")
            && matches!(
                control,
                "" | "AccessNotice" | "FilterCount" | "Option" | "Checkbox"
            )
            && !matches!(role, Some("Meter" | "Code"));
        if matches!(kind, "Bar" | "RingPart") && label.is_some()
            || text_alone && given(&label).is_some()
        {
            return Err(el.invalid(format!("a {kind} is named by its text, and takes no label")));
        }
        if matches!(kind, "Link" | "Button")
            && let Some(other) = role.filter(|r| *r != kind)
        {
            return Err(el.unsupported(format!(
                "a {kind} of role {other}: the kind of a link and of a button is its role"
            )));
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
        if initial.is_some() && !matches!(control, "TextField" | "CodeEditor" | "Choice") {
            return Err(el.invalid(
                "a draft's first text from the data (`initial`) belongs to a TextField, a \
                 CodeEditor or a Choice",
            ));
        }
        if language.is_some() && !(kind == "Text" && role == Some("Code") && control.is_empty()) {
            return Err(el.invalid("a language belongs to a code block, a Text of role Code"));
        }
        if accessible_name.is_some() && control != "Disclosure" {
            return Err(el.invalid(
                "an accessible name apart from the label belongs to a Disclosure, whose summary \
                 shows the label",
            ));
        }
        if available.is_some() && control != "Disclosure" {
            return Err(el.invalid(
                "an availability belongs to a Disclosure, which a row of actions shows or hides \
                 by it",
            ));
        }
        if closed_set.is_some() && control != "Choice" {
            return Err(el.invalid("a closed set belongs to a Choice"));
        }
        // Rows and the filters that choose which of them show (D187).
        if facet.is_some() != (control == "Filter")
            && !(kind == "Text" && control.is_empty() && matches!(role, None | Some("Paragraph")))
        {
            return Err(el.invalid(if control == "Filter" {
                "a Filter needs the facet of the rows it chooses by (`facet`)"
            } else {
                "a facet belongs to a Filter, or to a Text of a row whose text is its value"
            }));
        }
        if matches!(control, "Filter" | "FilterCount") && place.filtered.is_none() {
            return Err(el.invalid(format!(
                "a {control} stands in a Filtered, beside the rows it is about"
            )));
        }
        if control == "Filtered" && place.filtered.is_some() {
            return Err(el.invalid("a Filtered in a Filtered: a row has one set of filters"));
        }
        // The runtime reads one chosen value for each facet, so the choice of
        // a second filter would replace the first one's without a word.
        if let (Some(facets), Some(name), "Filter") = (&place.filtered, &facet, control)
            && (!facets.borrow_mut().insert(name.clone()) || place.repeated)
        {
            return Err(el.invalid(format!(
                "a second Filter of the facet `{name}` in a Filtered: its rows have one filter \
                 for each facet"
            )));
        }
        let container_control = matches!(
            control,
            "Form"
                | "Tabs"
                | "Tab"
                | "Dialog"
                | "Disclosure"
                | "Menu"
                | "Summary"
                | "Filtered"
                | "Filter"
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
        let (what, codes) = if kind == "Line" {
            ("a Line".into(), Some(messages::LINE))
        } else if let Some(total) = el.member("total")? {
            let codes = match total {
                "Largest" => messages::LARGEST,
                _ => messages::TOTAL,
            };
            ("a Cell with a total".into(), Some(codes))
        } else if el.has("number") || el.has("duration") {
            ("a Cell with a figure".into(), Some(messages::FIGURE))
        } else if kind == "Table" {
            ("a Table".into(), Some(messages::EMPTY))
        } else {
            (format!("a {control}"), messages::codes(control))
        };
        let texts = match codes {
            None if !message_refs.is_empty() => {
                return Err(el.invalid(
                    "messages belong to a TextField, a NaturalField, an IntegerField, a \
                     DecimalField, a DurationField, a ListField, a MapField, an OptionalField, a \
                     CodeEditor, a CodeView, a FilterCount, a CopyButton, a Form, a Line, a Table, a Collection or \
                     a Cell with a figure",
                ));
            }
            None => Map::new(),
            Some(codes) => self.message_texts(&message_refs, scope, codes, &what)?,
        };
        // A TextField and a Choice name their one case, `changed`, where they
        // take a first text or option from the data (D136, D244).
        if let Some(codes) = codes
            && control != "Form"
            && codes != messages::EMPTY
            && (!matches!(control, "TextField" | "Choice") || initial.is_some())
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
        // A form that binds Change in place of Submit sends itself as the
        // person changes an entry (records/page-decisions.md D246).
        let mut changes = forward.as_ref().is_some_and(|f| f.changes);
        for eb in el.references("events")? {
            let eb = ir.obj(eb, "ui::EventBinding")?;
            let event = eb.req_member("event")?;
            let slot = match event {
                "Submit" | "Change" if control == "Form" => {
                    if submit.is_some() {
                        return Err(
                            eb.invalid("a form binds one event: Submit, or Change in its place")
                        );
                    }
                    changes = event == "Change";
                    &mut submit
                }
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
                        "the event {other} on {what}: the page binds Submit or Change on a form \
                         and Press on a button"
                    )));
                }
            };
            if slot.is_some() {
                return Err(eb.invalid(format!("a second binding of {event}")));
            }
            if (as_name.is_some() || event == "Change")
                && eb.req_member("concurrency")? != "Exclusive"
            {
                return Err(eb.invalid(if event == "Change" {
                    "a form that sends itself on Change sends one request at a time: Exclusive"
                } else {
                    "a form with a scope submits exclusively"
                }));
            }
            *slot = Some(eb);
        }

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
                    | "IntegerField"
                    | "DecimalField"
                    | "DurationField"
                    | "CodeEditor"
                    | "CodeView"
                    | "Checkbox"
                    | "Choice"
                    | "Option"
                    | "Tabs"
                    | "Tab"
                    | "Disclosure"
                    | "Menu"
                    | "OptionalField"
                    | "ListField"
                    | "MapField"
                    | "Filter"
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
        let mut scope_var = forward.as_ref().map(|f| f.var.clone());
        let child_scope = match as_name {
            Some(_) if forward.is_some() => scope.clone(),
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
            None => forward.map(|f| f.submit),
        };
        if submit.as_ref().is_some_and(|s| s.get("run").is_some()) {
            return Err(el.invalid(
                "a form submits an action on a run: a run starts and stops by a button's Press",
            ));
        }
        let press = match press {
            Some(eb) if pressed.is_some() => {
                return Err(eb.invalid(
                    "a button binds Press of its own, which a call that binds its Press would hide",
                ));
            }
            Some(eb) => Some(self.action(&eb, &child_scope)?),
            None => pressed,
        };
        let parent = match (kind, control) {
            (_, "Tabs") => Some(Parent::Tabs(Rc::new(Cell::new(false)))),
            (_, "Choice") => Some(Parent::Choice {
                required: required.clone(),
                opens: rows.is_some(),
            }),
            (_, "Disclosure") => Some(Parent::Disclosure),
            (_, "Summary") => Some(Parent::Summary),
            (_, "Filter") => Some(Parent::Filter(Rc::new(Cell::new(false)))),
            ("OrderedList" | "UnorderedList", _) => Some(Parent::List),
            ("Table", _) => Some(Parent::Table),
            ("TableRow", _) => Some(Parent::Row),
            ("BarList", _) => Some(Parent::Bars),
            ("Ring" | "Strip", _) => Some(Parent::Ring),
            ("DescriptionList", _) => Some(Parent::Descriptions),
            ("DescriptionGroup", _) => Some(Parent::DescriptionGroup),
            _ => None,
        };
        // A landmark of the page (D106): its banner, content information
        // and main content are known when the page is built, apart from one
        // another, and the page has one Main.
        let landmark = match role {
            Some(r) if container && control.is_empty() => {
                LANDMARKS.iter().find(|(l, _)| *l == r).map(|(l, _)| *l)
            }
            _ => None,
        };
        if let Some(l) = landmark.filter(|l| *l != "Navigation") {
            if place.live {
                return Err(el.unsupported(format!(
                    "a {l} known only at run time: the landmarks of a page are written when it                      is built"
                )));
            }
            if let Some(outer) = place.landmark {
                return Err(el.invalid(format!(
                    "a {l} inside a {outer}: a page's Header, Main and Footer lie apart from one                      another and from its Navigation"
                )));
            }
            if l == "Header" {
                self.header = true;
            }
            if l == "Main" {
                if self.main {
                    return Err(el.invalid("a second Main: a page has one main content"));
                }
                self.main = true;
            } else if self.outside_main.is_none() {
                self.outside_main = Some(el.invalid(format!(
                    "a {l} in a page without a Main: the page's own main element would hold it,                      where it is no landmark; put the page's content in a Main beside it"
                )));
            }
        }
        let mut child_place = place.inside(parent);
        if control == "Form" {
            child_place.form = self.form_use(submit.as_ref());
        }
        if control == "Filtered" {
            child_place.filtered = Some(Rc::default());
            child_place.repeated = false;
        }
        child_place.landmark = landmark.or(place.landmark);
        child_place.log |= role == Some("Log");
        child_place.interactive |= matches!(kind, "Link" | "Button");
        if ENTRIES.contains(&control) {
            child_place = child_place.live();
        }
        Ok(Box::new(Before {
            local,
            kind,
            role,
            control,
            label,
            buttons,
            decorative,
            source,
            heading,
            variant,
            tone,
            text,
            field,
            required,
            value,
            language,
            closed_set,
            facet,
            accessible_name,
            available,
            opened,
            stays,
            rows,
            numbers,
            meter,
            code,
            initial,
            children,
            container,
            what,
            codes,
            texts,
            submit,
            changes,
            press,
            scope_var,
            landmark,
            child_scope,
            child_place,
        }))
    }

    /// The half of an element after its children `kids` (D149): the HTML its
    /// kind and control map to (§4.1), with its tone, its scope and its
    /// submission or press.
    #[inline(never)]
    fn element_node(
        &mut self,
        el: &Obj<'m, 'i>,
        scope: &Scope,
        place: &Place,
        before: Box<Before<'m>>,
        kids: Vec<Json>,
    ) -> Result<Vec<Json>, Refusal> {
        let ir = self.ir;
        let Before {
            local,
            kind,
            role,
            control,
            label,
            buttons,
            decorative,
            source,
            heading,
            variant,
            tone,
            text,
            field,
            required,
            value,
            language,
            closed_set,
            facet,
            accessible_name,
            available,
            opened,
            stays,
            rows,
            numbers,
            meter,
            code,
            initial,
            container,
            what,
            codes,
            texts,
            submit,
            changes,
            press,
            scope_var,
            landmark,
            children,
            ..
        } = *before;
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

        let mut node = El::new("div", Some(local));
        match (kind, control) {
            (_, "Form") => {
                node.tag = "form";
                node.attr("class", kind_class(kind));
                node.attr("aria-label", need_label("Form")?);
                // The page shows the form scope's `error` or its `note`: each
                // of its cases has the IR's message (D83, D208).
                let (errors, notes) =
                    messages::FORM.split_at(messages::FORM.len() - messages::FORM_NOTE);
                for (field, codes) in [("error", errors), ("note", notes)] {
                    if let Some(var) = &scope_var
                        && reads(&kids, var, field)
                    {
                        Self::require_messages(el, &texts, codes, &what)?;
                    }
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
                // The line stands before the entries, so the last of them
                // stays the last one of the list (D225).
                if let Some(text) = said_empty(&texts)
                    && !figure::stands(&node.kids, "li")
                {
                    let line = json!({
                        "el": "li", "a": { "class": "ui-empty" }, "c": [{ "t": text }],
                    });
                    node.kids.insert(0, line);
                }
            }
            (_, "Choice") if rows.is_some() => {
                // A list that opens (records/page-decisions.md D247): one
                // line under its label, whose first option stands for no
                // answer and is no entry of the list.
                node.attr("class", variant_class(&[json!("ui-field")]));
                let mut list = El::new("select", None);
                list.attr("id", json!([{ "path": 0, "s": "-input" }]));
                list.attr("name", need_field("Choice")?);
                list.attr("data-value", json!("member"));
                if let Some(set) = &closed_set {
                    list.attr("data-closed-set", set.clone());
                }
                list.bools.insert("required".into(), required.clone());
                list.kids = vec![json!({
                    "el": "option",
                    "a": { "value": "" },
                    "b": { "hidden": true },
                    "c": [{ "t": "\u{2013}" }],
                })];
                list.kids.extend(kids);
                let first = initial.is_some();
                if let Some(first) = initial {
                    node.attr("data-draft", json!(""));
                    list.extra.insert("initial".into(), first);
                    list.extra.insert("messages".into(), Json::Object(texts));
                    list.extra.insert("label".into(), need_label("Choice")?);
                }
                node.kids = vec![
                    json!({
                        "el": "label",
                        "a": { "for": [{ "path": 0, "s": "-input" }] },
                        "c": [{ "t": need_label("Choice")? }],
                    }),
                    list.json(),
                ];
                if first {
                    node.kids.push(changed_note());
                }
            }
            (_, "Choice") => {
                // The fieldset holds the form key and its radios are one group,
                // named by the Choice's instance path, so the choices of a
                // list's entries are groups of their own (D78).
                node.tag = "fieldset";
                node.attr("class", class(&[json!(kind), json!("ui-choice")], &variant));
                node.attr("name", need_field("Choice")?);
                node.attr("data-value", json!("member"));
                if let Some(set) = &closed_set {
                    node.attr("data-closed-set", set.clone());
                }
                node.kids = vec![legend(need_label("Choice")?)];
                node.kids.extend(kids);
                // Its first option from the data (D244), as a field's first text.
                if let Some(first) = initial {
                    node.attr("data-draft", json!(""));
                    node.extra.insert("initial".into(), first);
                    node.extra.insert("messages".into(), Json::Object(texts));
                    node.extra.insert("label".into(), need_label("Choice")?);
                    node.kids.push(changed_note());
                }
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
            (_, "Disclosure" | "Menu") => {
                // A disclosure (D110): the native details element, closed at
                // first unless the page opens it (D241), its summary the label the person opens it by, its
                // content in a body below. The browser keeps it open or closed
                // while the runtime fills the live places around it. An
                // accessible name apart from the label (D152) names the group
                // and its summary, which still shows the label. An available
                // one (D173) carries the state `data-available`, written when
                // it is true when the page is built and set by the runtime
                // while its expression is; the style sheet reads it beside an
                // Available note it holds (D116). A Disclosure without a label
                // is opened by its first part, its Summary (D186). A Menu is one
                // with a label (D183), marked by the class `ui-menu`, which the
                // runtime closes it by.
                node.tag = "details";
                let mut marks = vec![json!(kind), json!("ui-disclosure")];
                let mut label = label.clone();
                if control == "Menu" {
                    marks.push(json!("ui-menu"));
                    label = Some(need_label("Menu")?);
                }
                node.attr("class", class(&marks, &variant));
                if let Some(on) = &available {
                    node.bools.insert("data-available".into(), on.clone());
                }
                if opened {
                    node.bools.insert("open".into(), json!(true));
                }
                let (mut summary, body) =
                    disclosure_parts(label, kids).map_err(|why| el.invalid(why))?;
                if let Some(name) = &accessible_name {
                    node.attr("aria-label", name.clone());
                    summary["a"]["aria-label"] = name.clone();
                }
                node.kids = vec![
                    summary,
                    json!({ "el": "div", "a": { "class": "ui-disclosure-body" }, "c": body }),
                ];
            }
            (_, "Filtered") => {
                // Rows and their filters (D187): the runtime hides the rows a
                // filter does not choose; without it every row shows and the
                // style sheet hides the filters.
                node.attr(
                    "class",
                    class(&[json!(kind), json!("ui-filtered")], &variant),
                );
                node.group_name(&label);
                node.extra.insert("filtered".into(), json!(true));
                node.kids = kids;
            }
            (_, "Filter") => {
                // A choice of one value of the facet it names: its radios are
                // one group, named by its instance path, the first one chosen.
                node.tag = "fieldset";
                node.attr("class", class(&[json!(kind), json!("ui-filter")], &variant));
                node.attr("data-filter", json!(facet));
                node.kids = vec![legend(need_label("Filter")?)];
                node.kids.extend(kids);
            }
            (_, "Summary") => {
                // The part a person opens a disclosure by (D186): a summary
                // element, which holds phrases, so its texts are spans.
                node.tag = "summary";
                node.attr("class", kind_class(kind));
                node.kids = kids;
            }
            (_, "Dialog") => {
                return Err(el.unsupported(
                    "the control Dialog: a dialog opens on a bound command, which the page does \
                     not bind yet",
                ));
            }
            (_, "") if container => {
                // A landmark is its element, named by its label when it has
                // one (D106).
                if let Some((_, tag)) = LANDMARKS.iter().find(|(l, _)| Some(*l) == landmark) {
                    node.tag = tag;
                    if let Some(l) = given(&label) {
                        node.attr("aria-label", l);
                    }
                } else if role == Some("Log") {
                    // The lines a run in the page writes
                    // (records/run-host-design.md §3.2): a polite live region
                    // whose new lines are read, named by its label. Its
                    // lines scroll in it, so it has a place in the tab order
                    // (D228).
                    node.tag = "div";
                    node.attr("role", json!("log"));
                    node.attr("tabindex", json!("0"));
                    let Some(l) = label.clone().filter(|l| l != &json!("")) else {
                        return Err(el.invalid("a log needs its label, its accessible name"));
                    };
                    node.attr("aria-label", l);
                } else if !matches!(role, None | Some("Group")) {
                    return Err(el.unsupported(format!(
                        "a {kind} of role {} without its control",
                        role.unwrap_or_default()
                    )));
                } else {
                    node.group_name(&label);
                }
                node.attr("class", kind_class(kind));
                node.kids = kids;
            }
            ("Text", "") if meter => {
                // A meter (D105): its value within its range, each a number
                // known when the page is built or filled by the runtime, an
                // absent one left out; named by its label, its text what a
                // reader without the gauge gets.
                node.tag = "meter";
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                let value = value
                    .clone()
                    .ok_or_else(|| el.invalid("a meter needs its value (`value`)"))?;
                let mut known = BTreeMap::new();
                for (name, parts) in std::iter::once(("value", value)).chain(numbers.clone()) {
                    match &parts {
                        Json::String(t) if t.is_empty() && name == "value" => {
                            return Err(el.invalid("a meter needs its value (`value`)"));
                        }
                        Json::String(t) if t.is_empty() => continue,
                        Json::String(t) => {
                            let units = decimal_units(t).ok_or_else(|| {
                                el.invalid(format!(
                                    "the meter's {name} `{t}`: a number is digits, optionally a                                      point and at most 9 digits after it"
                                ))
                            })?;
                            known.insert(name, units);
                        }
                        _ => {}
                    }
                    node.attr(name, parts);
                }
                if let (Some(min), Some(max)) = (known.get("min"), known.get("max"))
                    && min > max
                {
                    return Err(el.invalid("a meter's min is above its max"));
                }
                node.attr("aria-label", need_label("meter")?);
                node.kids = text_nodes();
            }
            (
                "Text",
                "TextField" | "NaturalField" | "IntegerField" | "DecimalField" | "DurationField",
            ) => {
                // A decimal, a duration and a whole number always need a
                // value, which the runtime reads as contracts §1 writes it
                // when the form is submitted; an entry it does not take is
                // named in the field's error message, which blocks the
                // submission (D76, D145).
                let checked = matches!(control, "IntegerField" | "DecimalField" | "DurationField");
                if control == "IntegerField" {
                    integer_use(el, place)?;
                }
                node.attr("class", variant_class(&[json!("ui-field")]));
                let mut input = El::new("input", None);
                match rows {
                    None => input.attr("type", json!("text")),
                    Some(rows) => {
                        input.tag = "textarea";
                        input.attr("rows", json!(rows.to_string()));
                    }
                }
                input.attr("id", json!([{ "path": 0, "s": "-input" }]));
                input.attr("name", need_field(control)?);
                input.attr(
                    "data-value",
                    json!(match control {
                        "NaturalField" => "nat",
                        "IntegerField" => "int",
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
                // from the data (D136).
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
                // A code editor and a code view (D129, D135): the parts of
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
                // markers and a change under its draft (D129, D136).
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
            ("Text", "Option")
                if matches!(place.parent, Some(Parent::Choice { opens: true, .. })) =>
            {
                // An entry of a list that opens (records/page-decisions.md
                // D247): the browser draws it, as plain text alone.
                let text = text_nodes();
                if text.iter().any(|part| part.get("t").is_none()) {
                    return Err(el.unsupported(
                        "an Option with more than plain text in a Choice of one line \
                         (rows={1}): the browser draws the entries of its list as text",
                    ));
                }
                node.tag = "option";
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.attr("value", value.clone().unwrap_or(json!([{ "path": 0 }])));
                node.kids = text;
            }
            ("Text", "Option") => {
                // An Option of a Filter without a value stands for every row,
                // and the first one is chosen until the person chooses (D187).
                let (required, own, first) = match &place.parent {
                    Some(Parent::Choice { required, .. }) => {
                        (required.clone(), json!([{ "path": 0 }]), false)
                    }
                    Some(Parent::Filter(placed)) => {
                        let first = !placed.get() && !place.live;
                        placed.set(true);
                        (json!(false), json!(""), first)
                    }
                    _ => {
                        return Err(
                            el.invalid("an Option is a direct child of a Choice or a Filter")
                        );
                    }
                };
                node.tag = "label";
                node.attr("class", variant_class(&[json!("ui-option")]));
                let mut input = El::new("input", None);
                input.attr("type", json!("radio"));
                // The group of the radios is the Choice: its instance path, the
                // path of the element around this option (D78).
                input.attr("name", json!([{ "path": 1 }]));
                input.attr("value", value.clone().unwrap_or(own));
                input.bools.insert("required".into(), required);
                if first {
                    input.bools.insert("checked".into(), json!(true));
                }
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
                // A label names the button in place of its text, such as the
                // row it acts on, filled per row (D146); an absent one, the
                // empty text, leaves the button named by its text.
                if let Some(label) = given(&label) {
                    node.attr("aria-label", label);
                }
                if let Some(on) = stays {
                    node.attr("aria-pressed", on);
                }
                node.kids = text_nodes();
            }
            ("Text", "CopyButton") => {
                let text = value
                    .clone()
                    .ok_or_else(|| el.invalid("a CopyButton needs the text it copies (`value`)"))?;
                node.attr("class", variant_class(&[json!("ui-copy")]));
                copy_button(&mut node, text, given(&label), text_nodes(), &texts);
            }
            ("Text", "FilterCount") => {
                // How many rows show, which the runtime writes at its start and on
                // each choice; until then its own text stands.
                node.tag = "p";
                node.attr("role", json!("status"));
                node.attr("class", variant_class(&[json!("ui-filter-count")]));
                node.extra
                    .insert("messages".into(), Json::Object(texts.clone()));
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
            ("Text", "") if role == Some("Brand") => {
                // The brand of the page (D118): its heading of level 1 in its
                // Header, once per page, which an overlay's brand fills with
                // its logo, decorative beside its name.
                if place.landmark != Some("Header") {
                    return Err(el.invalid(
                        "a Brand outside a Header: the brand of a page stands in its banner",
                    ));
                }
                if place.live {
                    return Err(el.unsupported(
                        "a Brand known only at run time: the brand of a page is written when it \
                         is built",
                    ));
                }
                if self.brand {
                    return Err(el.invalid("a second Brand: a page has one brand"));
                }
                self.brand = true;
                node.tag = "h1";
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = match self.fill {
                    Some(fill) => brand_nodes(fill),
                    None => text_nodes(),
                };
            }
            ("Text", "") if role.is_some_and(|r| r.eq_ignore_ascii_case("markdown")) => {
                if place.live {
                    return Err(el.unsupported(
                        "a Markdown document known only at run time: markdown is rendered when the \
                         page is built",
                    ));
                }
                let doc_ref = match value.as_ref() {
                    Some(Json::String(r)) if !r.trim().is_empty() => r.as_str(),
                    _ => {
                        return Err(el.invalid(
                            "a Markdown Text needs its document resource reference (`value`)",
                        ));
                    }
                };
                let (text, _) = markdown::read(self.ir, doc_ref, self.resources, el)?;
                let html = markdown::render_html(text);
                node.tag = "div";
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = vec![json!({ "raw": html })];
            }
            ("Text", "") => {
                let phrase = matches!(place.parent, Some(Parent::Summary));
                let (tag, status) = match role {
                    None | Some("Paragraph") if phrase => ("span", false),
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
                if let Some(name) = &facet {
                    node.attr("data-facet", json!(name));
                }
                if status {
                    node.attr("role", json!("status"));
                }
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                node.kids = if tag == "pre" {
                    // A line wider than the block scrolls in it, so the block
                    // has a place in the tab order, and its label names it
                    // there (D228). A line of a log scrolls with the log.
                    if !place.log {
                        node.attr("tabindex", json!("0"));
                    }
                    if let Some(l) = given(&label) {
                        node.attr("role", json!("group"));
                        node.attr("aria-label", l);
                    }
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
                // A label names the link in place of its text, as a button's
                // does (D146, D200).
                if let Some(l) = given(&label) {
                    node.attr("aria-label", l);
                }
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                // Its runs or its children (D203).
                node.kids = if text.is_none() { kids } else { text_nodes() };
            }
            (
                "OrderedList" | "UnorderedList" | "TableRow" | "DescriptionList"
                | "DescriptionGroup",
                "",
            ) => {
                node.tag = match kind {
                    "OrderedList" => "ol",
                    "UnorderedList" => "ul",
                    "DescriptionList" => "dl",
                    "DescriptionGroup" => "div",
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
                let (parts, counts) =
                    figure::table(kids, said_empty(&texts)).map_err(|why| el.invalid(why))?;
                // Its rows scroll in it, so it has a place in the tab order,
                // named there by its label, else by its caption (D228).
                node.attr("tabindex", json!("0"));
                if let Some(l) = given(&label) {
                    node.attr("aria-label", l);
                } else if let Some(caption) = figure::caption_id(&parts) {
                    node.attr("aria-labelledby", caption);
                }
                node.kids = parts;
                if counts {
                    node.extra.insert("table".into(), json!(true));
                }
            }
            ("BarList", "") => {
                // A bar list (D107): an ordered list of its bars in the
                // order given, named by its label. Each bar is as long as
                // its value's share of the largest value: written here when
                // every value is known, else marked for the runtime, which
                // writes every bar's length once the list is filled.
                node.tag = "ol";
                node.attr("class", class(&[json!("ui-bars")], &variant));
                node.attr("aria-label", need_label("BarList")?);
                node.kids = kids;
                let mut values = Vec::new();
                if bar_values(&node.kids, &mut values) {
                    let mut units = Vec::new();
                    for v in values {
                        units.push(decimal_units(&v).ok_or_else(|| {
                            el.invalid(format!(
                                "the bar's value `{v}`: a number is digits, optionally a point                                  and at most 9 digits after it"
                            ))
                        })?);
                    }
                    let mut widths = bar_widths(&units).into_iter();
                    set_bar_widths(&mut node.kids, &mut widths);
                } else {
                    node.extra.insert("bars".into(), json!(true));
                }
            }
            ("Bar", "") => {
                // A bar (D107): its label, its track and fill, which an
                // assistive technology skips, and its value shown.
                node.tag = "li";
                node.attr("class", class(&[json!("ui-bar")], &variant));
                let value = value
                    .clone()
                    .ok_or_else(|| el.invalid("a Bar needs its value (`value`)"))?;
                if text.is_none() {
                    return Err(el.invalid("a Bar needs its label, its text"));
                }
                if let Json::String(t) = &value
                    && decimal_units(t).is_none()
                {
                    return Err(el.invalid(format!(
                        "the bar's value `{t}`: a number is digits, optionally a point and at                          most 9 digits after it"
                    )));
                }
                node.attr("data-bar", value.clone());
                let mut name = El::new("span", None);
                name.attr("class", json!("ui-bar-label"));
                name.kids = text_nodes();
                let mut fill = El::new("span", None);
                fill.attr("class", json!("ui-bar-fill"));
                let mut track = El::new("span", None);
                track.attr("class", json!("ui-bar-track"));
                track.attr("aria-hidden", json!("true"));
                track.kids = vec![fill.json()];
                let mut shown = El::new("span", None);
                shown.attr("class", json!("ui-bar-value"));
                shown.kids = vec![json!({ "t": value.clone() })];
                node.kids = vec![name.json(), track.json(), shown.json()];
                node.extra.insert("bar".into(), value);
            }
            ("Ring" | "Strip", "") => {
                // A ring (D181): its arcs around the sum of its values, then
                // the list of its parts, named by its label. The arcs and the
                // sum are written here when every part is known, else marked
                // for the runtime, which draws them once the list is filled.
                // A strip is a ring whose arcs lie along one bar (D238).
                let (shape, marks) = match kind {
                    "Ring" => (Shape::Ring, vec![json!("ui-ring")]),
                    _ => (Shape::Strip, vec![json!("ui-ring"), json!("ui-strip")]),
                };
                node.tag = "div";
                node.attr("class", class(&marks, &variant));
                node.attr("role", json!("group"));
                let name = need_label(kind)?;
                node.attr("aria-label", name.clone());
                let (drawn, known) =
                    crate::ring::nodes(kids, name, shape).map_err(|m| el.invalid(m))?;
                node.kids = drawn;
                if !known {
                    node.extra.insert("ring".into(), json!(true));
                }
            }
            ("RingPart", "") => {
                // A part of a ring or a strip (D181): its label and its value shown; its
                // dot and its arc take its tone.
                node.tag = "li";
                node.attr("class", class(&[json!("ui-ring-part")], &variant));
                let value = value
                    .clone()
                    .ok_or_else(|| el.invalid("a RingPart needs its value (`value`)"))?;
                if text.is_none() {
                    return Err(el.invalid("a RingPart needs its label, its text"));
                }
                node.attr("data-part", value.clone());
                let mut name = El::new("span", None);
                name.attr("class", json!("ui-ring-label"));
                name.kids = text_nodes();
                let mut shown = El::new("span", None);
                shown.attr("class", json!("ui-ring-value"));
                shown.kids = vec![json!({ "t": value.clone() })];
                node.kids = vec![name.json(), json!({ "t": " " }), shown.json()];
                node.extra.insert("part".into(), value);
            }
            ("Line", "") => {
                // The line of a figure's past (D219), known here or drawn by
                // the runtime when its points are.
                let points = el.req_reference("points")?;
                node.tag = "div";
                node.attr("class", class(&[json!("ui-line")], &variant));
                node.attr("role", json!("img"));
                let drawn = self.past(el, points, scope)?;
                match &drawn {
                    Past::Known(crate::line::Line {
                        path,
                        past: Some(values),
                    }) => {
                        let names = ["first", "last", "lowest", "highest"];
                        let says = filled(&texts["past"], &names, values);
                        node.attr("aria-label", json!(says));
                        node.kids = vec![crate::line::picture(path)];
                    }
                    // The number stands alone.
                    Past::Known(_) => node.attr("hidden", json!("")),
                    Past::Live(points) => {
                        node.attr("hidden", json!(""));
                        node.kids = vec![crate::line::picture("")];
                        node.extra.insert(
                            "line".into(),
                            json!({ "points": points, "past": texts["past"] }),
                        );
                    }
                }
            }
            ("Time", "") => {
                node.tag = "span";
                node.attr("class", class(&[json!("ui-time")], &variant));
                match self.time(el, scope)? {
                    Spoken::Text(text, ms) => {
                        // By which a table is sorted (D222).
                        if let Some(ms) = ms {
                            node.attr("data-ms", json!(ms.to_string()));
                        }
                        node.kids = vec![json!({ "t": text })];
                    }
                    Spoken::Live(times) => {
                        node.extra.insert("time".into(), times);
                    }
                }
            }
            ("Image", "") => {
                // A picture of a resource (D161): an SVG written into the
                // page, any other image beside it or, in a single file, as
                // a data URL; named by its label, its text alternative,
                // unless it is decorative.
                let source = source.expect("an image has a source");
                let picture = self.pictures.get(source).ok_or_else(|| {
                    el.invalid(format!("the picture of the resource `{source}` is unknown"))
                })?;
                if !matches!(role, None | Some("Image")) {
                    return Err(el.invalid(format!(
                        "an image of role {}: an image's role is Image",
                        role.unwrap_or_default()
                    )));
                }
                let name = match (&label, decorative) {
                    (Some(_), true) => {
                        return Err(el.invalid(
                            "a decorative image has no label: it is no part of what the page \
                             says",
                        ));
                    }
                    (None, false) => {
                        return Err(el.invalid(
                            "an image is named by its label, its text alternative, or is \
                             decorative",
                        ));
                    }
                    (l, _) => l.clone(),
                };
                node.attr("class", kind_class(kind));
                match &picture.svg {
                    Some(svg) => {
                        node.tag = "span";
                        match name {
                            Some(l) => {
                                node.attr("role", json!("img"));
                                node.attr("aria-label", l);
                            }
                            None => node.attr("aria-hidden", json!("true")),
                        }
                        node.kids = vec![json!({ "raw": svg })];
                    }
                    None => {
                        node.tag = "img";
                        let src = if self.single {
                            picture.data_url()
                        } else {
                            from_root(&self.root, &picture.path)
                        };
                        node.attr("src", json!(src));
                        node.attr("alt", name.unwrap_or_else(|| json!("")));
                    }
                }
            }
            (
                "Quote" | "ListItem" | "HeaderCell" | "Cell" | "Caption" | "DescriptionTerm"
                | "DescriptionDetails",
                "",
            ) => {
                node.tag = match kind {
                    "Quote" => "blockquote",
                    "ListItem" => "li",
                    "HeaderCell" => "th",
                    "Cell" => "td",
                    "DescriptionTerm" => "dt",
                    "DescriptionDetails" => "dd",
                    _ => "caption",
                };
                if variant.is_some() {
                    node.attr("class", variant_class(&[]));
                }
                if el.bool("sorts")?.unwrap_or(false) {
                    node.attr("data-sorts", json!(""));
                }
                // What a cell, a list item or a term's details hold, such as
                // a badge or a list, lies in it as its runs would (D143, D215);
                // a figure says itself (D222).
                node.kids = if let Some(shown) = self.figure(el, &texts, scope, &mut node)? {
                    shown
                } else if text.is_none() && !children.is_empty() {
                    unwrapped(kids)
                } else {
                    text_nodes()
                };
            }
            ("Graph", "") => {
                // A state machine's graph (D121), drawn from ui-layout's
                // positions.
                self.graph_region(el, role, &label, &variant, scope, &mut node)?;
            }
            ("Stage", "") => {
                // A drawing of a script of the project (D236).
                if place.live {
                    return Err(el.unsupported(
                        "a Stage in a part of the page that is known at run time alone: its \
                         frame is written when the page is built",
                    ));
                }
                self.stage_region(el, role, &label, &variant, scope, &mut node)?;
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
                if let Some(l) = given(&label) {
                    node.attr("aria-label", l);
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
        self.button_emphasis(el, scope, control, &mut node)?;
        match tone {
            Some(Tone::Fixed(tone)) => node.attr("data-tone", json!(tone)),
            Some(Tone::Live(binding)) => {
                node.extra.insert("tone".into(), binding);
            }
            None => {}
        }
        if let Some(var) = scope_var {
            node.extra.insert("scope".into(), json!(var));
        }
        if let Some(action) = submit {
            node.extra.insert("submit".into(), action);
        }
        if changes {
            node.extra.insert("changes".into(), json!(true));
        }
        if let Some(action) = press {
            node.extra.insert("press".into(), action);
        }
        let mut node = node.json();
        if let Some(id) = el.reference("fragment")? {
            let Json::String(id) = self.runs(id, scope)? else {
                return Err(el.unsupported(LIVE_FRAGMENT));
            };
            if place.live {
                return Err(el.unsupported(LIVE_FRAGMENT));
            }
            if id.is_empty() || id.contains(char::is_whitespace) {
                return Err(el.invalid(format!(
                    "the fragment `{id}`: an ID is a text without white space"
                )));
            }
            if !stand(&mut node, &id) {
                return Err(el.unsupported(format!(
                    "the fragment `{id}` on {what}: a fragment stands at the start of what an \
                     element holds, and nothing known when the page is built stands there"
                )));
            }
        }
        Ok(vec![node])
    }
}

const LIVE_FRAGMENT: &str = "a fragment known only at run time: a browser looks for the place an \
                             address names before the page is filled";

/// Puts the ID `id` at the start of the staged `node`: in it, or in the first
/// that a list, a table, a row or a disclosure holds, which take no text of
/// their own. Whether there is such a place (records/console-design.md D218).
fn stand(node: &mut Json, id: &str) -> bool {
    let tag = tag_of(node);
    let first = node.get("seg").is_some()
        || matches!(
            tag,
            Some("details" | "dl" | "ol" | "table" | "tbody" | "thead" | "tr" | "ul")
        );
    if first {
        let kids = node.get_mut("c").and_then(Json::as_array_mut);
        return kids
            .and_then(|k| k.first_mut())
            .is_some_and(|k| stand(k, id));
    }
    if matches!(tag, None | Some("img" | "input" | "select" | "textarea")) {
        return false;
    }
    match node.get_mut("fragments").and_then(Json::as_array_mut) {
        Some(ids) => ids.push(json!(id)),
        None => node["fragments"] = json!([id]),
    }
    true
}

/// What the node of an element needs of its checks, its semantics, its
/// events and its scope: [`Compiler::element_before`] gives it before the
/// element's children are compiled, at the place it gives them, and
/// [`Compiler::element_node`] takes it after them. Boxed, so the frame each
/// level of a page's nesting takes holds a pointer to it
/// (records/console-design.md D137, D149).
struct Before<'m> {
    local: Json,
    kind: &'m str,
    role: Option<&'m str>,
    control: &'m str,
    label: Option<Json>,
    buttons: (Option<Json>, Option<Json>),
    decorative: bool,
    source: Option<&'m str>,
    heading: &'static str,
    variant: Option<Json>,
    tone: Option<Tone>,
    text: Option<Vec<Json>>,
    field: Option<Json>,
    required: Json,
    value: Option<Json>,
    language: Option<String>,
    closed_set: Option<Json>,
    facet: Option<String>,
    accessible_name: Option<Json>,
    available: Option<Json>,
    opened: bool,
    stays: Option<Json>,
    rows: Option<u64>,
    numbers: Vec<(&'static str, Json)>,
    meter: bool,
    code: CodeRefs<'m>,
    initial: Option<Json>,
    children: Vec<&'m str>,
    container: bool,
    what: String,
    codes: Option<&'static [messages::Code]>,
    texts: Map<String, Json>,
    submit: Option<Json>,
    changes: bool,
    press: Option<Json>,
    scope_var: Option<String>,
    landmark: Option<&'static str>,
    child_scope: Scope,
    child_place: Place,
}

/// The tones of an element (`ui::Appearance.tone`), each its attribute
/// `data-tone`, whose look the style sheet's tokens give.
const TONES: [&str; 5] = ["neutral", "ok", "info", "warn", "error"];

/// The emphases of a button (`ui::Appearance.emphasis`, D142): primary, the
/// look of its variant, and secondary and quiet, each its attribute
/// `data-emphasis`, whose look the style sheet's tokens give.
const EMPHASES: [&str; 3] = ["primary", "secondary", "quiet"];

/// An element's tone: known when the page is built, or the live binding
/// `{"of": parts, "cases": {value: tone}, "default": tone}` the runtime
/// fills (records/console-design.md D101).
enum Tone {
    Fixed(String),
    Live(Json),
}

/// A mapping of values to tones: `value=tone` entries joined by `,`, spaces
/// around each part left out, one of them `*=tone`, the tone of any other
/// value; each value once. Its cases and its default, or what it breaks.
fn tones(text: &str) -> Result<(Map<String, Json>, String), String> {
    let mut cases = Map::new();
    let mut default = None;
    for entry in text.split(',') {
        let entry = entry.trim();
        let Some((value, tone)) = entry.split_once('=') else {
            return Err(format!("the entry `{entry}` is no `value=tone`"));
        };
        let (value, tone) = (value.trim(), tone.trim());
        if value.is_empty() {
            return Err(format!("the entry `{entry}` names no value"));
        }
        if !TONES.contains(&tone) {
            return Err(format!(
                "the tone `{tone}` of `{value}`: a tone is neutral, ok, info, warn or error"
            ));
        }
        if value == "*" {
            if default.replace(tone.to_string()).is_some() {
                return Err("a second default, `*`".into());
            }
        } else if cases.insert(value.to_string(), json!(tone)).is_some() {
            return Err(format!("the value `{value}` twice"));
        }
    }
    let default = default.ok_or("no default, `*=tone`, the tone of any other value")?;
    Ok((cases, default))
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

    /// The name of a group (D200): an assistive technology reads the name
    /// of a `div` only with its role, so a group without one has neither.
    fn group_name(&mut self, label: &Option<Json>) {
        if let Some(l) = given(label) {
            self.attr("role", json!("group"));
            self.attr("aria-label", l);
        }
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

/// The names that the bindings in `node` read of the data of the query `var`:
/// each path `{"p": [var, "data", name, ...]}`.
fn read_of<'n>(node: &'n Json, var: &str, read: &mut BTreeSet<&'n str>) {
    match node {
        Json::Object(o) => {
            if let Some([of, data, name, ..]) = o.get("p").and_then(Json::as_array).map(|p| &p[..])
                && (of, data) == (&json!(var), &json!("data"))
            {
                read.extend(name.as_str());
            }
            o.values().for_each(|n| read_of(n, var, read));
        }
        Json::Array(items) => items.iter().for_each(|n| read_of(n, var, read)),
        _ => {}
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
/// An IntegerField's entry is an `int` of spec-model/2 (contracts §1), which
/// spec-model/1 has not: in a form whose use exchanges values of
/// spec-model/1 it is refused by name (D145).
#[inline(never)]
fn integer_use(el: &Obj, place: &Place) -> Result<(), Refusal> {
    match place.form.as_deref() {
        Some(FormUse {
            name,
            model2: false,
        }) => Err(el.invalid(format!(
            "an IntegerField in a form whose use `{name}` exchanges values of spec-model/1, which \
             has no int; its HttpUse takes one with `values = SpecModel2`"
        ))),
        _ => Ok(()),
    }
}

fn parameter_default<'m>(p: &Obj<'m, '_>) -> Result<Option<&'m str>, Refusal> {
    let d = p.text("default")?.unwrap_or_default();
    if d.is_empty() {
        return Ok(None);
    }
    let ty = p.req_text("valueType")?;
    if ty != "Text" && ty != "Value" {
        return Err(p.invalid(format!(
            "a default of a parameter of type {ty}: only a Text or a Value parameter takes one"
        )));
    }
    Ok(Some(d))
}

fn legend(label: Json) -> Json {
    json!({ "el": "legend", "c": [{ "t": label }] })
}

/// What the parts of a CodeEditor or a CodeView take (records/console-design.md
/// D129, D132, D135, D136): whether it is a view, its label, an editor's form
/// key, its hint (the body), an editor's first text from the data and whether
/// it highlights its text, given lines of classed runs (D135).
struct CodeParts {
    view: bool,
    highlight: bool,
    label: Json,
    field: Option<Json>,
    hint: Option<Vec<Json>>,
    initial: Option<Json>,
}

/// The parts of a CopyButton (D239) in its element `node`: the button, and
/// beside it the place of what it says after a press, one of `messages`,
/// announced as a status and empty until then. `copies` is the text it copies.
/// Apart from the element's compile, whose frame each level of a page's
/// nesting takes.
#[inline(never)]
fn copy_button(
    node: &mut El,
    copies: Json,
    label: Option<Json>,
    text: Vec<Json>,
    messages: &Map<String, Json>,
) {
    let mut button = El::new("button", None);
    button.attr("type", json!("button"));
    if let Some(label) = label {
        button.attr("aria-label", label);
    }
    button.kids = text;
    node.tag = "span";
    node.kids = vec![
        button.json(),
        json!({ "el": "span", "a": { "class": "ui-copy-note", "role": "status" } }),
    ];
    node.extra.insert("copy".into(), copies);
    node.extra
        .insert("messages".into(), Json::Object(messages.clone()));
}

/// The note that the data's text changed under a person's draft (D136): an
/// element of the writer, empty until the runtime fills it with the IR's
/// message `changed`, announced as a status.
fn changed_note() -> Json {
    json!({
        "el": "p",
        "a": { "class": "ui-changed", "data-changed": "", "role": "status" },
    })
}

/// The parts of a CodeEditor or a CodeView (records/console-design.md D129,
/// D132, D135, D136). An editor: its label; its frame, the gutter of the line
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
        // draft, filled with the label (D136).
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
    // textarea's own transparent above it (D135).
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

/// The nodes of a text with names in it (D237): each piece between two
/// backquotes as `code` without them, the rest as text. `namesOf` of the
/// runtime reads the same (tests/names-cases.json).
fn names_of(text: &str) -> Vec<Json> {
    let mut out = Vec::new();
    let (mut from, mut at) = (0, 0);
    while let Some(open) = text[at..].find('`').map(|i| at + i) {
        let Some(close) = text[open + 1..].find('`').map(|i| open + 1 + i) else {
            break;
        };
        at = close;
        if close > open + 1 {
            out.push(json!({ "t": text[from..open] }));
            out.push(json!({ "el": "code", "c": [{ "t": text[open + 1..close] }] }));
            at = close + 1;
            from = at;
        }
    }
    out.push(json!({ "t": text[from..] }));
    out.retain(|node| node["t"] != "");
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
pub(crate) fn tag_of(node: &Json) -> Option<&str> {
    node.get("el").and_then(Json::as_str)
}

/// The staged children of a node.
pub(crate) fn kids_of(node: &Json) -> &[Json] {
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
pub(crate) fn header_row(cells: &[Json]) -> bool {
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
pub(crate) fn holds_tag(nodes: &[Json], tag: &str) -> bool {
    nodes.iter().any(|n| match tag_of(n) {
        Some(t) => t == tag,
        None => holds_tag(kids_of(n), tag),
    })
}

/// An external address, an absolute http or https URL: `^https?://`, a host
/// of dot-separated labels of letters, digits and `-` or the IPv6 loopback
/// address `[::1]`, an optional port of 1 to 5 digits, then a path, query
/// or fragment of URL characters, the rule `externalLink` of
/// `ui::Destination` as the runtime holds a live address to it
/// (`EXTERNAL_LINK`). A local server is such an address
/// (`http://127.0.0.1:7431/`, `http://localhost:7431/`,
/// `http://[::1]:7431/`, records/console-design.md D108). No user name, no
/// other scheme, no other IPv6 address.
pub(crate) fn external_link(href: &str) -> bool {
    let Some(rest) = href
        .strip_prefix("https://")
        .or_else(|| href.strip_prefix("http://"))
    else {
        return false;
    };
    let (authority, tail) = rest.split_at(rest.find(['/', '?', '#']).unwrap_or(rest.len()));
    let (host, port) = match authority.strip_prefix(LOOPBACK_V6) {
        Some("") => (LOOPBACK_V6, None),
        Some(after) => match after.strip_prefix(':') {
            Some(port) => (LOOPBACK_V6, Some(port)),
            None => return false,
        },
        None => match authority.split_once(':') {
            Some((host, port)) => (host, Some(port)),
            None => (authority, None),
        },
    };
    let label =
        |l: &str| !l.is_empty() && l.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-');
    let port_ok =
        port.is_none_or(|p| (1..=5).contains(&p.len()) && p.bytes().all(|b| b.is_ascii_digit()));
    let tail_ok = tail
        .bytes()
        .all(|b| b.is_ascii_alphanumeric() || b"._~:/?#[]@!$&'()*+,;=%-".contains(&b));
    (host == LOOPBACK_V6 || host.split('.').all(label)) && port_ok && tail_ok
}

/// The IPv6 loopback address as a URL's host names it, the one IPv6
/// address an external address may name (D108).
const LOOPBACK_V6: &str = "[::1]";

/// A file the site ships beside its documents, named from the site's root
/// directory as a document is: page-safe segments joined by `/`, the last a
/// file name of page-safe parts joined by `.`, at least two, and no `.html`
/// document, which is a page (`report.csv`, `logs/run.txt`; records/
/// console-design.md D108). No anchor, no query, no way up.
pub(crate) fn local_file(href: &str) -> bool {
    let name = |b: u8| b.is_ascii_alphanumeric() || b == b'_' || b == b'-';
    let segment = |s: &str| !s.is_empty() && s.bytes().all(name);
    let (dirs, file) = match href.rsplit_once('/') {
        Some((dirs, file)) => (Some(dirs), file),
        None => (None, href),
    };
    let parts: Vec<&str> = file.split('.').collect();
    parts.len() >= 2
        && parts.iter().all(|p| segment(p))
        && !href.ends_with(".html")
        && dirs.is_none_or(|d| d.split('/').all(segment))
}

/// Whether the model declares the file `path` among the inputs its build
/// ships: an instance of `std::core::Resource` (spec docs/resources.md §1)
/// of placement Product, the default, whose `path` is `path` (D108).
pub(crate) fn shipped(ir: &Ir, path: &str) -> Result<bool, Refusal> {
    for r in ir.of_type("std::core::Resource") {
        if r.text("path")? == Some(path) && r.member("placement")?.unwrap_or("Product") == "Product"
        {
            return Ok(true);
        }
    }
    Ok(false)
}

/// The refusal text of a file link `href` the build does not ship (D108).
pub(crate) fn unshipped(href: &str) -> String {
    format!(
        "the href `{href}` names a file beside the site's documents that the build does not \
         ship: no std::core::Resource of placement Product the model declares has the path \
         `{href}`"
    )
}

/// The name of a facet (D187), a name of letters, digits and `-` known when
/// the page is built; none when it is empty, as an argument left out is.
fn facet_name(runs: &Json) -> Result<Option<String>, String> {
    match runs {
        Json::String(name) if name.is_empty() => Ok(None),
        Json::String(name) if name.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-') => {
            Ok(Some(name.clone()))
        }
        Json::String(name) => Err(format!(
            "the facet `{name}`: a facet is named by letters, digits and `-`"
        )),
        _ => {
            Err("a facet known only at run time: its name is written when the page is built".into())
        }
    }
}

/// The summary of a Disclosure and what it opens (D110, D186): the summary is
/// the label, or the Summary its first part is.
fn disclosure_parts(label: Option<Json>, mut kids: Vec<Json>) -> Result<(Json, Vec<Json>), String> {
    let first = kids.first().is_some_and(is_summary);
    if kids.iter().skip(usize::from(first)).any(holds_summary) {
        return Err(
            "a Summary is the first part of its Disclosure, once and outside any repetition or \
             choice"
                .into(),
        );
    }
    match (label, first) {
        (Some(_), true) => Err("a Disclosure has a label or a Summary, not both".into()),
        (Some(label), false) => Ok((json!({ "el": "summary", "c": [{ "t": label }] }), kids)),
        (None, true) => Ok((kids.remove(0), kids)),
        (None, false) => Err("a Disclosure needs a label or a Summary as its first part".into()),
    }
}

fn is_summary(node: &Json) -> bool {
    node.get("el").and_then(Json::as_str) == Some("summary")
}

/// Whether `node` is a Summary or a repetition or a choice that holds one.
fn holds_summary(node: &Json) -> bool {
    match node {
        Json::Object(fields) if fields.contains_key("el") => is_summary(node),
        Json::Object(fields) => fields.values().any(holds_summary),
        Json::Array(items) => items.iter().any(holds_summary),
        _ => false,
    }
}

/// A code block's language, safe in a class: a letter or a digit, then at
/// most 31 letters, digits and `_+#.-` (rule codeLanguage).
pub(crate) fn code_language(language: &str) -> bool {
    let mut bytes = language.bytes();
    bytes.next().is_some_and(|b| b.is_ascii_alphanumeric())
        && language.len() <= 32
        && bytes.all(|b| b.is_ascii_alphanumeric() || b"_+#.-".contains(&b))
}

/// The fields of a meter's range, low and high part and best value
/// (`ui::Element`, records/console-design.md D105).
const METER: [&str; 5] = ["min", "max", "low", "high", "optimum"];

/// The largest natural number (contracts §1), the bound of a number's
/// digits before its point.
const MAX_NATURAL: u128 = 9_223_372_036_854_775_807;

/// A number of a meter or a bar in billionths: digits, optionally a point
/// and one to nine digits after it, at most the largest natural before the
/// point (D105, D107); none for any other text.
pub(crate) fn decimal_units(text: &str) -> Option<u128> {
    let (whole, fraction) = text.split_once('.').unwrap_or((text, ""));
    let digits = |s: &str| !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit());
    if !digits(whole) || (text.contains('.') && !digits(fraction)) || fraction.len() > 9 {
        return None;
    }
    let significant = whole.trim_start_matches('0');
    let whole: u128 = if significant.is_empty() {
        0
    } else {
        significant.parse().ok()?
    };
    if whole > MAX_NATURAL {
        return None;
    }
    let fraction: u128 = format!("{fraction:0<9}").parse().ok()?;
    Some(whole * 1_000_000_000 + fraction)
}

/// The length of each bar of a list (D107): its value's share of the
/// largest value, in percent with two digits after the point, rounded
/// down; every bar is 0 when the largest value is 0. The runtime computes
/// the same (`barWidths` in runtime/app.js) for a list it fills.
pub(crate) fn bar_widths(values: &[u128]) -> Vec<String> {
    let max = values.iter().copied().max().unwrap_or(0);
    values
        .iter()
        .map(|v| {
            let hundredths = (v * 10_000).checked_div(max).unwrap_or(0);
            format!("{}.{:02}%", hundredths / 100, hundredths % 100)
        })
        .collect()
}

/// The values of the bars of a bar list's staged children, in their
/// order, through the items of expanded repetitions; false when a bar's
/// value or a bar itself is live (a template), which the runtime measures.
fn bar_values(nodes: &[Json], out: &mut Vec<String>) -> bool {
    for n in nodes {
        if let Some(v) = n.get("bar") {
            match v {
                Json::String(s) => out.push(s.clone()),
                _ => return false,
            }
        } else if n.get("seg").is_some() {
            if !bar_values(kids_of(n), out) {
                return false;
            }
        } else if n.get("if").is_some() || n.get("each").is_some() || n.get("query").is_some() {
            return false;
        }
    }
    true
}

/// Writes the lengths `widths` on the fills of the bars of `nodes`, in the
/// order [`bar_values`] reads their values.
fn set_bar_widths(nodes: &mut [Json], widths: &mut dyn Iterator<Item = String>) {
    for n in nodes.iter_mut() {
        if n.get("bar").is_some() {
            let Some(width) = widths.next() else {
                return;
            };
            if let Some(Json::Object(a)) = n.pointer_mut("/c/1/c/0/a") {
                a.insert("style".into(), json!(format!("width: {width}")));
            }
        } else if let Some(Json::Array(kids)) = n.get_mut("c") {
            set_bar_widths(kids, widths);
        }
    }
}

/// The label an element has: an absent one is the empty text and names
/// nothing.
fn given(label: &Option<Json>) -> Option<Json> {
    label.clone().filter(|l| l != &json!(""))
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
/// docs/routes.md §3's grammar, refused by name otherwise. A plan of a whole
/// path, `{field...}`, has no parts of its own: each call gives them (D160).
fn route_path(route: &Obj, fields: &[&str]) -> Result<(Option<Json>, Vec<Segment>), Refusal> {
    let path = route.req_text("path")?;
    let segments = routes::template(path)
        .map_err(|problem| route.refuse(INVALID_ROUTE, format!("the path `{path}`: {problem}")))?;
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
            Segment::Path(field) => {
                if !fields.contains(&field.as_str()) {
                    return Err(route.invalid(format!(
                        "the whole path `{{{field}...}}` is no field of its use"
                    )));
                }
                return Ok((None, segments));
            }
        }
    }
    Ok((Some(parts_json(parts)), segments))
}

/// The query parameters of a use's route with the values its arguments
/// bind (`.model/http.spec`): `[name, kind, value]` in the route's order,
/// `kind` the tagged value's kind (`text`, `nat`, `bool`) and `value` a
/// constant of the program or `{"f": field}`, a field of the use. A
/// parameter is bound once; one given twice is `bad-input` to the service.
/// `page` is the page a refusal of an argument's binding names.
fn query_parameters(
    route: &Obj,
    u: &Obj,
    key: &str,
    fields: &[&str],
    page: &str,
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
                let ast = parsed(&b, page)?;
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

/// The answer type of the query the page answers itself, the times it
/// measures (records/console-design.md D212).
const PAGE_TIMES: &str = "ui::PageTimes";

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
        PVal::Below(n) => format!("the whole number {n}"),
        PVal::Decimal(_) => format!("the decimal {}", v.shown().unwrap_or_default()),
        PVal::Number(_) => format!("the number {}", v.shown().unwrap_or_default()),
        PVal::Duration(_) => format!("the duration {}", v.shown().unwrap_or_default()),
        PVal::Bool(b) => format!("the Boolean {b}"),
        PVal::Member(m) => format!("the member {m}"),
        PVal::Absent | PVal::StoredAbsent => "no value".into(),
        PVal::List(_) | PVal::Record(_) => "a list or a record".into(),
        PVal::Instance(name) => format!("the record `{name}`"),
    }
}

/// Why a build-time value stands nowhere in the program ([`literal`]).
const NO_LITERAL: &str = "a build-time list, a record or a Number as a value of the page";

/// A build-time scalar as a literal of the program.
fn literal(v: &PVal) -> Option<Json> {
    Some(match v {
        // The runtime has one absent value: an absent value a record stores
        // stands beside a live value as it.
        PVal::Absent | PVal::StoredAbsent => json!({ "none": true }),
        PVal::Text(s) => json!({ "v": s }),
        PVal::Bool(b) => json!({ "v": b }),
        PVal::Nat(n) => json!({ "n": n.to_string() }),
        PVal::Below(n) => json!({ "v": n }),
        // A decimal by its canonical numeral, a duration by its milliseconds
        // (contracts §1, Values; D148). A numeral below 0 is no literal of
        // the program, and a comparison reads it by its `of` all the same.
        PVal::Decimal(n) if n.canonical().starts_with('-') => json!({ "v": n.canonical() }),
        PVal::Decimal(n) => json!({ "dec": n.canonical() }),
        PVal::Duration(ms) => json!({ "dur": ms.to_string() }),
        PVal::Member(m) => json!({ "m": m }),
        // The runtime compares a Number of an answer with no plain value.
        PVal::Number(_) => return None,
        PVal::List(_) | PVal::Record(_) | PVal::Instance(_) => return None,
    })
}

/// The name an argument's filter reads each record under (D185).
const RECORD: &str = "record";

/// The first comparison of `ast` with a member its other side cannot hold
/// (records/console-design.md D185): the member, the path beside it and the
/// path's type. `ty` is the type of the record the filter reads. The reader
/// refuses such a comparison in a screen; a page's argument is library
/// source, so the writer holds it.
fn strange_member(ast: &Ast, ty: &TypeRef, ir: &Ir) -> Option<(String, String, TypeRef)> {
    let holds = |path: &[String], member: &str| {
        let mut at = ty.clone();
        for f in path.split_first().filter(|(root, _)| *root == RECORD)?.1 {
            at = types::field(ir, &types::item(&at).unwrap_or(at), f)?;
        }
        let at = types::item(&at).unwrap_or(at);
        let declared = match types::unwrap_option(&at) {
            TypeRef::Enum { members } => members.iter().any(|m| m == member),
            TypeRef::Named { name, .. } => {
                name == "Value"
                    || ir
                        .type_decl(name)
                        .is_some_and(|d| d.closed.iter().any(|m| m == member))
            }
            TypeRef::Signature { .. } => false,
        };
        (!declared).then(|| (member.to_string(), path.join("."), at))
    };
    match ast {
        Ast::Eq(x, y) | Ast::Ne(x, y) => match (&**x, &**y) {
            (Ast::Path(p), Ast::Member(m)) | (Ast::Member(m), Ast::Path(p)) => holds(p, m),
            (x, y) => strange_member(x, ty, ir).or_else(|| strange_member(y, ty, ir)),
        },
        Ast::And(x, y) | Ast::Or(x, y) | Ast::Order(_, x, y) => {
            strange_member(x, ty, ir).or_else(|| strange_member(y, ty, ir))
        }
        Ast::Not(x) | Ast::Present(x) | Ast::Absent(x) => strange_member(x, ty, ir),
        Ast::CountOf(path, x) => match &**x {
            Ast::Member(m) => holds(path, m),
            x => strange_member(x, ty, ir),
        },
        _ => None,
    }
}

/// The declared type of the field path `path` in `scope`, when the model
/// gives its root a type and every field one.
fn path_type(path: &[String], scope: &Scope, ir: &Ir) -> Option<TypeRef> {
    let (root, fields) = path.split_first()?;
    let mut ty = frame(&scope.env, root)?.ty.clone()?;
    for f in fields {
        ty = types::field(ir, &ty, f)?;
    }
    Some(ty)
}

/// Why the live field path `path` names a field that the declared types do not
/// have (records/console-design.md D226): the runtime would read nothing there
/// and show an empty text. A path into a value known when the page is built is
/// judged where the value is read ([`read_fields`]).
fn undeclared(path: &[String], scope: &Scope, ir: &Ir, counted: bool) -> Option<String> {
    let (root, fields) = path.split_first()?;
    let at = frame(&scope.env, root).filter(|f| matches!(f.bound, Bound::Live(_)))?;
    types::undeclared(ir, at.ty.as_ref()?, root, fields, counted)
}

/// The kind of an operand of a comparison known when the page is built, as
/// a refusal names it (D148): a constant's, else a field path's by its
/// declared type, a count's (`Natural`) and a comparison's (`Bool`); none
/// for a Value, which holds a value of any kind, an absent value and a path
/// of no declared type.
fn operand_kind(ast: &Ast, staged: &Staged, scope: &Scope, ir: &Ir) -> Option<String> {
    match (staged, ast) {
        (Staged::Const(v), _) => v.kind().map(String::from),
        (Staged::Live(_), Ast::Path(p)) => {
            let ty = path_type(p, scope, ir)?;
            match types::unwrap_option(&ty) {
                TypeRef::Named { name, .. } => match name.as_str() {
                    "Value" => None,
                    "Text" | "Path" | "Digest" => Some("Text".into()),
                    other => Some(other.into()),
                },
                _ => None,
            }
        }
        (Staged::Live(_), Ast::Count(_) | Ast::CountOf(..)) => Some("Natural".into()),
        (Staged::Live(_), Ast::Eq(..) | Ast::Ne(..) | Ast::Order(..)) => Some("Bool".into()),
        _ => None,
    }
}

/// What a comparison of `x` and `y` compares (D148): `decimal` or
/// `duration` when one side is a decimal or a duration, which the live
/// program's `of` names, so the runtime reads both sides as that kind;
/// none for any other. Like is compared with like only: a decimal or a
/// duration beside a value of another known kind is refused by name, and so
/// is an ordering of two known kinds that are not two naturals, two decimals
/// or two durations (contracts §3; D141). Two values the build knows are
/// also ordered when one is a `Number` (D243); the runtime orders none.
fn compared(
    symbol: &str,
    (x, a): (&Ast, &Staged),
    (y, b): (&Ast, &Staged),
    scope: &Scope,
    ir: &Ir,
) -> Result<Option<&'static str>, String> {
    let (ka, kb) = (operand_kind(x, a, scope, ir), operand_kind(y, b, scope, ir));
    let of = [&ka, &kb].into_iter().find_map(|k| match k.as_deref() {
        Some("Decimal") => Some("decimal"),
        Some("Duration") => Some("duration"),
        _ => None,
    });
    let orders = !matches!(symbol, "==" | "!=");
    if let (Some(ka), Some(kb)) = (&ka, &kb) {
        let built = matches!((a, b), (Staged::Const(_), Staged::Const(_)));
        let plain = |k: &str| k == "Natural" || (built && k == "Number");
        let alike = ka == kb || (plain(ka) && plain(kb));
        let number = plain(ka) || matches!(ka.as_str(), "Decimal" | "Duration");
        if (of.is_some() || orders) && (!alike || (orders && !number)) {
            return Err(format!(
                "`{}` is a {ka} and `{}` a {kb}: {}",
                x.text(),
                y.text(),
                if orders {
                    let real = built && (ka == "Number" || kb == "Number");
                    let plain = if real { "numbers" } else { "naturals" };
                    format!("`{symbol}` orders two {plain}, two decimals or two durations")
                } else {
                    format!(
                        "`{symbol}` compares a decimal with a decimal and a duration with a duration"
                    )
                }
            ));
        }
    }
    Ok(of)
}

/// A live comparison `{key: [a, b]}`, with the kind it compares, `of`,
/// where it is a decimal or a duration (D148).
fn comparison(key: &str, a: Json, b: Json, of: Option<&str>) -> Json {
    let mut node = json!({ key: [a, b] });
    if let Some(of) = of {
        node["of"] = json!(of);
    }
    node
}

/// Why an expression does not resolve: a reason its binding's text names, a
/// form this writer has no answer for, a field of a model's record that
/// gives a page no value, with the path that reads it, or an unknown result
/// over a value of a model's record that an expression would hand to the
/// runtime, with its reason (records/console-design.md D170).
enum Unresolved {
    Expression(String),
    Unsupported(String),
    Record(String, Unread),
    Unknown(String),
}

impl From<String> for Unresolved {
    fn from(why: String) -> Self {
        Unresolved::Expression(why)
    }
}

/// Whether `digest` is a digest as spec writes one (`Model::digest`):
/// `sha256:` and the 64 lowercase hexadecimal digits of a SHA-256, the rule
/// of `ui::Model.digest` (records/console-design.md D171).
fn sha256_digest(digest: &str) -> bool {
    digest.strip_prefix("sha256:").is_some_and(|hex| {
        hex.len() == 64 && hex.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
    })
}

/// Whether the declared type `ty` says that a value of it has no number of
/// items: a scalar of spec, a closed set of members or a type the model
/// declares, also inside an `Option`. A `List`, a `Set` and a `Map` have
/// one; a `Value` holds a value of any kind and a type parameter stands for
/// any type, so neither says.
fn has_no_count(ir: &Ir, ty: &TypeRef) -> bool {
    match types::unwrap_option(ty) {
        TypeRef::Enum { .. } => true,
        TypeRef::Named { name, .. } => {
            matches!(
                name.as_str(),
                "Text" | "Bool" | "Natural" | "Number" | "Duration" | "Decimal" | "Digest" | "Path"
            ) || ir.type_decl(name).is_some()
        }
        _ => false,
    }
}

/// The parsed expression of the binding `b` of the page `page`. A binding
/// that holds the name `absent` alone, spec's literal of the absent value,
/// where it is not one side of `==` or `!=` beside a value is refused by the
/// binding, the page and the rule: read as a path there it would answer
/// otherwise than the model ([`Ast::names_absent`],
/// records/console-design.md D170, D191).
fn parsed(b: &Obj, page: &str) -> Result<Ast, Refusal> {
    let text = b.req_text("expression")?;
    let deps = b.texts("dependencies")?;
    let ast = expr::parse(text, &deps).map_err(|e| b.unsupported(e))?;
    if ast.names_absent() {
        return Err(b.unsupported(format!("`{text}` on the page `{page}`: {NO_ABSENT}")));
    }
    Ok(ast)
}

/// Whether `staged`, what `ast` resolved to since the page's count of reads
/// was `before`, is an unknown result over a value of the model's records
/// (D170): an expression that is no path and has no value, after it read
/// such a value.
fn unknown_over_records(ast: &Ast, staged: &Staged, scope: &Scope, before: u64) -> bool {
    !matches!(ast, Ast::Path(_))
        && matches!(staged, Staged::Const(PVal::Absent))
        && scope.reads.since(before).is_some()
}

/// An operand of a comparison, an `and` or an `or` resolved in `scope`, and
/// whether it is an unknown result over a value of the model's records
/// ([`unknown_over_records`]).
fn operand(ast: &Ast, scope: &Scope, ir: &Ir) -> Result<(Staged, bool), Unresolved> {
    let before = scope.reads.count();
    let staged = resolve(ast, scope, ir)?;
    let is_unknown = unknown_over_records(ast, &staged, scope, before);
    Ok((staged, is_unknown))
}

/// Refuses an expression one of whose `operands` is an unknown result over
/// a value of the model's records while the other is live: the program
/// would hold it as the runtime's one absent value, and the page would show
/// nothing or take a branch for it. Unknown is unknown for a part of an
/// expression as for the whole (D170). An absent stored value that is no
/// unknown result, and a result spec's rule leaves known, stand beside a
/// live value.
fn no_unknown_beside_live(
    operands: [(&Ast, bool); 2],
    scope: &Scope,
    ir: &Ir,
) -> Result<(), Unresolved> {
    match operands.into_iter().find(|(_, is_unknown)| *is_unknown) {
        Some((ast, _)) => Err(Unresolved::Unknown(format!(
            "{}, so an operand beside a live value is unknown in the model, and {NO_UNKNOWN}",
            unknown(ast, scope, ir)
        ))),
        None => Ok(()),
    }
}

/// Why the result of `ast`, an expression that is no path and has no value
/// when the page is built, is unknown, as a refusal names it
/// (records/console-design.md D170): the operand that makes it so, through
/// any expression around it. An ordering is unknown beside an absent
/// operand, `not`, `and` and `or` beside one that is no Boolean (spec
/// docs/records.md:411 and :414 at the writers' pin), a count for a value
/// that is no list, and an equality beside an unknown operand alone.
fn unknown(ast: &Ast, scope: &Scope, ir: &Ir) -> String {
    let value = |a: &Ast| match resolve(a, scope, ir) {
        Ok(Staged::Const(v)) => Some(v),
        _ => None,
    };
    let named = |a: &Ast, v: &PVal, lacks: &str| match (v, a) {
        (PVal::StoredAbsent, _) => format!("`{}` is absent in the model's records", a.text()),
        (PVal::Absent, Ast::Path(_)) => format!("`{}` has no value", a.text()),
        // An operand that is unknown itself gives its own reason.
        (PVal::Absent, _) => unknown(a, scope, ir),
        _ => format!("`{}` is {}, {lacks}", a.text(), described(v)),
    };
    let found = match ast {
        Ast::Eq(x, y) | Ast::Ne(x, y) => [&**x, &**y].into_iter().find_map(|a| {
            let v = value(a)?;
            matches!(v, PVal::Absent).then(|| named(a, &v, "no value to compare"))
        }),
        Ast::Order(_, x, y) => [&**x, &**y].into_iter().find_map(|a| {
            let v = value(a)?;
            matches!(v, PVal::Absent | PVal::StoredAbsent)
                .then(|| named(a, &v, "no value to order"))
        }),
        Ast::And(x, y) | Ast::Or(x, y) => [&**x, &**y].into_iter().find_map(|a| {
            let v = value(a)?;
            v.truth().is_none().then(|| named(a, &v, "no Boolean"))
        }),
        Ast::Not(a) => {
            let a = &**a;
            value(a)
                .filter(|v| v.truth().is_none())
                .map(|v| named(a, &v, "no Boolean"))
        }
        // An unknown operand gives its own reason.
        Ast::Present(a) | Ast::Absent(a) => return unknown(a, scope, ir),
        Ast::Count(a) => {
            let a = &**a;
            value(a)
                .filter(|v| !matches!(v, PVal::List(_)))
                .map(|v| named(a, &v, "which has no number of items"))
        }
        Ast::CountOf(path, x) => {
            let list = Ast::Path(path.clone());
            match items(path, scope, ir) {
                Ok(Staged::Const(v)) if !matches!(v, PVal::List(_)) => {
                    Some(named(&list, &v, "which has no items"))
                }
                _ => value(x)
                    .filter(|v| matches!(v, PVal::Absent))
                    .map(|v| named(x, &v, "no value to compare"))
                    .or_else(|| {
                        Some(format!(
                            "an item of `{}` has no value to compare",
                            list.text()
                        ))
                    }),
            }
        }
        _ => None,
    };
    found.unwrap_or_else(|| "an operand has no value".into())
}

/// The value the fields `path[from..]` read of `at`, which the names
/// before them read.
fn read_fields(at: PVal, path: &[String], from: usize, ir: &Ir) -> Result<PVal, Unresolved> {
    let mut at = at;
    let mut judged = false;
    for (i, field) in path.iter().enumerate().skip(from) {
        let holder = || path[..i].join(".");
        at = match at {
            PVal::Absent => PVal::Absent,
            // A field read through an absent reference of the model's
            // records is unknown (spec docs/contracts.md §3, row `var`), and
            // no unknown value of a model's record is shown as an empty one
            // (D170).
            PVal::StoredAbsent => {
                return Err(Unresolved::Record(
                    path.join("."),
                    Unread::Unknown(format!(
                        "`{}` is absent in the model's records, so its field `{field}` is unknown \
                         in the model, and {NO_UNKNOWN}",
                        holder()
                    )),
                ));
            }
            PVal::Record(fields) => match fields.get(field) {
                Some(v) => v.clone(),
                None => return Err(format!("`{}` has no field `{field}`", holder()).into()),
            },
            // A record of the model: the rest of the path is judged against
            // the types before any value is read, so a name is refused the
            // same whether a reference before it is set or absent; then the
            // value the record stores for the field is read from the model
            // (D170).
            PVal::Instance(name) => {
                if !judged {
                    records::judged(ir, &name, &holder(), &path[i..])
                        .map_err(|why| Unresolved::Record(path.join("."), why))?;
                    judged = true;
                }
                records::field(ir, &name, field)
                    .map_err(|why| Unresolved::Record(path.join("."), why))?
            }
            _ => {
                return Err(
                    format!("`{}` is no record, so it has no field `{field}`", holder()).into(),
                );
            }
        };
    }
    Ok(at)
}

/// The items a count of a value counts (records/console-design.md D178): the
/// list `path` reads, or where a name before its end reads a list, what the
/// fields after it read of each of its items, in their order. A live path
/// stays one, whose fields the runtime reads so.
fn items(path: &[String], scope: &Scope, ir: &Ir) -> Result<Staged, Unresolved> {
    for end in 1..path.len() {
        match resolve(&Ast::Path(path[..end].to_vec()), scope, ir)? {
            Staged::Const(PVal::List(list)) => {
                return list
                    .iter()
                    .map(|item| read_fields(item.clone(), path, end, ir))
                    .collect::<Result<Vec<_>, _>>()
                    .map(|items| Staged::Const(PVal::list(items)));
            }
            Staged::Live(_) => break,
            Staged::Const(_) => {}
        }
    }
    read_path(path, scope, ir, true)
}

/// The value or the live path that the field path `path` names in `scope`. A
/// live path that the declared types do not have is refused by name
/// ([`undeclared`]); `counted` is set where a count reads through lists.
fn read_path(path: &[String], scope: &Scope, ir: &Ir, counted: bool) -> Result<Staged, Unresolved> {
    let root = &path[0];
    match scope.read(root) {
        None => Err(format!("`{root}` names nothing in scope in {}", scope.component).into()),
        Some(Bound::Value(v)) => read_fields(v.clone(), path, 1, ir).map(Staged::Const),
        Some(Bound::Live(e)) => {
            if let Some(why) = undeclared(path, scope, ir, counted) {
                return Err(why.into());
            }
            if path.len() == 1 {
                Ok(Staged::Live(e.clone()))
            } else if let Some(Json::Array(p)) = e.get("p") {
                let mut p = p.clone();
                p.extend(path[1..].iter().map(|f| json!(f)));
                Ok(Staged::Live(json!({ "p": p })))
            } else {
                Err(format!("`{root}` is bound to an expression without fields").into())
            }
        }
        // A message the runtime fills (D146) is a text to show.
        Some(Bound::Parts(_)) => Err(format!(
            "`{root}` holds a message whose placeholders are filled at run time: it stands alone \
             as a text run, an accessible name or an argument of a call, and is no value to \
             compare, count or send"
        )
        .into()),
    }
}

/// A parsed expression resolved in `scope`: a constant where every operand
/// is known at build time, else an expression of the program.
fn resolve(ast: &Ast, scope: &Scope, ir: &Ir) -> Result<Staged, Unresolved> {
    Ok(match ast {
        Ast::Path(path) => read_path(path, scope, ir, false)?,
        Ast::Text(s) => Staged::Const(PVal::text(s)),
        Ast::Nat(n) => Staged::Const(PVal::Nat(*n)),
        Ast::Decimal(units) => Staged::Const(PVal::Decimal((*units).into())),
        Ast::Duration(ms) => Staged::Const(PVal::Duration(*ms)),
        Ast::Bool(b) => Staged::Const(PVal::Bool(*b)),
        Ast::Member(m) => Staged::Const(PVal::Member(m.clone())),
        // Where one operand is live, the other stands in the program as a
        // literal. An unknown result over a value of the model's records is
        // none: it refuses the page ([`no_unknown_beside_live`]).
        Ast::Eq(x, y) | Ast::Ne(x, y) => {
            let eq = matches!(ast, Ast::Eq(..));
            let ((a, ua), (b, ub)) = (operand(x, scope, ir)?, operand(y, scope, ir)?);
            let of = compared(if eq { "==" } else { "!=" }, (x, &a), (y, &b), scope, ir)?;
            match (a, b) {
                (Staged::Const(a), Staged::Const(b)) => {
                    let same = a.same(&b);
                    Staged::Const(from_truth(if eq { same } else { same.map(|s| !s) }))
                }
                (a, b) => {
                    no_unknown_beside_live([(&**x, ua), (&**y, ub)], scope, ir)?;
                    Staged::Live(comparison(
                        if eq { "eq" } else { "ne" },
                        live(a)?,
                        live(b)?,
                        of,
                    ))
                }
            }
        }
        Ast::And(x, y) | Ast::Or(x, y) => {
            let is_and = matches!(ast, Ast::And(..));
            let (a, b) = (operand(x, scope, ir), operand(y, scope, ir));
            // `false and x` is false and `true or x` true whatever `x` is
            // (spec crates/sim/src/eval.rs:595-614 at the writers' pin),
            // also where `x` reads through an absent reference: so
            // `present(r) and r.name == "a"` guards its own read (D191).
            let decides = |r: &Result<(Staged, bool), Unresolved>| matches!(r, Ok((Staged::Const(PVal::Bool(t)), _)) if *t != is_and);
            let unread = |r: &Result<(Staged, bool), Unresolved>| {
                matches!(r, Err(Unresolved::Record(_, Unread::Unknown(_))))
            };
            if (decides(&a) && unread(&b)) || (unread(&a) && decides(&b)) {
                return Ok(Staged::Const(PVal::Bool(!is_and)));
            }
            let ((a, ua), (b, ub)) = (a?, b?);
            match (a, b) {
                (Staged::Const(a), Staged::Const(b)) => Staged::Const(from_truth(if is_and {
                    expr::and(a.truth(), b.truth())
                } else {
                    expr::or(a.truth(), b.truth())
                })),
                (a, b) => {
                    no_unknown_beside_live([(&**x, ua), (&**y, ub)], scope, ir)?;
                    Staged::Live(json!({
                        (if is_and { "and" } else { "or" }): [live(a)?, live(b)?]
                    }))
                }
            }
        }
        Ast::Not(a) => match resolve(a, scope, ir)? {
            Staged::Const(a) => Staged::Const(from_truth(a.truth().map(|t| !t))),
            a => Staged::Live(json!({ "not": live(a)? })),
        },
        // Whether a value of the model's records is there (D191): the
        // absent value a record stores is not, any other known value is
        // (spec docs/records.md §2.4). An unknown result stays unknown,
        // and [`Compiler::stage`] refuses it. The runtime holds one absent
        // value for a value that is absent and for one that is not known
        // yet, and so does the service view, so neither is asked.
        Ast::Present(a) | Ast::Absent(a) => {
            let asks_absent = matches!(ast, Ast::Absent(_));
            match operand(a, scope, ir)? {
                (Staged::Const(PVal::Absent), true) => Staged::Const(PVal::Absent),
                (Staged::Const(PVal::Absent), false) | (Staged::Live(_), _) => {
                    return Err(Unresolved::Unsupported(format!(
                        "`{}` is a value of a running service or of its view, where a page \
                         holds one absent value for a value that is absent and for one that is \
                         not known, so a binding asks only a value of the model's records \
                         whether it is absent",
                        a.text()
                    )));
                }
                (Staged::Const(v), _) => {
                    Staged::Const(PVal::Bool(matches!(v, PVal::StoredAbsent) == asks_absent))
                }
            }
        }
        // The number of items of a list known when the page is built is
        // folded; a live list's is the runtime's (D140).
        Ast::Count(a) => {
            // `count` takes "a `List`, a `Set` or a `Map`" (spec
            // docs/contracts.md:556 at the writers' pin). A path into the
            // model's records whose declared type is none of them is
            // refused from the type, before any value is read: with one
            // text whether a reference before it is set or absent (D170).
            if let Ast::Path(path) = &**a
                && frame(&scope.env, &path[0]).is_some_and(|f| f.stored.is_some())
                && let Some(ty) = path_type(path, scope, ir)
                && has_no_count(ir, &ty)
            {
                return Err(Unresolved::Record(
                    a.text(),
                    Unread::Invalid(format!(
                        "its type is {}, which has no number of items: `count` takes a List, a \
                         Set or a Map",
                        types::text(&ty)
                    )),
                ));
            }
            match resolve(a, scope, ir)? {
                // The number of items of an absent list of the model's
                // records is unknown (spec docs/records.md §2.4), never an
                // empty text.
                Staged::Const(PVal::StoredAbsent) => {
                    return Err(Unresolved::Record(
                        a.text(),
                        Unread::Unknown(format!(
                            "it is absent in the model's records, so its number of items is \
                             unknown in the model, and {NO_UNKNOWN}"
                        )),
                    ));
                }
                // A value that is no list has no number of items: the
                // count is unknown, which [`Compiler::stage`] refuses over
                // a value of the model's records.
                Staged::Const(a) => Staged::Const(a.count()),
                Staged::Live(e) => Staged::Live(json!({ "count": e })),
            }
        }
        // The number of items equal to a value (D178), folded or the
        // runtime's as the one of all items is.
        Ast::CountOf(path, x) => {
            let list = Ast::Path(path.clone());
            let (value, is_unknown) = operand(x, scope, ir)?;
            match (items(path, scope, ir)?, value) {
                (Staged::Const(PVal::StoredAbsent), _) => {
                    return Err(Unresolved::Record(
                        list.text(),
                        Unread::Invalid(format!(
                            "it is absent in the model's records, so its number of items is \
                             unknown in the model, and {NO_UNKNOWN}"
                        )),
                    ));
                }
                (Staged::Const(items), Staged::Const(value)) => {
                    Staged::Const(items.count_of(&value))
                }
                (items, value) => {
                    no_unknown_beside_live([(&list, false), (&**x, is_unknown)], scope, ir)?;
                    let of = match operand_kind(x, &value, scope, ir).as_deref() {
                        Some("Decimal") => Some("decimal"),
                        Some("Duration") => Some("duration"),
                        _ => None,
                    };
                    let mut node = json!({ "count": [live(items)?, live(value)?] });
                    if let Some(of) = of {
                        node["of"] = json!(of);
                    }
                    Staged::Live(node)
                }
            }
        }
        // An ordering of values known when the page is built is folded; the
        // runtime orders the rest (D141), a decimal and a duration as the
        // kind its `of` names (D148).
        Ast::Order(order, x, y) => {
            let ((a, ua), (b, ub)) = (operand(x, scope, ir)?, operand(y, scope, ir)?);
            let of = compared(order.symbol(), (x, &a), (y, &b), scope, ir)?;
            match (a, b) {
                (Staged::Const(a), Staged::Const(b)) => {
                    Staged::Const(from_truth(a.ordered(*order, &b)))
                }
                // A stored absence makes the ordering unknown for every
                // live answer (spec docs/records.md §2.4). Fold it here so
                // a surrounding Boolean can still decide the result.
                (Staged::Const(PVal::StoredAbsent), _) | (_, Staged::Const(PVal::StoredAbsent)) => {
                    Staged::Const(PVal::Absent)
                }
                (a, b) => {
                    no_unknown_beside_live([(&**x, ua), (&**y, ub)], scope, ir)?;
                    Staged::Live(comparison(order.key(), live(a)?, live(b)?, of))
                }
            }
        }
    })
}

fn live(s: Staged) -> Result<Json, String> {
    match s {
        Staged::Live(e) => Ok(e),
        Staged::Const(v) => literal(&v)
            .ok_or_else(|| "a build-time list, a record or a Number beside a live value".into()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The one rule of the names in a text (D237), on the cases the runtime
    /// holds (`namesOf`).
    #[test]
    fn name_text_between_backquotes() {
        let cases: Vec<Json> = serde_json::from_str(include_str!("../tests/names-cases.json"))
            .expect("the cases are JSON");
        for case in &cases {
            let nodes: Vec<Json> = names_of(case["text"].as_str().expect("a text"))
                .into_iter()
                .map(|node| match node.get("el") {
                    Some(_) => json!([node["c"][0]["t"], true]),
                    None => json!([node["t"], false]),
                })
                .collect();
            assert_eq!(Json::Array(nodes), case["pieces"], "{}", case["text"]);
        }
    }

    #[test]
    fn local_link_document_or_anchor() {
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
    fn local_link_relative_to_page() {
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
    fn code_language_class_safe_name() {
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
    fn external_address_absolute_url() {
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

    /// A local server's URL is an external address (D108): the loopback
    /// addresses by name, IPv4 and IPv6, each with a port and a path; any
    /// other scheme, a user name and any other IPv6 address stay refused.
    #[test]
    fn local_server_url_external() {
        for href in [
            "http://127.0.0.1:7431/",
            "http://127.0.0.1:7431/report?run=3#jobs",
            "http://localhost:7431/report",
            "https://localhost:8443",
            "http://[::1]:7431/",
            "http://[::1]:7431/logs/run.txt",
            "http://[::1]/",
            "http://[::1]",
        ] {
            assert!(external_link(href), "{href}");
        }
        for href in [
            "file:///tmp/report.csv",
            "file://localhost/report.csv",
            "ftp://127.0.0.1/report.csv",
            "ws://localhost:7431/",
            "javascript:alert(1)",
            "http://user@127.0.0.1:7431/",
            "http://user:secret@localhost:7431/",
            "http://@localhost/",
            "http://[::2]:7431/",
            "http://[fe80::1]/",
            "http://[0:0:0:0:0:0:0:1]/",
            "http://[::1",
            "http://[::1]x/",
            "http://[::1]:/",
            "http://[::1]:123456/",
            "http://::1/",
        ] {
            assert!(!external_link(href), "{href}");
        }
    }

    /// A file beside the site's documents (D108): page-safe segments, the
    /// last a file name with an extension, and no page, anchor, query or
    /// way up.
    #[test]
    fn local_file_page_safe_path() {
        for href in ["report.csv", "logs/run.txt", "a-b/c_d/run.2026-12-18.log"] {
            assert!(local_file(href), "{href}");
        }
        for href in [
            "report",
            "guide.html",
            "docs/guide.html",
            "report.csv#top",
            "report.csv?x=1",
            "../report.csv",
            "./report.csv",
            "/report.csv",
            "logs//run.txt",
            "logs/.run",
            ".hidden.txt",
            "report..csv",
            "report.",
            "a b.txt",
            "",
        ] {
            assert!(!local_file(href), "{href}");
        }
    }

    /// The one rule of a bar's length (records/console-design.md D107), on
    /// the cases the runtime's node test holds (`barWidths`).
    #[test]
    fn bar_length_follows_value_share() {
        let widths = |values: &[&str]| -> Vec<String> {
            let units: Vec<u128> = values
                .iter()
                .map(|v| decimal_units(v).unwrap_or_else(|| panic!("{v}")))
                .collect();
            bar_widths(&units)
        };
        assert_eq!(widths(&["42", "21", "0"]), ["100.00%", "50.00%", "0.00%"]);
        assert_eq!(
            widths(&["120", "90", "30"]),
            ["100.00%", "75.00%", "25.00%"]
        );
        assert_eq!(widths(&["1", "3"]), ["33.33%", "100.00%"]);
        assert_eq!(widths(&["2", "3"]), ["66.66%", "100.00%"]);
        assert_eq!(
            widths(&["1.5", "3", "0.000000001"]),
            ["50.00%", "100.00%", "0.00%"]
        );
        assert_eq!(widths(&["0", "0"]), ["0.00%", "0.00%"]);
        assert_eq!(widths(&["9223372036854775807", "1"]), ["100.00%", "0.00%"]);
        assert_eq!(widths(&[]), Vec::<String>::new());
        for value in [
            "-1",
            "1.",
            ".5",
            "one",
            "1.0000000001",
            "9223372036854775808",
            "",
        ] {
            assert_eq!(decimal_units(value), None, "{value}");
        }
        assert_eq!(decimal_units("007.25"), Some(7_250_000_000));
    }
}
