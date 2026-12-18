//! The lowering of documents (records/console-design.md D70, org decision B
//! of 2026-12-17): each Document of the catalog contract
//! `contracts::document` (spec `spec/contracts/document/document.spec`,
//! docs/library.md §2.8) becomes a `ui::Page`, its entry Component and the
//! Elements of its title, blocks and sections, added to the model before
//! the compile step. [`crate::compile`] and [`crate::html`] render them by
//! the writer's one mapping of elements to HTML (D33), as they render any
//! IR: nothing here writes HTML, and no instance of the contract is
//! rendered directly.
//!
//! - The page is `<path>.html` (D58), titled by the document's title. Its
//!   entry is one Column, the document's name as its ID, holding the title
//!   as a heading of level 1, the document's blocks, then each section's
//!   title as a heading one level deeper than the section around it, its
//!   blocks and its subsections, in order (D51). A section below level 6
//!   is refused.
//! - Blocks (D52 to D54, D57): a Paragraph is a Text of role Paragraph,
//!   Bullets an UnorderedList and Numbered an OrderedList of a ListItem per
//!   item, Code a Text of role Code with its language, Quote a Quote, and
//!   Table a Table of its caption, a Caption as its first child when the
//!   block's `caption` is not empty, a header row, a HeaderCell per
//!   column, and a TableRow of a Cell per cell for each row.
//! - Runs (D55, D56): each run is a Run of form Literal whose inline form
//!   is the run's kind; a Link goes to an href, a document of the site, an
//!   anchor of the page or a file the build ships beside them (D108), or to
//!   an external http or https address, a local server's among them. A
//!   literal of prose holding `*`, `_`, a backquote, `[`, `<` or `\` is
//!   refused, never read as markup: the text of a paragraph, a quote and an
//!   authored list item, a title, a caption and an authored table's column.
//!   A code block's text is verbatim code (D72), and so are a Code run's and
//!   data (D97): a table's cells, authored or expanded, and an expanded
//!   table's columns and list's items, which hold values of the model. They
//!   are written as they are and escaped as any text.
//! - IDs: a block, a section's heading and a row take their instance's
//!   name, the title's heading `title`, a table's caption `caption` and its
//!   header row `head`, an item and
//!   a cell their position from 1; a name its siblings hold already takes
//!   `-2`, `-3`, ... (no instance name holds a `-`).
//! - The table of `impl Tabled` and the list of `impl Listed` in a section
//!   are the blocks spec's shared expansion gives (`spec_document::expand`,
//!   docs/library.md §2.8): before anything is lowered, the model is
//!   expanded, and each expanded block is a Table or Bullets block of its
//!   section, after the section's own blocks, lowered as an authored block
//!   is, its columns, cells and items data. Its rows, cells and items are
//!   the crate's; the lowering keeps no rule of its own for them. An
//!   expansion error refuses the model with the crate's code, at the span
//!   the crate names.
//!
//! Every lowered instance carries the span of the contract instance it
//! comes from, so a refusal of the compile step points at the document; an
//! instance of an expanded block, its rows and its runs, has the span of
//! its implementation. The lowering refuses what it cannot map itself, by
//! name and at the instance's span, and then nothing is written.

use std::collections::{BTreeMap, BTreeSet};

use spec_document::{BLOCK, ExpandError, LISTED, ROW, RUN, SECTION, TABLED};
use spec_model::{Assignment, Impl, Instance, Model, Span, Value};

use crate::Refusal;
use crate::compile::{code_language, external_link, local_file, local_link, shipped, unshipped};
use crate::model::{Ir, Obj};

const DOCUMENT: &str = "contracts::document::Document";

/// The characters a markup format reads, which a literal of prose does not
/// hold.
const MARKUP: [char; 6] = ['*', '_', '`', '[', '<', '\\'];

/// The deepest heading of a page (`h6`).
const MAX_LEVEL: usize = 6;

/// The fields of a Block, each read by some kinds.
const BLOCK_FIELDS: [&str; 6] = ["text", "items", "language", "columns", "rows", "caption"];

