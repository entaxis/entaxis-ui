/// The static HTML target for pages composed from text, links and layout primitives.
package entaxis-ui-document;
use entaxis-ui, entaxis-ui-code-web, html;

/// A document cannot silently drop a host control or an unrecognised text role.
fn document_supported(root: entaxis-ui::PageNode) -> Bool {
    let walk = page_walk(root);
    let nodes = walk.nodes;
    let ids = pluck(nodes, "id");
    len(walk.frontier) == 0 && len(set(ids)) == len(ids) && valid_form_controls(nodes)
        && all(
            nodes,
            |n| {
                let role = default(n.role, "group");
                if has(n, "control") {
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

/// The host printer escapes every bound string in its element or attribute context.
component DocumentNode(n: entaxis-ui::PageNode) {
    let kind = n.kind;
    let skin = default(n.style, null);
    let role = default(n.role, "paragraph");
    let control = default(n.control, "");
    <If test={form_control(n)}>
      <FormControl n={n} />
    </If>
    <If test={let.control == "Dialog"}>
      <DocumentDialog n={n} open={false} />
    </If>
    <If test={let.control == "Choice"}>
      <label for={n.id}>{n.label}</label>
      <select id={n.id} disabled="true" class={let.skin}>
        <Each of={n.children} as="option">
          <option id={option.id} value={option.id}>{option.text}</option>
        </Each>
      </select>
    </If>
    <If test={let.control == "Collection"}>
      <ul id={n.id} aria-label={n.label} class={let.skin}>
        <Each of={n.children} as="child">
          <li>
            <DocumentNode n={child} />
          </li>
        </Each>
      </ul>
    </If>
    <If test={let.control == "Tabs"}>
      <TabStrip n={n} panels={true} />
    </If>
    <If test={let.kind == "Text" && let.control == ""}>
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
    <If test={(let.kind == "Column" || let.kind == "Row" || let.kind == "Grid") && let.control == ""}>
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

/// A gallery can expose the same dialog non-modally. Interactive bindings open it on demand.
component DocumentDialog(n: entaxis-ui::PageNode, open: Bool) {
    <dialog id={n.id} aria-label={n.label} class={n.style} open={open}>
      <Each of={n.children} as="child">
        <DocumentNode n={child} />
      </Each>
    </dialog>
}

/// The platform opens a checked dialog only in response to a bound command.
element dialog {
    extends: "global";
    attributes: {open: "bool"};
}
