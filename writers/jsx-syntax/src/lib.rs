//! The JSX and expression parser of the entaxis-ui JSX reader slice
//! (records/console-design.md §3.2) and its kit extension (§3.6): a `.jsx`
//! component file with a field block, read into a tree of the slice's
//! constructs with the byte range of every node, attribute, value and text
//! run, or refused construct by construct with the row of
//! records/jsx-corpus.md §1 it falls under (§3.5). Literal text and `{…}`
//! bindings are distinct kinds. Nothing is emulated: a form spec 0.1 lacks is
//! refused as inexpressible.
//!
//! The parser decides only what the text of one file decides. Which
//! component a tag names (an input, the kit or none) is the reader's.
//!
//! ```
//! let file = "---\nsummary: A title.\nargs:\n  name: Text\n---\n<Heading id=\"t\">{name}</Heading>\n";
//! let parsed = jsx_syntax::parse(file);
//! assert!(parsed.refusals.is_empty());
//! let component = parsed.component.unwrap();
//! assert_eq!(component.parameters()[0].name, "name");
//! assert_eq!(component.root.tag().unwrap().name, "Heading");
//!
//! let kit = "---\nsummary: Body text.\nargs:\n  id: Text\n  children: html\n---\n<Text id={id} role=\"paragraph\">{children}</Text>\n";
//! let component = jsx_syntax::parse(kit).component.unwrap();
//! assert_eq!(component.slot().unwrap().name, "children");
//!
//! let page = "---\nsummary: A page.\n---\n<Heading id=\"t\">Overview</Heading>\n";
//! let component = jsx_syntax::parse(page).component.unwrap();
//! assert!(component.args.is_none() && component.parameters().is_empty());
//! ```

pub mod document;
mod expr;
mod header;
mod markup;
pub mod old;
mod slice;

pub use expr::{ActionCall, CompareOp, Expr, NamedArgument};

/// A half-open byte range `start..end` of the input, in UTF-8 bytes.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct Span {
    pub start: u32,
    pub end: u32,
}

impl Span {
    /// The range `start..end`; offsets beyond `u32::MAX` are clamped, and
    /// [`parse`] refuses an input that long before any span is made.
    pub fn new(start: usize, end: usize) -> Span {
        let clamp = |n: usize| u32::try_from(n).unwrap_or(u32::MAX);
        Span {
            start: clamp(start),
            end: clamp(end),
        }
    }

    /// The bytes of `src` in the range.
    pub fn text(self, src: &str) -> &str {
        &src[self.start as usize..self.end as usize]
    }
}

/// Why a construct is refused (spec `RefusalClass`).
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum Class {
    /// spec 0.1 can express it; the slice does not read it.
    Unsupported,
    /// spec 0.1 has no form for it.
    Inexpressible,
    /// It is no part of what a spec describes.
    OutOfScope,
    /// It is malformed.
    Invalid,
}

impl Class {
    /// `unsupported`, `inexpressible`, `out-of-scope` or `invalid`.
    pub fn name(self) -> &'static str {
        match self {
            Class::Unsupported => "unsupported",
            Class::Inexpressible => "inexpressible",
            Class::OutOfScope => "out-of-scope",
            Class::Invalid => "invalid",
        }
    }
}

/// A construct the slice does not read: its kind (`element:html`,
/// `attribute:form`, ...), class, reason and range (console-design §3.5).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Refusal {
    pub kind: String,
    pub class: Class,
    pub reason: String,
    pub span: Span,
}

impl Refusal {
    pub fn new(
        kind: impl Into<String>,
        class: Class,
        reason: impl Into<String>,
        start: usize,
        end: usize,
    ) -> Refusal {
        Refusal {
            kind: kind.into(),
            class,
            reason: reason.into(),
            span: Span::new(start, end),
        }
    }
}

/// A component file of the slice.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Component {
    /// The whole file.
    pub span: Span,
    pub summary: Option<Summary>,
    /// `None` for a component without parameters (corpus row 72): its
    /// field block has no `args` entry.
    pub args: Option<Args>,
    pub root: Node,
}

impl Component {
    /// The parameters of `args`, in source order; none without `args`.
    pub fn parameters(&self) -> &[Parameter] {
        self.args.as_ref().map_or(&[], |a| &a.parameters)
    }

    /// The slot `children: html` of `args`.
    pub fn slot(&self) -> Option<&Slot> {
        self.args.as_ref().and_then(|a| a.children.as_ref())
    }
}