/// The model with each Document lowered into instances of the IR, or none
/// when it holds no Document.
pub(crate) fn lower(model: &Model) -> Result<Option<Model>, Refusal> {
    {
        let ir = Ir::new(model);
        let documents = ir.of_type(DOCUMENT);
        let Some(first) = documents.first() else {
            return Ok(None);
        };
        if model.type_decl("ui::Page").is_none() {
            return Err(first.invalid(
                "ui-web lowers a document into its IR, which the model does not hold: build the \
                 documents with the IR, the package ui, as a dependency",
            ));
        }
    }
    let (mut lowered, expanded) = expand(model)?;
    let mut out = Out::default();
    {
        let ir = Ir::new(&lowered);
        for d in &ir.of_type(DOCUMENT) {
            Lowering {
                ir: &ir,
                doc: d.name(),
                expanded: &expanded,
                next: 0,
                out: &mut out,
            }
            .document(d)?;
        }
    }
    lowered.instances.extend(out.instances);
    lowered.spans.extend(out.spans);
    Ok(Some(lowered))
}

/// The model with its `Tabled` and `Listed` implementations expanded by
/// spec's shared expansion into the blocks they stand for, each instance it
/// adds at the span of its implementation, and the names of those blocks;
/// or the crate's errors, the first one's code and span.
fn expand(model: &Model) -> Result<(Model, BTreeSet<String>), Refusal> {
    let mut expanded = spec_document::expand(model).map_err(|errors| refusal(model, &errors))?;
    // Each implementation's block ends the blocks of its section, in the
    // order of the implementations; its rows, cells and items are the
    // instances it names.
    let mut by_section: BTreeMap<&str, Vec<&Impl>> = BTreeMap::new();
    for i in &model.impls {
        if i.trait_name != TABLED && i.trait_name != LISTED {
            continue;
        }
        if let Some(Value::Ref { name }) = i
            .values
            .iter()
            .find(|a| a.field == "section")
            .map(|a| &a.value)
        {
            by_section.entry(name.as_str()).or_default().push(i);
        }
    }
    let mut spans = BTreeMap::new();
    let mut blocks_added = BTreeSet::new();
    for (section, impls) in by_section {
        let blocks = block_names(&expanded, section);
        let authored = block_names(model, section).len();
        for (block, i) in blocks.iter().skip(authored).zip(impls) {
            blocks_added.insert(block.clone());
            let Some(span) = impl_span(model, i) else {
                continue;
            };
            for name in parts(&expanded, block) {
                spans.insert(format!("instance:{name}"), span.clone());
            }
        }
    }
    for (node, span) in spans {
        expanded.spans.entry(node).or_insert(span);
    }
    Ok((expanded, blocks_added))
}

/// The refusal of the expansion's `errors`: the first one's code and span,
/// every one's message.
fn refusal(model: &Model, errors: &[ExpandError]) -> Refusal {
    let message = errors
        .iter()
        .map(|e| format!("{}: {e}", e.code()))
        .collect::<Vec<_>>()
        .join("; ");
    let first = errors.first().map(|e| e.diagnostic(model));
    Refusal {
        code: errors.first().map_or(crate::INVALID, ExpandError::code),
        message: format!(
            "the expansion of Tabled and Listed (spec-document) refuses the model: {message}"
        ),
        span: first.and_then(|d| d.span),
    }
}

/// The names of the blocks of the section `section` of `model`, in order.
fn block_names(model: &Model, section: &str) -> Vec<String> {
    let blocks = model
        .instance(section)
        .and_then(|s| s.values.iter().find(|a| a.field == "blocks"))
        .map(|a| &a.value);
    match blocks {
        Some(Value::List { items }) => items
            .iter()
            .filter_map(|v| match v {
                Value::Ref { name } => Some(name.clone()),
                _ => None,
            })
            .collect(),
        _ => Vec::new(),
    }
}

