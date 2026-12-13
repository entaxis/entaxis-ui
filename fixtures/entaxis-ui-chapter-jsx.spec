/// Host JSX for the typed chapter link. Only the structured template crosses this boundary.
package entaxis-ui-chapter-jsx;
use entaxis-ui-jsx, entaxis-ui, entaxis-ui-engine;

/// Only these public chapter fields can appear in the portable binding plan.
struct ChapterCard {
    id: String,
    number: String,
    title: String,
    lead: String,
    minutes: String,
}

/// The three permitted host element shapes before lowering. Every element has exactly one tag.
struct ChapterJsxElement {
    Link: ChapterJsxLink?,
    Column: ChapterJsxColumn?,
    Text: ChapterJsxText?,
}

/// Links bind to an application route and public fields.
struct ChapterJsxLink {
    id: String,
    label: String,
    route: String,
    argument: String,
    children: List<ChapterJsxElement>,
}

/// A column can group other columns and text.
struct ChapterJsxColumn {
    id: String,
    width: String?,
    gap: String?,
    padding: String?,
    children: List<ChapterJsxElement>,
}

/// A single run bound by the host template.
struct ChapterJsxText {
    id: String,
    variant: String,
    children: List<String>,
}

/// A bounded walk validates every element before constructing a definition. Placeholder values of
/// Text leaves stay inside those leaves.
struct ChapterJsxWalk {
    frontier: List<ChapterJsxElement>,
    nodes: List<ChapterJsxElement>,
    valid: Bool,
}

/// Match whole host placeholders against the fields of the typed input. No expression is evaluated
/// during lowering, and literal text resembling a binding does not match.
fn eui_jsx_chapter_fields() -> Map<String, String> {
    let input = decl("type:entaxis-ui-chapter-jsx/ChapterCard").record;
    let names = filter(keys(input), |k| input[k] == "string");
    from_entries(map(names, |k| {key: "{c." + k + "}", value: "c." + k}))
}

/// A host node has exactly one tag. Its payload is an attribute map with ordered children.
fn eui_jsx_chapter_tag(node: ChapterJsxElement) -> String {
    if type_of(node) != "map" || len(keys(node)) != 1 {
        ""
    } else {
        let k = keys(node)[0];
        if contains(["Link", "Column", "Text"], k) && type_of(node[k]) == "map" { k } else { "" }
    }
}

/// Check attributes before reading any child reference. The enclosing application supplies the
/// route registry. The existing profile checks the route name and supported layout tokens.
fn eui_jsx_chapter_supported(node: ChapterJsxElement, fields: Map<String, String>) -> Bool {
    let k = eui_jsx_chapter_tag(node);
    if k == "" {
        false
    } else {
        let n = node[k];
        let attributes = {
            Link: ["route", "argument", "label"],
            Column: ["width", "gap", "padding"],
            Text: ["variant"],
        };
        type_of(default(n.id, null)) == "string" && eui_field(n.id)
            && type_of(default(n.children, null)) == "list"
            && len(n.children) > 0
            && len(n.children) <= 255
            && all(
                entries(n),
                |a| a.key == "children"
                    || type_of(a.value) == "string" && contains(["id"] + attributes[k], a.key),
            )
            && (if k == "Text" {
                len(n.children) == 1 && type_of(n.children[0]) == "string"
                    && has(fields, n.children[0])
                    && has(n, "variant")
            } else if k == "Link" {
                has(n, "route") && has(fields, default(n.label, ""))
                    && has(fields, default(n.argument, ""))
            } else {
                true
            })
    }
}

/// The target profiles share the same 256-node limit as eui_topology.
fn eui_jsx_chapter_level(w: ChapterJsxWalk, fields: Map<String, String>) -> ChapterJsxWalk {
    if !w.valid || len(w.frontier) + len(w.nodes) > 256
        || !all(w.frontier, |n| eui_jsx_chapter_supported(n, fields)) {
        {frontier: [], nodes: [], valid: false}
    } else if len(w.frontier) == 0 {
        w
    } else {
        {
            frontier: flatten(
                map(filter(w.frontier, |n| !has(n, "Text")), |n| n[keys(n)[0]].children),
            ),
            nodes: w.nodes + w.frontier,
            valid: true,
        }
    }
}

/// Convert a checked host element while preserving its child order.
fn eui_jsx_chapter_node(node: ChapterJsxElement,
    fields: Map<String, String>) -> entaxis-ui::UiNode {
    let k = keys(node)[0];
    let n = node[k];
    if k == "Text" {
        {id: n.id, kind: k, role: n.variant, text: fields[n.children[0]]}
    } else {
        let ids = map(n.children, |v| v[keys(v)[0]].id);
        if k == "Link" {
            {
                id: n.id,
                kind: k,
                label: fields[n.label],
                route: n.route,
                argument: fields[n.argument],
                children: ids,
            }
        } else {
            let layout = from_entries(
                filter(entries(n), |a| a.key != "id" && a.key != "children"),
            );
            {id: n.id, kind: k, layout: layout, children: ids}
        }
    }
}

/// Admit one root and sixteen levels. Unknown attributes, controls inside links, dangling
/// expressions and duplicate IDs cannot reach projection on either profile.
fn eui_jsx_lower_chapter(symbol: String,
    template: List<ChapterJsxElement>) -> entaxis-ui::UiDefinition? {
    if type_of(template) != "list" || len(template) != 1 {
        null
    } else {
        let fields = eui_jsx_chapter_fields();
        let walk = fold(
            range(16),
            {frontier: template, nodes: [], valid: true},
            |w, i| eui_jsx_chapter_level(w, fields),
        );
        if !walk.valid || len(walk.frontier) > 0 {
            null
        } else {
            let nodes = map(walk.nodes, |node| eui_jsx_chapter_node(node, fields));
            let d = {schema: "entaxis:ui/1", symbol: symbol, root: nodes[0].id, nodes: nodes};
            if all(["web-static/1", "headless/1"], |p| len(eui_compile(d, p).findings) == 0) {
                d
            } else {
                null
            }
        }
    }
}

/// This component uses the host parser and type checker. Its tree supplies both targets.
fn eui_jsx_chapter_definition() -> entaxis-ui::UiDefinition? {
    let source = decl("component:entaxis-ui-chapter-jsx/ChapterLink");
    eui_jsx_lower_chapter(source.name, source.template)
}

/// The route registry resolves the chapter ID on each target.
component ChapterLink(c: ChapterCard) {
    <Link id="open" route="chapter" argument={c.id} label={c.title}>
      <Column id="body" width="fill" gap="space.sm" padding="space.lg">
        <Text id="number" variant="label">{c.number}</Text>
        <Text id="title" variant="title">{c.title}</Text>
        <Text id="lead" variant="body">{c.lead}</Text>
        <Text id="minutes" variant="secondary">{c.minutes}</Text>
      </Column>
    </Link>
}
