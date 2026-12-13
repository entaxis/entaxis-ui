part entaxis-ui-site;

/// The guide prints the function that binds the playground data.
fn binding_example() -> String {
    let source = spec_source("entaxis-ui-site").text;
    let start = "fn sample_view(";
    start + split(split(source, start)[1], "\n}")[0] + "\n}"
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
      <CodeBlock id={n.id} filename={n.label} language={n.style} source={n.text} />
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
      <div class="source-listing">
        <CodeBlock id={n.id} filename="website/entaxis-ui-landing.spec" language="Entaxis JSX" source={source} />
      </div>
    </If>
    <If test={n.slot == "example"}>
      <CodeBlock id={n.id} filename="website/entaxis-ui-samples.spec" language="Entaxis JSX" source={samples[0].source} />
    </If>
    <If test={n.slot == "binding"}>
      <CodeBlock id={n.id} filename="website/entaxis-ui-site.spec" language="Entaxis" source={binding_example()} />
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
        <If test={let.skin == "showroom"}>
          <Specimens n={n} />
          <Else>
            <div id={n.id} class={let.skin}>
              <Descendants n={n} samples={samples} source={source} />
            </div>
          </Else>
        </If>
      </If>
    </If>
}

/// All four pages share one offline document shell.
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
        <link rel="stylesheet" href="code.css" />
        <If test={contains(pluck(page_walk(root).nodes, "id"), "library")}>
          <link rel="stylesheet" href="components.css" />
        </If>
      </head>
      <body>
        <WebNode n={root} samples={samples} source={source} />
      </body>
    </html>
}