/// The block `block` of `model` and the instances it names: its rows, and
/// the runs of its rows' cells and of its items.
fn parts(model: &Model, block: &str) -> Vec<String> {
    let refs = |name: &str, field: &str| -> Vec<String> {
        let mut out = Vec::new();
        let value = model
            .instance(name)
            .and_then(|i| i.values.iter().find(|a| a.field == field))
            .map(|a| &a.value);
        collect_refs(value, &mut out);
        out
    };
    let mut names = vec![block.to_string()];
    for row in refs(block, "rows") {
        names.extend(refs(&row, "cells"));
        names.push(row);
    }
    names.extend(refs(block, "items"));
    names
}

/// The names of the references `value` holds, in lists at any depth.
fn collect_refs(value: Option<&Value>, out: &mut Vec<String>) {
    match value {
        Some(Value::Ref { name }) => out.push(name.clone()),
        Some(Value::List { items }) => {
            for item in items {
                collect_refs(Some(item), out);
            }
        }
        _ => {}
    }
}

/// The instances of the IR a lowering adds, and their spans.
#[derive(Default)]
struct Out {
    instances: Vec<Instance>,
    spans: BTreeMap<String, Span>,
}

/// The lowering of one document.
struct Lowering<'l, 'm, 'i> {
    ir: &'i Ir<'m>,
    /// The document's instance name, which every instance it adds starts
    /// with (`guide/element3`): a name with `/` is no instance name of a
    /// source, so none clashes.
    doc: &'m str,
    /// The blocks spec-document expanded, whose columns and items are
    /// data.
    expanded: &'l BTreeSet<String>,
    next: usize,
    out: &'l mut Out,
}

/// The IDs of siblings: each name once, a repeated one with its count.
#[derive(Default)]
struct Ids(BTreeMap<String, usize>);

impl Ids {
    fn take(&mut self, name: &str) -> String {
        let n = self.0.entry(name.to_string()).or_default();
        *n += 1;
        if *n == 1 {
            name.to_string()
        } else {
            format!("{name}-{n}")
        }
    }
}

fn text(value: &str) -> Value {
    Value::Text {
        value: value.into(),
    }
}

fn member(name: &str) -> Value {
    Value::Member { name: name.into() }
}

fn list(items: Vec<Value>) -> Value {
    Value::List { items }
}

/// The name of an instance without its package (`docs::guide` is `guide`).
fn base(name: &str) -> &str {
    name.rsplit("::").next().unwrap_or(name)
}

/// Whether a field's value is unset, an empty text or an empty list.
fn empty(value: Option<&Value>) -> bool {
    match value {
        None => true,
        Some(Value::Text { value }) => value.is_empty(),
        Some(Value::List { items }) => items.is_empty(),
        Some(_) => false,
    }
}

/// A document's path, the contract's check: segments of letters, digits,
/// `_` and `-` joined by `/`, so `<path>.html` is a page's file (rule
/// pageFile).
fn document_path(path: &str) -> bool {
    path.split('/').all(|s| {
        !s.is_empty()
            && s.bytes()
                .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
    })
}

/// What the text of a run is.
#[derive(Clone, Copy, PartialEq, Eq)]
enum Reading {
    /// Authored prose, which holds no character a markup format reads but
    /// in a Code run, whose text is verbatim code (D97).
    Prose,
    /// A value of the model, written as it is (D97): a table's cell, an
    /// expanded list's item.
    Data,
    /// A code block's text, Plain runs written as they are (D72).
    Code,
}

/// A literal of prose, which holds no character a markup format reads
/// there; `what` names it (`the text`). Code, a code block's text and a
/// Code run's, and data are no prose.
fn literal(at: &Obj, what: &str, value: &str) -> Result<(), Refusal> {
    match value.chars().find(|c| MARKUP.contains(c)) {
        Some(c) => Err(at.unsupported(format!(
            "{what} {value:?} holds `{c}`: ui-web writes a document's prose as the contract's \
             runs and refuses a literal of prose holding *, _, a backquote, [, < or \\, which a \
             markup format reads, rather than guess its markup; only code, a code block's text \
             and a Code run's, and data, a table's cells and the columns and items spec-document \
             expands, are verbatim"
        ))),
        None => Ok(()),
    }
}