/// The `summary` entry: prose, kept as a comment.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Summary {
    /// The entry, key through value.
    pub span: Span,
    pub text: String,
    pub text_span: Span,
}

/// The `args` entry: at least one parameter, and the slot of row 62.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Args {
    /// From the key to the end of its last parameter.
    pub span: Span,
    pub parameters: Vec<Parameter>,
    /// The `children: html` entry (corpus row 62).
    pub children: Option<Slot>,
}

/// `children: html` of `args`: the slot a caller's body fills, shown once
/// by `{children}` (rows 61, 62).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Slot {
    /// The entry without its indentation.
    pub span: Span,
    /// `children`.
    pub name: String,
    pub name_span: Span,
    /// `html`.
    pub type_span: Span,
}

/// `name: Type` of `args`, or `name: Text = "text"` with the text a call
/// that gives no argument binds (records/console-design.md D80).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Parameter {
    /// The entry without its indentation.
    pub span: Span,
    pub name: String,
    pub name_span: Span,
    /// The type as written (`ui::FormScope<ui::TraceLine>`).
    pub value_type: String,
    pub type_span: Span,
    /// The default of a Text parameter.
    pub default: Option<ParameterDefault>,
}

/// `= "text"` after a parameter's type: `span` is the text between the
/// quotes, as a literal attribute's.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ParameterDefault {
    pub text: String,
    pub span: Span,
}

/// A tag of any node.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Tag {
    pub name: String,
    pub name_span: Span,
    /// From `<` of the start tag to `>` of the end tag or of `/>`.
    pub span: Span,
    /// The start tag.
    pub start_tag: Span,
    /// From the end of the start tag to the start of the end tag; `None`
    /// for a self-closing tag.
    pub body: Option<Span>,
}

/// A node of a template.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Node {
    /// A portable kind (corpus row 3: Column, Row, Text).
    Element(Element),
    /// A component call (rows 56 to 60).
    Call(Call),
    /// `<If test>` with an optional `<Else>` (rows 42, 43, 45, 47).
    If(If),
    /// `<Each of as>` with one keyed child (rows 48, 49), or with `keyBy="index"`
    /// and one child without a key (D49).
    Each(Each),
    /// `<Query source as ...>` with one child (IR-2).
    Query(Query),
    /// `<Program run as ...>` with one child: the scope of a run in the page
    /// (records/run-host-design.md §3.1).
    Program(Program),
    /// `{children}`, the one child of a portable kind that holds nodes (row
    /// 61).
    Insertion(Insertion),
}

impl Node {
    /// The node's tag; an insertion point has none.
    pub fn tag(&self) -> Option<&Tag> {
        match self {
            Node::Element(n) => Some(&n.tag),
            Node::Call(n) => Some(&n.tag),
            Node::If(n) => Some(&n.tag),
            Node::Each(n) => Some(&n.tag),
            Node::Query(n) => Some(&n.tag),
            Node::Program(n) => Some(&n.tag),
            Node::Insertion(_) => None,
        }
    }

    /// From `<` of the start tag to `>` of the end tag or of `/>`; for an
    /// insertion point, `{children}`.
    pub fn span(&self) -> Span {
        match self {
            Node::Insertion(n) => n.span,
            n => n.tag().map_or(Span::new(0, 0), |t| t.span),
        }
    }

    /// The `key` of the repeated child of an Each, which an If that skips
    /// items may hold (D179).
    pub fn key(&self) -> Option<&Key> {
        match self {
            Node::Element(n) => n.key.as_ref(),
            Node::Call(n) => n.key.as_ref(),
            Node::If(n) => n.then.key(),
            _ => None,
        }
    }

    /// The node and every node below it, in preorder; an Else is no node,
    /// its child is.
    pub fn preorder(&self) -> Vec<&Node> {
        let mut out = Vec::new();
        self.walk(&mut out);
        out
    }

    fn walk<'n>(&'n self, out: &mut Vec<&'n Node>) {
        out.push(self);
        for child in self.children() {
            child.walk(out);
        }
    }

    /// The nodes directly below this one, in source order; the child of an
    /// Else follows the then branch.
    pub fn children(&self) -> Vec<&Node> {
        match self {
            Node::Element(n) => n.children.iter().collect(),
            Node::Call(n) => match &n.body {
                CallBody::Children { nodes, .. } => nodes.iter().collect(),
                _ => Vec::new(),
            },
            Node::If(n) => {
                let mut out = vec![n.then.as_ref()];
                out.extend(n.otherwise.as_ref().map(|e| e.body.as_ref()));
                out
            }
            Node::Each(n) => vec![n.body.as_ref()],
            Node::Query(n) => vec![n.body.as_ref()],
            Node::Program(n) => vec![n.body.as_ref()],
            Node::Insertion(_) => Vec::new(),
        }
    }
}

