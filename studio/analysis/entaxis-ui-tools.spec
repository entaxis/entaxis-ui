/// Source navigation and revision-checked binding edits over typed constructor functions.
package entaxis-ui-tools;
use entaxis-ui, entaxis-ui-engine;

/// Relevant fields of one token reported by the host. Offsets are bytes.
struct Token {
    class: String,
    text: String,
    line: Int,
    col: Int,
    start: Int,
    end: Int,
    depth: Int,
    close: Int?,
}

/// Portable IDs are qualified by the definition, never by a machine path.
struct SourceEntry {
    component: String,
    node: String,
    span: entaxis-ui-engine::UiSpan,
    dependencies: List<String>,
}

/// A binding replacement always changes the definition and every repeated instance of it.
struct Edit {
    baseRevision: String,
    component: String,
    node: String,
    property: String,
    binding: String,
}

/// Compact semantic change, independent of formatting.
struct Change {
    component: String,
    node: String,
    property: String,
    before: String,
    after: String,
    scope: String,
}

/// The caller applies this preview only after checking the whole candidate package.
struct Preview {
    code: String,
    changes: List<Change>,
    source: String,
    revision: String,
}

/// Both the interface and the editor use the same declaration.
fn eui_components() -> List<entaxis-ui::UiDefinition> {
    [eui_chapter_definition(), eui_borrow_definition()]
}

/// Identify the function's opening brace by name and depth, never by source line.
fn eui_body_tokens(source: String, symbol: String) -> List<Token> {
    let name = {
        ChapterLink: "eui_chapter_definition",
        BorrowControl: "eui_borrow_definition",
    }[symbol];
    let tokens = spec_tokens(source);
    if name == null || has(tokens, "error") {
        []
    } else {
        let starts = filter(
            range(len(tokens)),
            |i| i > 0 && tokens[i].depth == 0 && tokens[i].text == name
                && tokens[i - 1].text == "fn",
        );
        if len(starts) != 1 {
            []
        } else {
            let from = tokens[starts[0]].end;
            let block = find(tokens, |t| t.depth == 0 && t.start >= from && t.text == "{");
            filter(tokens, |t| t.start > block.start && t.start < block.close)
        }
    }
}

/// Find matching property values in a flat record at a given brace depth.
fn eui_property_tokens(ts: List<Token>, property: String, depth: Int) -> List<Token> {
    map(
        filter(
            range(len(ts)),
            |i| i >= 2 && ts[i].class == "string" && ts[i].depth == depth && ts[i - 1].text == ":"
                && ts[i - 2].text == property
                && ts[i - 2].class == "ident"
                && i + 1 < len(ts)
                && contains([",", "}"], ts[i + 1].text),
        ),
        |i| ts[i],
    )
}

/// A node can have only one definition site. Nested layout properties are excluded.
fn eui_record_tokens(body: List<Token>, node: String) -> List<Token> {
    let ids = filter(eui_property_tokens(body, "id", 4), |t| t.text == node);
    if len(ids) != 1 {
        []
    } else {
        let block = find(
            body,
            |t| t.depth == 3 && t.text == "{" && t.start < ids[0].start && t.close > ids[0].end,
        );
        if block == null {
            []
        } else {
            filter(body, |t| t.start >= block.start && t.start <= block.close)
        }
    }
}

/// Produce stable source links for diagnostics and observation records.
fn eui_source_map(d: entaxis-ui::UiDefinition, source: String) -> List<SourceEntry> {
    let body = eui_body_tokens(source, d.symbol);
    let records = map(d.nodes, |n| {node: n, tokens: eui_record_tokens(body, n.id)});
    map(
        filter(records, |r| len(r.tokens) > 0),
        |r| {
            component: d.symbol,
            node: r.node.id,
            dependencies: eui_dependencies(r.node),
            span: {
                line: first(r.tokens).line,
                column: first(r.tokens).col,
                start: first(r.tokens).start,
                end: last(r.tokens).end,
            },
        },
    )
}

/// Enrich only the matching node of the matching component.
fn eui_locate(f: entaxis-ui-engine::UiFinding,
    index: List<SourceEntry>) -> entaxis-ui-engine::UiFinding {
    let r = find(index, |e| e.component == f.component && e.node == f.path);
    if r == null { f } else { merge(f, {span: r.span}) }
}

/// Only the existing string bindings of the public record are editable in this version.
fn eui_editable(e: Edit) -> Bool {
    if e.component == "ChapterLink" {
        if e.node == "open" && e.property == "label" || e.node == "title" && e.property == "text" {
            e.binding == "c.title"
        } else {
            e.property == "text" && contains(
                ["c.title", "c.number", "c.lead", "c.minutes"],
                e.binding,
            )
        }
    } else {
        e.component == "BorrowControl"
            && (e.property == "label" && e.binding == "messages.borrow"
                || e.property == "text" && e.binding == "offer.publicMessage")
    }
}