/// A title of a document or a section, which names a page or a heading.
fn title<'m>(at: &Obj<'m, '_>) -> Result<&'m str, Refusal> {
    let title = at.req_text("title")?;
    if title.trim().is_empty() {
        return Err(at.invalid("an empty title: a page and a heading are named by their title"));
    }
    literal(at, "the title", title)?;
    Ok(title)
}

/// The span of an implementation, its node `impl:<trait> for <type>`.
fn impl_span(model: &Model, i: &Impl) -> Option<Span> {
    model
        .spans
        .get(&format!("impl:{} for {}", i.trait_name, i.ty))
        .cloned()
}

/// The lists of runs a field holds (`items`, `cells`), by their instance
/// names; an absent list is empty.
fn run_lists<'m>(at: &Obj<'m, '_>, field: &str) -> Result<Vec<Vec<&'m str>>, Refusal> {
    let wrong = || at.invalid(format!("field `{field}` holds no list of lists of runs"));
    match at.value(field) {
        None => Ok(Vec::new()),
        Some(Value::List { items }) => items
            .iter()
            .map(|item| match item {
                Value::List { items } => items
                    .iter()
                    .map(|v| match v {
                        Value::Ref { name } => Ok(name.as_str()),
                        _ => Err(wrong()),
                    })
                    .collect(),
                _ => Err(wrong()),
            })
            .collect(),
        Some(_) => Err(wrong()),
    }
}