/// `{children}`: where the slot `children` shows its content.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Insertion {
    /// `{children}` with its braces.
    pub span: Span,
}

/// An attribute: its name, its range (name through the closing quote or
/// brace) and its value.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Attribute {
    pub name: String,
    pub name_span: Span,
    pub span: Span,
    pub value: Value,
}

/// An attribute's value: a literal text and a binding are distinct kinds,
/// so no escaping is needed (corpus decision 4).
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Value {
    /// `a="text"` (row 12): `span` is the text between the quotes,
    /// `quoted` the value with its quotes.
    Text {
        text: String,
        span: Span,
        quoted: Span,
    },
    /// `a={expr}` (row 17); `braces` is the value with its braces, the
    /// expression's own span the text between them.
    Expr { expr: Expr, braces: Span },
    /// `onSubmit={action(name: expr, ...)}` (row 25, IR-4).
    Action { call: ActionCall, braces: Span },
    /// `label={itemLabel(label: expr, ...)}` on a call: the message the
    /// Text parameter `itemLabel` holds, its placeholders filled by the
    /// named arguments when the page is built (records/console-design.md
    /// D83).
    Message { call: ActionCall, braces: Span },
}

impl Value {
    /// The value with its quotes or braces.
    pub fn span(&self) -> Span {
        match self {
            Value::Text { quoted, .. } => *quoted,
            Value::Expr { braces, .. }
            | Value::Action { braces, .. }
            | Value::Message { braces, .. } => *braces,
        }
    }
}

/// Whether `name` names a message the runtime shows, `<code>Message`, the
/// code an identifier that starts with a lowercase letter
/// (records/console-design.md D83).
pub fn is_message(name: &str) -> bool {
    name.strip_suffix("Message").is_some_and(|code| {
        code.starts_with(|c: char| c.is_ascii_lowercase())
            && code.chars().all(|c| c.is_ascii_alphanumeric())
    })
}

/// The code of the message attribute `name` (`negativeMessage` is
/// `negative`), when it names one.
pub fn message_code(name: &str) -> Option<&str> {
    is_message(name).then(|| &name[..name.len() - "Message".len()])
}

/// Why the braces of a message's text `text` are not its placeholders,
/// each a name in braces (`{label}`, an identifier); none when they are
/// (records/console-design.md D83).
pub fn placeholder_problem(text: &str) -> Option<&'static str> {
    let mut rest = text;
    while let Some(at) = rest.find(['{', '}']) {
        if rest[at..].starts_with('}') {
            return Some("a `}` outside a placeholder `{name}`");
        }
        let after = &rest[at + 1..];
        let Some(close) = after.find('}') else {
            return Some("a `{` without its `}`");
        };
        let name = &after[..close];
        let ident = name
            .chars()
            .next()
            .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
            && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_');
        if !ident {
            return Some("a placeholder is a name in braces, `{name}`");
        }
        rest = &after[close + 1..];
    }
    None
}

/// `key={expr}` on the repeated child of an Each (row 23).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Key {
    /// The attribute.
    pub span: Span,
    pub expr: Expr,
    pub braces: Span,
}

/// The portable kinds the slice reads: Column, and with the kit extension
/// Row and Text (row 3); the kinds of a document's blocks
/// (records/console-design.md D52 to D54): the lists and their items, the
/// quote, the table, its rows, cells and caption; a bar list and its
/// bars (D107); the description list, its groups, each a term and
/// its details (D111); the graph of a state machine (D121), an empty
/// element whose attributes bind its graph and marks; the link (D172),
/// which holds runs and takes its one destination as `href` or `external`;
/// the image (D177), an empty element that names its picture's resource
/// and has a label or is decorative; the line of a figure's past (D219), an
/// empty element that binds its points; and a time (D221), an empty element
/// that binds the times it shows.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PortableKind {
    Column,
    Row,
    Text,
    OrderedList,
    UnorderedList,
    ListItem,
    Quote,
    Table,
    TableRow,
    HeaderCell,
    Cell,
    Caption,
    BarList,
    Bar,
    Ring,
    RingPart,
    Strip,
    Line,
    Time,
    DescriptionList,
    DescriptionGroup,
    DescriptionTerm,
    DescriptionDetails,
    Graph,
    Link,
    Image,
    Stage,
}