/// Replace the one literal and preserve every other byte, including comments and metadata.
fn eui_splice(source: String, token: Token, value: String) -> String {
    let bytes = octets_bytes(octets(source, "utf8"));
    let patch = octets_bytes(octets(to_json(value), "utf8"));
    octets_text(
        bytes_octets(slice(bytes, 0, token.start) + patch + slice(bytes, token.end, len(bytes))),
        "utf8",
    )
}

/// Stale or ambiguous source cannot yield a patch. Recheck the new definition and its syntax.
fn eui_preview(source: String, e: Edit) -> Preview {
    let unchanged = {code: "", source: source, changes: [], revision: sha256(source)};
    let d = find(eui_components(), |c| c.symbol == e.component);
    if d == null || unchanged.revision != e.baseRevision {
        merge(unchanged, {code: "UI501"})
    } else {
        let record = eui_record_tokens(eui_body_tokens(source, e.component), e.node);
        let tokens = eui_property_tokens(record, e.property, 4);
        let node = eui_node(d, e.node);
        if len(tokens) != 1 || node == null || node[e.property] != tokens[0].text {
            merge(unchanged, {code: "UI501"})
        } else if !eui_editable(e) {
            merge(unchanged, {code: "UI004"})
        } else if tokens[0].text == e.binding {
            unchanged
        } else {
            eui_patch(unchanged, d, e, tokens[0])
        }
    }
}

/// A checked structural change is separate from applying it to disk.
fn eui_patch(original: Preview, d: entaxis-ui::UiDefinition, e: Edit, t: Token) -> Preview {
    let next = eui_splice(original.source, t, e.binding);
    let nodes = map(d.nodes, |n| if n.id == e.node { put(n, e.property, e.binding) } else { n });
    let checked = eui_compile(merge(d, {nodes: nodes}), "headless/1");
    if has(spec_lower(next), "error") || len(checked.findings) != 0 {
        merge(original, {code: "UI501"})
    } else {
        {
            code: "",
            source: next,
            revision: sha256(next),
            changes: [
                {
                    component: e.component,
                    node: e.node,
                    property: e.property,
                    before: t.text,
                    after: e.binding,
                    scope: "definition and all keyed instances",
                },
            ],
        }
    }
}

/// Inspect the active world. The editor uses these source bytes as its revision.
fn eui_inspect() -> List<SourceEntry> {
    let source = spec_source("entaxis-ui").text;
    flatten(map(eui_components(), |d| eui_source_map(d, source)))
}

/// D01. Reformatting changes byte positions but preserves the checked constructor expression.
fn eui_format_probe() -> List<Bool> {
    let src = spec_source("entaxis-ui").text;
    let moved = "/// Shift the source map.\n" + src;
    let a = eui_source_map(eui_chapter_definition(), src);
    let b = eui_source_map(eui_chapter_definition(), moved);
    let before = find(spec_lower(src).functions, |f| f.name == "eui_chapter_definition");
    let after = find(spec_lower(moved).functions, |f| f.name == "eui_chapter_definition");
    [
        len(a) == 6,
        len(b) == 6,
        b[0].span.line == a[0].span.line + 1,
        sha256(before.expr) == sha256(after.expr),
    ]
}

examples eui_format_probe {
    case() => [true, true, true, true];
}

/// A string embedded in an expression is not an editable field literal.
fn eui_complex_edit() -> String {
    let source = replace(
        spec_source("entaxis-ui").text,
        "label: \"c.title\"",
        "label: \"c.title\" + \".suffix\"",
    );
    eui_preview(
        source,
        {
            baseRevision: sha256(source),
            component: "ChapterLink",
            node: "open",
            property: "label",
            binding: "c.lead",
        },
    ).code
}

examples eui_complex_edit {
    case() => "UI501";
}

/// Edits after multibyte comments still address the intended literal.
fn eui_edit_probe(node: String, binding: String, stale: Bool) -> List<String> {
    let src = "/// Grüße\n" + spec_source("entaxis-ui").text;
    let revision = if stale { "old" } else { sha256(src) };
    let p = eui_preview(
        src,
        {
            baseRevision: revision,
            component: "ChapterLink",
            node: node,
            property: if node == "open" { "label" } else { "text" },
            binding: binding,
        },
    );
    [
        p.code,
        str(len(p.changes)),
        str(p.source == src),
        str(contains(p.source, "role: \"body\", text: \"c.minutes\"")),
    ]
}

examples eui_edit_probe {
    case("open", "c.title", false) => ["", "0", "true", "false"];
    case("open", "c.lead", false) => ["UI004", "0", "true", "false"];
    case("lead", "c.minutes", false) => ["", "1", "false", "true"];
    case("lead", "c.minutes", true) => ["UI501", "0", "true", "false"];
    case("lead", "private.name", false) => ["UI004", "0", "true", "false"];
}

/// Versioned sources and reviewed evidence. Local run data stays outside these sets.
file-set sources {
    paths: [
        "spec/",
        "fixtures/",
        "examples/",
        "targets/",
        "records/",
        "*.md",
        "*.yml",
        "entaxis.world.yaml",
        ".gitignore",
    ];
}
