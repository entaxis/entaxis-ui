part entaxis-ui-site;

/// Each code panel displays literal, escaped text from a checked declaration.
struct CodeToken {
    style: String,
    text: String,
}

/// Color only the copy of the source printed for readers. Projection uses the parsed template.
fn site_tokens(s: String) -> List<CodeToken> {
    let parts = regex_find_all(
        s,
        "\"[^\"]*\"|[{][a-zA-Z0-9._]+[}]|</?[A-Za-z]+|[a-zA-Z0-9_-]+|[^a-zA-Z0-9_<{\"]+|[<{\"]",
    );
    map(
        parts,
        |p| {
            style: if startswith(p[0], "<") {
                "tag"
            } else if startswith(p[0], "\"") {
                "literal"
            } else if startswith(p[0], "{") && len(p[0]) > 1 {
                "binding"
            } else if p[0] == "component" {
                "keyword"
            } else {
                ""
            },
            text: p[0],
        },
    )
}

examples site_tokens {
    case(
        "<Text>Hello</Text>",
    ) => [
             {style: "tag", text: "<Text"},
             {style: "", text: ">"},
             {style: "", text: "Hello"},
             {style: "tag", text: "</Text"},
             {style: "", text: ">"},
         ];
}

/// The binding shown in the guide.
fn binding_example() -> String {
    "jsx_project(\n    [decl(\"component:entaxis-ui-samples/Welcome\")],\n    \"Welcome\",\
        \n    {name: \"world\"},\n    {layouts: [], hosts: [], includes: {}},\n)"
}

/// Render a page node recursively in document order.
component Descendants(n: entaxis-ui::PageNode, samples: List<Sample>, source: String) {
    <Each of={default(n.children, [])} as="child">
      <WebNode n={child} samples={samples} source={source} />
    </Each>
}

/// Text roles select semantic elements. The page model cannot inject tag names or raw HTML.
component Wording(n: entaxis-ui::PageNode) {
    let role = default(n.role, "paragraph");
    let skin = default(n.style, null);
    <If test={let.role == "heading"}>
      <h1 id={n.id}>
        <If test={n.id == "headline" && contains(n.text,". ")}>
          {split(n.text, ". ")[0] + "."}
          <br />
          <em>{slice(n.text, len(split(n.text, ". ")[0]) + 2, len(n.text))}</em>
          <Else>{n.text}</Else>
        </If>
      </h1>
    </If>
    <If test={let.role == "title"}>
      <h3 id={n.id} class={let.skin}>{n.text}</h3>
    </If>
    <If test={let.role == "subheading"}>
      <h2 id={n.id} class={let.skin}>{n.text}</h2>
    </If>
    <If test={let.role == "code"}>
      <pre id={n.id}>
        <code>{n.text}</code>
      </pre>
    </If>
    <If test={let.role == "paragraph"}>
      <p id={n.id} class={let.skin}>{n.text}</p>
    </If>
}

/// Host controls and assets are explicit capabilities of this website.
component SiteHost(n: entaxis-ui::PageNode, samples: List<Sample>, source: String) {
    <If test={n.slot == "layers"}>
      <figure id={n.id}>
        <img src="layers.svg" width="650" height="490" alt="JSX source becomes a checked page tree, then HTML or native controls." />
      </figure>
    </If>
    <If test={n.slot == "playground"}>
      <Playground samples={samples} />
    </If>
    <If test={n.slot == "listing"}>
      <pre class="code source-listing">
        <code>{source}</code>
      </pre>
    </If>
    <If test={n.slot == "example"}>
      <CodeView source={samples[0].source} />
    </If>
    <If test={n.slot == "binding"}>
      <pre class="code">
        <code>{binding_example()}</code>
      </pre>
    </If>
}

/// A web rendering of the checked portable document.
component WebNode(n: entaxis-ui::PageNode, samples: List<Sample>, source: String) {
    let role = default(n.role, "group");
    let skin = default(n.style, null);
    <If test={n.kind == "Text"}>
      <Wording n={n} />
    </If>
    <If test={n.kind == "Link"}>
      <a id={n.id} class={let.skin} href={n.href}>
        <If test={let.skin == "brand"}>
          <img src="mark.svg" alt="" width="34" height="34" />
          <If test={len(split(n.text, " ")) == 2}>
            {split(n.text, " ")[0]}
            <span>{split(n.text, " ")[1]}</span>
            <Else>{n.text}</Else>
          </If>
          <Else>{n.text}</Else>
        </If>
      </a>
    </If>
    <If test={n.kind == "Slot"}>
      <SiteHost n={n} samples={samples} source={source} />
    </If>
    <If test={n.kind == "Column" || n.kind == "Row" || n.kind == "Grid"}>
      <If test={let.role == "document"}>
        <Descendants n={n} samples={samples} source={source} />
      </If>
      <If test={let.role == "header"}>
        <header id={n.id} class={let.skin}>
          <Descendants n={n} samples={samples} source={source} />
        </header>
      </If>
      <If test={let.role == "navigation"}>
        <nav id={n.id} aria-label={n.label} class={let.skin}>
          <Descendants n={n} samples={samples} source={source} />
        </nav>
      </If>
      <If test={let.role == "main"}>
        <main id={n.id}>
          <Descendants n={n} samples={samples} source={source} />
        </main>
      </If>
      <If test={let.role == "footer"}>
        <footer id={n.id} class={let.skin}>
          <Descendants n={n} samples={samples} source={source} />
        </footer>
      </If>
      <If test={let.role == "section"}>
        <section id={n.id} class={let.skin}>
          <Descendants n={n} samples={samples} source={source} />
        </section>
      </If>
      <If test={let.role == "group"}>
        <div id={n.id} class={let.skin}>
          <Descendants n={n} samples={samples} source={source} />
        </div>
      </If>
    </If>
}

/// The three pages share one offline document shell.
component SiteDocument(title: String, root: entaxis-ui::PageNode, samples: List<Sample>,
    source: String) {
    <doctype />
    {"\n"}
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="description" content="Build a checked view in Entaxis JSX and render it as a static website or native Linux page." />
        <title>{title}</title>
        <link rel="icon" type="image/svg+xml" href="mark.svg" />
        <link rel="stylesheet" href="site.css" />
      </head>
      <body>
        <WebNode n={root} samples={samples} source={source} />
      </body>
    </html>
}