/// The attributes of a Link that give its destination (`ui::Destination`,
/// records/console-design.md D172), one of them: `href`, a page of the
/// site, an anchor of a page or a file the build ships beside the pages, or
/// `external`, an address outside the site.
pub const LINK_DESTINATIONS: [&str; 2] = ["href", "external"];

/// The attributes of a Graph that bind what it draws and marks (`ui::Diagram`,
/// records/console-design.md D121), each an expression; `maybe` and
/// `failing` mark the transitions whose guard is undecided or stopped with an
/// error (D168).
pub const GRAPH_BINDINGS: [&str; 6] = ["graph", "current", "enabled", "taken", "maybe", "failing"];

/// The codes of a Graph's messages (`ui::Diagram.messages`, D121): the
/// attributes `nodeMessage`, `initialMessage`, `edgeMessage`, for a graph
/// known at run time alone `layoutMessage` (D125), the names of an edge in
/// the states `maybe` and `failing`, `maybeMessage` and `failingMessage`, and
/// the texts of the legend's entries, `legendCurrentMessage` to
/// `legendFailingMessage` (D168).
pub const GRAPH_MESSAGES: [&str; 11] = [
    "node",
    "initial",
    "edge",
    "layout",
    "maybe",
    "failing",
    "legendCurrent",
    "legendEnabled",
    "legendTaken",
    "legendMaybe",
    "legendFailing",
];

/// The attributes of a Stage that bind what its script gets and what it lets a
/// reader choose (`ui::Drawing`, records/console-design.md D236), each an
/// expression.
pub const STAGE_BINDINGS: [&str; 2] = ["value", "entries"];

/// The texts of a Stage (D236): what its drawing shows, the words of the button
/// that ends its script, and the ID of the element that repeats its entries.
pub const STAGE_TEXTS: [&str; 3] = ["about", "stop", "within"];

/// The attributes of a Time (records/console-design.md D221), each a binding.
pub const TIMES: [&str; 4] = ["since", "until", "asOf", "at"];

/// The attributes of a Cell that shows a figure (records/console-design.md
/// D222) which are bindings: the figure, a number or a duration, and how many
/// digits stand after the point of a number.
pub const FIGURES: [&str; 3] = ["number", "duration", "digits"];

/// What the total of a column says of its figures (D222).
pub const TOTALS: [&str; 2] = ["sum", "largest"];

impl PortableKind {
    /// Every portable kind of the slice.
    pub const ALL: [PortableKind; 27] = [
        PortableKind::Column,
        PortableKind::Row,
        PortableKind::Text,
        PortableKind::OrderedList,
        PortableKind::UnorderedList,
        PortableKind::ListItem,
        PortableKind::Quote,
        PortableKind::Table,
        PortableKind::TableRow,
        PortableKind::HeaderCell,
        PortableKind::Cell,
        PortableKind::Caption,
        PortableKind::BarList,
        PortableKind::Bar,
        PortableKind::Ring,
        PortableKind::RingPart,
        PortableKind::Strip,
        PortableKind::Line,
        PortableKind::Time,
        PortableKind::DescriptionList,
        PortableKind::DescriptionGroup,
        PortableKind::DescriptionTerm,
        PortableKind::DescriptionDetails,
        PortableKind::Graph,
        PortableKind::Link,
        PortableKind::Image,
        PortableKind::Stage,
    ];

