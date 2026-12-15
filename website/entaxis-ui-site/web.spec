part entaxis-ui-site;

/// Library and source belong to Reference. Grid search belongs to Playground.
fn navigation_state(id: String, href: String, page: String) -> String? {
    if id == "reference-link" && contains(["components.html", "source.html"], page) {
        "location"
    } else if id == "demo" && page == "climb.html" {
        "location"
    } else if contains(["read", "reference-link", "demo"], id) && href == page {
        "page"
    } else {
        null
    }
}

/// Render a page node recursively in document order.
component Descendants(n: entaxis-ui::PageNode, page: String) {
    <Each of={default(n.children, [])} as="child">
      <WebNode n={child} page={page} />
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
component SiteHost(n: entaxis-ui::PageNode) {
    <If test={n.slot == "studio"}>
      <a id={n.id} class={default(n.style, null)} href="https://entaxis.github.io/entaxis-ui/try.html" title="Open these docs in UI Studio">{default(n.label, "Try it")}</a>
    </If>
    <If test={n.slot == "installation"}>
      <a id={n.id} class="inline" href="https://github.com/entaxis/entaxis-ui#build-a-page">Installation and downloads</a>
    </If>
    <If test={n.slot == "study"}>
      <a id={n.id} class="inline" href="https://github.com/entaxis/entaxis-ui/blob/main/records/website-study.md">See the measurements</a>
    </If>
    <If test={n.slot == "climb"}>
      <GridSearch />
    </If>
    <If test={n.slot == "layers"}>
      <figure id={n.id}>
        <img src="layers.svg" width="650" height="490" alt="JSX source becomes a checked page tree, then HTML or native controls." />
      </figure>
    </If>
    <If test={n.slot == "listing"}>
      <div class="source-listing">
        <CodeBlock id={n.id} filename="website/entaxis-ui-landing.spec" language="Entaxis JSX" source={spec_source("entaxis-ui-landing").text} />
      </div>
    </If>
    <If test={n.slot == "example"}>
      <CodeBlock id={n.id} filename="hello/index.spec" language="Entaxis JSX" source={spec_source("app").text} />
    </If>
    <If test={n.slot == "theme"}>
      <CodeBlock id={n.id} filename="hello/theme.spec" language="Entaxis" source={spec_source("app-theme").text} />
    </If>
}

/// A web rendering of the checked portable document.
component WebNode(n: entaxis-ui::PageNode, page: String) {
    let role = default(n.role, "group");
    let skin = default(n.style, null);
    let control = has(n, "control");
    <If test={let.control}>
      <DocumentNode n={n} />
    </If>
    <If test={n.kind == "Text" && !let.control}>
      <Wording n={n} />
    </If>
    <If test={n.kind == "Link"}>
      <a id={n.id} class={let.skin} href={n.href} aria-current={navigation_state(n.id,n.href,page)}>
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
      <SiteHost n={n} />
    </If>
    <If test={(n.kind == "Column" || n.kind == "Row" || n.kind == "Grid") && !let.control}>
      <If test={let.role == "document"}>
        <Descendants n={n} page={page} />
      </If>
      <If test={let.role == "header"}>
        <header id={n.id} class={let.skin}>
          <Descendants n={n} page={page} />
        </header>
      </If>
      <If test={let.role == "navigation"}>
        <If test={n.id == "menu"}>
          <details id="menu-toggle">
            <summary aria-controls="menu" aria-label="Menu">
              <span class="menu-icon" aria-hidden="true">
                <span />
              </span>
              <span class="menu-label">Menu</span>
            </summary>
          </details>
        </If>
        <nav id={n.id} aria-label={n.label} class={let.skin}>
          <Descendants n={n} page={page} />
        </nav>
      </If>
      <If test={let.role == "main"}>
        <main id={n.id}>
          <Descendants n={n} page={page} />
        </main>
      </If>
      <If test={let.role == "footer"}>
        <footer id={n.id} class={let.skin}>
          <Descendants n={n} page={page} />
        </footer>
      </If>
      <If test={let.role == "section"}>
        <section id={n.id} class={let.skin}>
          <Descendants n={n} page={page} />
        </section>
      </If>
      <If test={let.role == "group"}>
        <If test={let.skin == "workbench"}>
          <Playground n={n} />
        </If>
        <If test={let.skin == "showroom"}>
          <Specimens n={n} />
        </If>
        <If test={let.skin != "showroom" && let.skin != "workbench"}>
          <div id={n.id} class={let.skin}>
            <Descendants n={n} page={page} />
          </div>
        </If>
      </If>
    </If>
}

/// All pages share one offline document shell.
component SiteDocument(title: String, root: entaxis-ui::PageNode, page: String) {
    let app = if page == "climb.html" { "climb" } else { "playground" };
    <doctype />
    {"\n"}
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="description" content="Build interactive apps in Entaxis JSX. Use UI Studio to explore states, search for better layouts and replay keyboard interactions before you approve a change." />
        <title>{title}</title>
        <link rel="icon" type="image/svg+xml" href="mark.svg" />
        <link rel="stylesheet" href="site.css" />
        <link rel="stylesheet" href="code.css" />
        <If test={page == "components.html" || page == "playground.html"}>
          <link rel="stylesheet" href="controls.css" />
        </If>
        <If test={page == "components.html"}>
          <link rel="stylesheet" href="components.css" />
        </If>
        <If test={page == "playground.html" || page == "climb.html"}>
          <link rel="stylesheet" href={let.app + ".css"} />
          <script src="playground-runtime.js" defer="true" />
          <script src="interpreter.js" defer="true" />
          <script src={let.app + ".js"} defer="true" />
        </If>
      </head>
      <body>
        <WebNode n={root} page={page} />
      </body>
    </html>
}
