/// The static HTML target for pages composed from text, links and layout primitives.
package entaxis-ui-document;
use entaxis-ui, entaxis-ui-author, entaxis-ui-kit, entaxis-ui-kit-web, entaxis-ui-code-web, html;

/// A title, portable projection and validated appearance for publication.
struct Document {
    title: String,
    theme: entaxis-ui-kit::KitTheme,
    view: entaxis-ui-author::JsxResult,
}

/// Applications supply their components, theme and public data separately.
fn ui_document(title: String, theme: entaxis-ui-kit::KitTheme,
    components: List<entaxis-ui-author::JsxDeclaration>, entry: String, data: Any) -> Document {
    let source = kit_components() + components;
    let profile = {layouts: [], hosts: [], includes: {}};
    {title: title, theme: theme, view: jsx_project(source, entry, data, profile)}
}

/// A document cannot silently drop a host control or an unrecognised text role.
fn document_supported(root: entaxis-ui::PageNode) -> Bool {
    let nodes = page_walk(root).nodes;
    let ids = pluck(nodes, "id");
    valid_form_controls(nodes) && valid_tabs(nodes)
        && all(
            nodes,
            |n| {
                let role = default(n.role, "group");
                if form_control(n) {
                    true
                } else if n.kind == "Text" {
                    contains(
                        ["heading", "subheading", "title", "paragraph", "code"],
                        default(n.role, "paragraph"),
                    )
                } else if n.kind == "Link" {
                    len(default(n.children, [])) == 0
                        && (n.href == "index.html"
                            || startswith(n.href, "#")
                                && contains(ids, slice(n.href, 1, len(n.href))))
                } else {
                    contains(["Row", "Column", "Grid"], n.kind) && role == "group"
                }
            },
        )
}

/// The same layout rules apply to a published document and a gallery specimen.
fn document_groups() -> String {
    "\n.Column,.Row,.Grid{display:flex;gap:var(--kit-space);align-items:flex-start;max-width:10\
        0%}\n.Column{flex-direction:column}.Row{flex-wrap:wrap}.Grid{display:grid;width:100%;gr\
        id-template-columns:repeat(auto-fit,minmax(min(14rem,100%),1fr))}\n"
}

/// Only validated theme tokens can change this stylesheet.
fn document_layout() -> String {
    code_styles() + tab_styles() + form_styles() + document_groups()
        + "\nmain{max-width:60rem;margin:auto;padding:clamp(1rem,5vw,4rem);overflow-wrap:anywhe\
            re}\n"
}

/// The host printer escapes every bound string in its element or attribute context.
component DocumentNode(n: entaxis-ui::PageNode) {
    let kind = n.kind;
    let skin = default(n.style, null);
    let role = default(n.role, "paragraph");
    <If test={form_control(n)}>
      <FormControl n={n} />
    </If>
    <If test={let.skin == "kit-tabs" && let.kind == "Column"}>
      <TabStrip n={n} panels={true} />
    </If>
    <If test={let.kind == "Text" && !form_control(n)}>
      <If test={let.role == "heading"}>
        <h1 id={n.id} class={let.skin}>{n.text}</h1>
      </If>
      <If test={let.role == "subheading" || let.role == "title"}>
        <h2 id={n.id} class={let.skin}>{n.text}</h2>
      </If>
      <If test={let.role == "code"}>
        <CodeBlock id={n.id} filename={default(n.label, "Source")} language={default(n.style, "Entaxis")} source={n.text} />
      </If>
      <If test={let.role == "paragraph"}>
        <p id={n.id} class={let.skin}>{n.text}</p>
      </If>
    </If>
    <If test={let.kind == "Link"}>
      <a id={n.id} class={let.skin} href={n.href}>{n.text}</a>
    </If>
    <If test={(let.kind == "Column" || let.kind == "Row" || let.kind == "Grid") && let.skin != "kit-tabs" && !form_control(n)}>
      <div id={n.id} class={let.kind + " " + default(n.style, "")}>
        <Each of={default(n.children, [])} as="child">
          <DocumentNode n={child} />
        </Each>
      </div>
    </If>
}

/// Complete static output for the named document.
component DocumentPage(title: String, root: entaxis-ui::PageNode) {
    <doctype />
    {"\n"}
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>{title}</title>
        <link rel="stylesheet" href="theme.css" />
      </head>
      <body>
        <main>
          <DocumentNode n={root} />
        </main>
      </body>
    </html>
}