    /// The tag and the `ui::ElementKind` member: `Column`, `Row`, `Text`,
    /// `OrderedList`, `UnorderedList`, `ListItem`, `Quote`, `Table`, `TableRow`,
    /// `HeaderCell`, `Cell`, `Caption`, `BarList`, `Bar`, `Ring`, `RingPart`, `Strip`,
    /// `Line`, `Time`, `DescriptionList`, `DescriptionGroup`, `DescriptionTerm`,
    /// `DescriptionDetails`, `Graph`, `Link`, `Image`, `Stage`.
    pub fn name(self) -> &'static str {
        match self {
            PortableKind::Column => "Column",
            PortableKind::Row => "Row",
            PortableKind::Text => "Text",
            PortableKind::OrderedList => "OrderedList",
            PortableKind::UnorderedList => "UnorderedList",
            PortableKind::ListItem => "ListItem",
            PortableKind::Quote => "Quote",
            PortableKind::Table => "Table",
            PortableKind::TableRow => "TableRow",
            PortableKind::HeaderCell => "HeaderCell",
            PortableKind::Cell => "Cell",
            PortableKind::Caption => "Caption",
            PortableKind::BarList => "BarList",
            PortableKind::Bar => "Bar",
            PortableKind::Ring => "Ring",
            PortableKind::RingPart => "RingPart",
            PortableKind::Strip => "Strip",
            PortableKind::Line => "Line",
            PortableKind::Time => "Time",
            PortableKind::DescriptionList => "DescriptionList",
            PortableKind::DescriptionGroup => "DescriptionGroup",
            PortableKind::DescriptionTerm => "DescriptionTerm",
            PortableKind::DescriptionDetails => "DescriptionDetails",
            PortableKind::Graph => "Graph",
            PortableKind::Link => "Link",
            PortableKind::Image => "Image",
            PortableKind::Stage => "Stage",
        }
    }

    /// The kind a tag names.
    pub fn of(tag: &str) -> Option<PortableKind> {
        PortableKind::ALL.into_iter().find(|k| k.name() == tag)
    }

    /// Whether the kind holds runs, exactly `{children}`, as a Text does;
    /// every other kind holds nodes. A data cell, a list item and the details
    /// of a term hold nodes, so their `{children}` shows text or kit elements;
    /// a header cell and a term hold runs (records/console-design.md D143,
    /// D215). A Link holds runs: its text is its name (D172).
    pub fn holds_text(self) -> bool {
        matches!(
            self,
            PortableKind::Text
                | PortableKind::Quote
                | PortableKind::HeaderCell
                | PortableKind::Caption
                | PortableKind::Bar
                | PortableKind::RingPart
                | PortableKind::DescriptionTerm
                | PortableKind::Link
        )
    }

    /// Whether the kind is a block of a document, which takes `id`,
    /// `variant` and `key` alone: its kind is its semantics. A Cell takes a
    /// figure beside them, and a HeaderCell that its reader may sort by it
    /// (records/console-design.md D222).
    pub fn is_document(self) -> bool {
        !matches!(
            self,
            PortableKind::Column
                | PortableKind::Row
                | PortableKind::Text
                | PortableKind::BarList
                | PortableKind::Bar
                | PortableKind::Ring
                | PortableKind::RingPart
                | PortableKind::Strip
                | PortableKind::Line
                | PortableKind::Time
                | PortableKind::Graph
                | PortableKind::Link
                | PortableKind::Image
                | PortableKind::Stage
        )
    }

    /// The attributes a chart and its parts take beside `id`, `variant` and
    /// `key`: a bar list's `label`, its accessible name, and a bar's `value`
    /// (records/console-design.md D107); a ring's or a strip's `label`, what its
    /// parts are parts of, and a part's `value` and tone (D181, D238); a line's `points` and the
    /// message that says them (D219); the times of a time (D221); none for
    /// another kind.
    pub fn chart_attributes(self) -> &'static [&'static str] {
        match self {
            PortableKind::BarList | PortableKind::Ring | PortableKind::Strip => &["label"],
            PortableKind::Bar => &["value"],
            PortableKind::RingPart => &["value", "tone", "tones"],
            PortableKind::Line => &["points", "pastMessage"],
            PortableKind::Time => &TIMES,
            _ => &[],
        }
    }
}

/// A portable kind with its attributes in source order (`id` among them,
/// `key` apart), its child nodes (a Column, a Row, a list) or its text (a
/// Text or a list item, whose one run is `{children}`).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Element {
    pub tag: Tag,
    pub kind: PortableKind,
    pub attributes: Vec<Attribute>,
    pub key: Option<Key>,
    pub children: Vec<Node>,
    pub text: Option<TextBody>,
}

impl Element {
    pub fn attribute(&self, name: &str) -> Option<&Attribute> {
        self.attributes.iter().find(|a| a.name == name)
    }
}

/// A component call: its attributes in source order (`key` apart; among
/// them `as` and `onSubmit` or `onChange`, the form scope and the submission a
/// call of a form binds, records/console-design.md D142,
/// records/page-decisions.md D246) and its body.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Call {
    pub tag: Tag,
    /// What tells the elements of this call from those of another call beside
    /// it. A new component takes an `id` instead; an old one has none
    /// (records/old-page-reader.md).
    pub segment: Option<String>,
    pub attributes: Vec<Attribute>,
    pub key: Option<Key>,
    pub body: CallBody,
}