impl<'m, 'i> Lowering<'_, 'm, 'i> {
    /// Adds an instance of the IR type `ui::<ty>` with `values` at `span`,
    /// and gives a reference to it.
    fn add(&mut self, ty: &str, span: &Option<Span>, values: Vec<(&str, Value)>) -> Value {
        self.next += 1;
        let name = format!("{}/{}{}", self.doc, ty.to_ascii_lowercase(), self.next);
        if let Some(span) = span {
            self.out
                .spans
                .insert(format!("instance:{name}"), span.clone());
        }
        self.out.instances.push(Instance {
            name: name.clone(),
            package: None,
            context: Vec::new(),
            ty: format!("ui::{ty}"),
            args: Vec::new(),
            values: values
                .into_iter()
                .map(|(field, value)| Assignment {
                    field: field.into(),
                    value,
                })
                .collect(),
        });
        Value::Ref { name }
    }

    /// The text runs of one plain literal: a title, a column, an address.
    fn plain(&mut self, span: &Option<Span>, value: &str) -> Value {
        let run = self.add(
            "Run",
            span,
            vec![("form", member("Literal")), ("literal", text(value))],
        );
        self.add("TextRuns", span, vec![("runs", list(vec![run]))])
    }

    /// The body of an element of `kind` with the ID `id` and `fields`.
    fn element(
        &mut self,
        span: &Option<Span>,
        id: String,
        kind: &str,
        fields: Vec<(&str, Value)>,
    ) -> Value {
        let mut values = vec![("id", text(&id)), ("kind", member(kind))];
        values.extend(fields);
        let element = self.add("Element", span, values);
        self.add(
            "Body",
            span,
            vec![("form", member("Element")), ("element", element)],
        )
    }

    /// A heading of `level` showing `title`.
    fn heading(&mut self, span: &Option<Span>, id: String, title: &str, level: usize) -> Value {
        let level = self.add(
            "Binding",
            span,
            vec![("expression", text(&level.to_string()))],
        );
        let semantics = self.add(
            "Semantics",
            span,
            vec![("role", member("Heading")), ("level", level)],
        );
        let runs = self.plain(span, title);
        self.element(
            span,
            id,
            "Heading",
            vec![("text", runs), ("semantics", semantics)],
        )
    }

    fn document(&mut self, d: &Obj<'m, 'i>) -> Result<(), Refusal> {
        let path = d.text("path")?.unwrap_or_default();
        if !document_path(path) {
            return Err(d.invalid(format!(
                "the path `{path}`: a document's path is segments of letters, digits, `_` and `-` \
                 joined by `/`, without an extension (the contract's check), written to the page \
                 `<path>.html`"
            )));
        }
        let file = format!("{path}.html");
        let title = title(d)?;
        let span = d.span();
        let mut ids = Ids::default();
        let mut kids = vec![self.heading(&span, ids.take("title"), title, 1)];
        for b in d.references("blocks")? {
            kids.push(self.block(b, &mut ids)?);
        }
        for s in d.references("sections")? {
            self.section(s, 2, &mut ids, &mut kids)?;
        }
        let name = base(d.name());
        let root = self.element(
            &span,
            name.to_string(),
            "Column",
            vec![("children", list(kids))],
        );
        let entry = self.add(
            "Component",
            &span,
            vec![("symbol", text(name)), ("body", root)],
        );
        self.add(
            "Page",
            &span,
            vec![
                ("file", text(&file)),
                ("title", text(title)),
                ("entry", entry),
            ],
        );
        Ok(())
    }

    /// The section `name` of `level`: its heading, blocks and subsections,
    /// after `kids`.
    fn section(
        &mut self,
        name: &'m str,
        level: usize,
        ids: &mut Ids,
        kids: &mut Vec<Value>,
    ) -> Result<(), Refusal> {
        let ir = self.ir;
        let s = ir.obj(name, SECTION)?;
        if level > MAX_LEVEL {
            return Err(s.unsupported(format!(
                "a section of level {level} in the document `{}`: a page has headings of levels 1 \
                 to 6, the document's title 1 and each section one level deeper than the section \
                 that holds it",
                self.doc
            )));
        }
        let title = title(&s)?;
        let span = s.span();
        kids.push(self.heading(&span, ids.take(base(name)), title, level));
        for b in s.references("blocks")? {
            kids.push(self.block(b, ids)?);
        }
        for sub in s.references("sections")? {
            self.section(sub, level + 1, ids, kids)?;
        }
        Ok(())
    }

    /// The body of the block `name`.
    fn block(&mut self, name: &'m str, ids: &mut Ids) -> Result<Value, Refusal> {
        let ir = self.ir;
        let b = ir.obj(name, BLOCK)?;
        let kind = b.req_member("kind")?;
        let reads: &[&str] = match kind {
            "Paragraph" | "Quote" => &["text"],
            "Bullets" | "Numbered" => &["items"],
            "Code" => &["text", "language"],
            "Table" => &["columns", "rows", "caption"],
            other => return Err(b.unsupported(format!("the block kind {other}"))),
        };
        for field in BLOCK_FIELDS {
            if !reads.contains(&field) && !empty(b.value(field)) {
                return Err(b.invalid(format!(
                    "a {kind} block holds `{field}`, which a {kind} block does not read"
                )));
            }
        }
        let span = b.span();
        let id = ids.take(base(name));
        Ok(match kind {
            "Paragraph" | "Quote" => {
                let runs = self
                    .runs(&b, &b.references("text")?, Reading::Prose)?
                    .ok_or_else(|| b.invalid(format!("a {kind} block without text")))?;
                if kind == "Quote" {
                    self.element(&span, id, "Quote", vec![("text", runs)])
                } else {
                    let semantics =
                        self.add("Semantics", &span, vec![("role", member("Paragraph"))]);
                    self.element(
                        &span,
                        id,
                        "Text",
                        vec![("text", runs), ("semantics", semantics)],
                    )
                }
            }
            "Bullets" | "Numbered" => {
                let items = run_lists(&b, "items")?;
                if items.is_empty() {
                    return Err(b.invalid(format!("a {kind} block without items")));
                }
                // An expanded list's items are the instances' names, data;
                // an authored list's items are prose.
                let reading = if self.expanded.contains(name) {
                    Reading::Data
                } else {
                    Reading::Prose
                };
                let mut kids = Vec::new();
                for (n, item) in items.iter().enumerate() {
                    let mut fields = Vec::new();
                    if let Some(runs) = self.runs(&b, item, reading)? {
                        fields.push(("text", runs));
                    }
                    kids.push(self.element(&span, (n + 1).to_string(), "ListItem", fields));
                }
                let list_kind = if kind == "Bullets" {
                    "UnorderedList"
                } else {
                    "OrderedList"
                };
                self.element(&span, id, list_kind, vec![("children", list(kids))])
            }
            "Code" => {
                let language = b.text("language")?.unwrap_or_default();
                if !language.is_empty() && !code_language(language) {
                    return Err(b.invalid(format!(
                        "the language `{language}`: a code block's language is \
                         ^[A-Za-z0-9][A-Za-z0-9_+#.-]{{0,31}}$ (rule codeLanguage), a name safe \
                         in a class"
                    )));
                }
                let semantics = self.add("Semantics", &span, vec![("role", member("Code"))]);
                let mut fields = vec![("semantics", semantics)];
                if !language.is_empty() {
                    fields.push(("language", self.plain(&span, language)));
                }
                if let Some(runs) = self.runs(&b, &b.references("text")?, Reading::Code)? {
                    fields.push(("text", runs));
                }
                self.element(&span, id, "Text", fields)
            }
            _ => self.table(&b, id)?,
        })
    }

    /// A Table block: its caption, none when empty, a header row of its
    /// columns, then a row per Row. The caption is a title, prose; the
    /// cells are data, and so are the columns of an expanded table, the
    /// names of the fields of a type (D97).
    fn table(&mut self, b: &Obj<'m, 'i>, id: String) -> Result<Value, Refusal> {
        let ir = self.ir;
        let span = b.span();
        let columns = b.texts("columns")?;
        if columns.is_empty() {
            return Err(b.invalid("a Table block without columns"));
        }
        let mut ids = Ids::default();
        let mut rows = Vec::new();
        let caption = b.text("caption")?.unwrap_or_default();
        if !caption.is_empty() {
            literal(b, "the caption", caption)?;
            let runs = self.plain(&span, caption);
            rows.push(self.element(&span, ids.take("caption"), "Caption", vec![("text", runs)]));
        }
        let expanded = self.expanded.contains(b.name());
        let mut header = Vec::new();
        for (n, column) in columns.iter().enumerate() {
            if !expanded {
                literal(b, "the column", column)?;
            }
            let mut fields = Vec::new();
            if !column.is_empty() {
                fields.push(("text", self.plain(&span, column)));
            }
            header.push(self.element(&span, (n + 1).to_string(), "HeaderCell", fields));
        }
        let head = self.element(
            &span,
            ids.take("head"),
            "TableRow",
            vec![("children", list(header))],
        );
        rows.push(head);
        for row in b.references("rows")? {
            let r = ir.obj(row, ROW)?;
            let cells = run_lists(&r, "cells")?;
            if cells.len() != columns.len() {
                return Err(r.invalid(format!(
                    "{} cells in a row of the table `{}` of {} columns: a row holds one cell per \
                     column",
                    cells.len(),
                    b.name(),
                    columns.len()
                )));
            }
            let row_span = r.span();
            let mut kids = Vec::new();
            for (n, cell) in cells.iter().enumerate() {
                let mut fields = Vec::new();
                if let Some(runs) = self.runs(&r, cell, Reading::Data)? {
                    fields.push(("text", runs));
                }
                kids.push(self.element(&row_span, (n + 1).to_string(), "Cell", fields));
            }
            rows.push(self.element(
                &row_span,
                ids.take(base(row)),
                "TableRow",
                vec![("children", list(kids))],
            ));
        }
        Ok(self.element(&span, id, "Table", vec![("children", list(rows))]))
    }

    /// The text runs of the runs `names` of `at` read as `reading`, none
    /// without a run; the runs of a code block are Plain and their text
    /// verbatim code, and the text of data is verbatim too.
    fn runs(
        &mut self,
        at: &Obj<'m, 'i>,
        names: &[&'m str],
        reading: Reading,
    ) -> Result<Option<Value>, Refusal> {
        if names.is_empty() {
            return Ok(None);
        }
        let mut runs = Vec::new();
        for name in names {
            runs.push(self.run(at, name, reading)?);
        }
        let span = at.span();
        Ok(Some(self.add(
            "TextRuns",
            &span,
            vec![("runs", list(runs))],
        )))
    }

    /// The Run of the contract's run `name` in `at`: a literal with its
    /// kind as the inline form, and a Link's destination.
    fn run(&mut self, at: &Obj<'m, 'i>, name: &'m str, reading: Reading) -> Result<Value, Refusal> {
        let ir = self.ir;
        let r = ir.obj(name, RUN)?;
        let kind = r.req_member("kind")?;
        if !matches!(kind, "Plain" | "Emphasis" | "Strong" | "Code" | "Link") {
            return Err(r.unsupported(format!("the run kind {kind}")));
        }
        if reading == Reading::Code && kind != "Plain" {
            return Err(at.invalid(format!(
                "the run `{name}` of kind {kind}: the runs of a Code block are Plain"
            )));
        }
        let value = r.req_text("text")?;
        if value.is_empty() {
            return Err(r.invalid("an empty text"));
        }
        // A code block's text is verbatim code (D72), and so is a Code run's
        // in prose, and data is a value (D97): no markup format reads them
        // there, so their characters are text, escaped as any text.
        if reading == Reading::Prose && kind != "Code" {
            literal(&r, "the text", value)?;
        }
        let href = r.text("href")?.unwrap_or_default();
        let span = r.span();
        let mut values = vec![("form", member("Literal")), ("literal", text(value))];
        if kind != "Plain" {
            values.push(("inline", member(kind)));
        }
        match (kind, href.is_empty()) {
            ("Link", true) => return Err(r.invalid("a Link without an href")),
            ("Link", false) => {
                let field = if external_link(href) {
                    "external"
                } else if local_link(href) {
                    "href"
                } else if local_file(href) {
                    // A file beside the site's documents, which the build
                    // ships (D108).
                    if !shipped(self.ir, href)? {
                        return Err(r.invalid(unshipped(href)));
                    }
                    "href"
                } else {
                    return Err(r.invalid(format!(
                        "the href `{href}`: a link goes to a document of the site or an anchor of \
                         the page, named from the site's root directory, \
                         ^(([A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+[.]html)?(#[A-Za-z0-9_.-]*)?$, or a \
                         file the build ships beside them (rule localPageLink), or to an \
                         external address, an absolute http or https URL (rule externalLink)"
                    )));
                };
                let address = self.plain(&span, href);
                let destination = self.add("Destination", &span, vec![(field, address)]);
                values.push(("destination", destination));
            }
            (_, false) => {
                return Err(r.invalid(format!(
                    "the href `{href}` on a run of kind {kind}: only a Link has an href"
                )));
            }
            (_, true) => {}
        }
        Ok(self.add("Run", &span, values))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_repeated_id_takes_its_count() {
        let mut ids = Ids::default();
        assert_eq!(ids.take("title"), "title");
        assert_eq!(ids.take("intro"), "intro");
        assert_eq!(ids.take("title"), "title-2");
        assert_eq!(ids.take("title"), "title-3");
    }

    #[test]
    fn a_document_path_is_safe_segments_joined_by_slashes() {
        for ok in ["index", "guides/getting-started", "a_b/c-d/E9"] {
            assert!(document_path(ok), "{ok}");
        }
        for bad in [
            "",
            "/a",
            "a/",
            "a//b",
            "a.b",
            "guides/start.md",
            "a b",
            "..",
            "a/./b",
            "é",
        ] {
            assert!(!document_path(bad), "{bad}");
        }
    }

    #[test]
    fn an_instance_name_loses_its_package() {
        assert_eq!(base("docs::guide"), "guide");
        assert_eq!(base("guide"), "guide");
    }
}