/// The body of a call.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum CallBody {
    /// A self-closing call (row 57).
    None,
    /// One line of text and `{expr}` runs (rows 27 to 29, 31, 58).
    Text(TextBody),
    /// Elements, indentation between them dropped (rows 36, 59, 60).
    Children { span: Span, nodes: Vec<Node> },
}

/// A text body.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct TextBody {
    pub span: Span,
    pub runs: Vec<TextRun>,
}

/// A run of a text body.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum TextRun {
    /// Literal text, spaces beside an interpolation kept.
    Literal { text: String, span: Span },
    /// `{expr}`; `braces` with the braces.
    Expr { expr: Expr, braces: Span },
    /// `{children}`, the one run of a Text (row 31); `span` with the
    /// braces.
    Children { span: Span },
    /// A run that an old component file writes as an element, such as
    /// `<code>` (records/old-page-reader.md); a new one has none.
    Inline {
        form: Inline,
        run: Box<TextRun>,
        span: Span,
    },
}

/// The form of an inline run (`ui::InlineForm`).
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Inline {
    Emphasis,
    Strong,
    Code,
    /// A link and its one destination, the attribute `href` or `external`.
    Link(Attribute),
}

/// `<If test={...}>` then `<Else>`.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct If {
    pub tag: Tag,
    /// The `test` attribute; its value is [`Value::Expr`].
    pub test: Attribute,
    pub then: Box<Node>,
    pub otherwise: Option<Else>,
}

/// `<Else>` and its one child.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Else {
    pub tag: Tag,
    pub body: Box<Node>,
}

/// `<Each of={path} as="item">` and its one keyed child, or `<Each of={path}
/// as="item" keyBy="index">` and its one child without a key, whose items
/// are keyed by their position (records/console-design.md D49).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Each {
    pub tag: Tag,
    /// The `of` attribute; its value is a [`Value::Expr`] of a path.
    pub of: Attribute,
    /// The `as` attribute; its value is a [`Value::Text`] identifier.
    pub item: Attribute,
    /// `keyBy="index"`, when the items are keyed by their position.
    pub key_by: Option<Attribute>,
    pub body: Box<Node>,
}

/// `<Query source="use" ... as="scope">` and its one child.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Query {
    pub tag: Tag,
    /// The `source` attribute, a [`Value::Text`] identifier.
    pub source: Attribute,
    /// The `as` attribute, a [`Value::Text`] identifier.
    pub item: Attribute,
    /// The other attributes: the inputs of the use.
    pub arguments: Vec<Attribute>,
    /// The messages of the scope's `error`, `<code>Message`
    /// (records/console-design.md D83).
    pub messages: Vec<Attribute>,
    pub body: Box<Node>,
}

/// `<Program run="todoRun" as="run" ...>` and its one child: the scope of
/// the page's run of a declared program (records/run-host-design.md §3.1).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Program {
    pub tag: Tag,
    /// The `run` attribute, a [`Value::Text`] identifier naming a
    /// `ui::ProgramRun`.
    pub run: Attribute,
    /// The `as` attribute, a [`Value::Text`] identifier.
    pub item: Attribute,
    /// The messages of the run's `error`, `<code>Message`, each code one of
    /// [`RUN_MESSAGES`].
    pub messages: Vec<Attribute>,
    pub body: Box<Node>,
}

/// The codes of the messages of a Program scope (`ui::ProgramScope`,
/// records/run-host-design.md §2).
pub const RUN_MESSAGES: [&str; 5] = ["isolation", "start", "load", "refused", "trap"];

/// What [`parse`] makes of a file: the component when nothing is refused,
/// and every refusal found.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Parsed {
    pub component: Option<Component>,
    pub refusals: Vec<Refusal>,
}

/// Read the text of a `.jsx` component file.
pub fn parse(src: &str) -> Parsed {
    if u32::try_from(src.len()).is_err() {
        return Parsed {
            component: None,
            refusals: vec![markup::syntax(0, 0, "the file is longer than 4 GiB")],
        };
    }
    let mut refusals = Vec::new();
    let component = slice::component(src, &mut refusals);
    Parsed {
        component: component.filter(|_| refusals.is_empty()),
        refusals,
    }
}
