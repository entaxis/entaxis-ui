part entaxis-ui-site;

/// Source that a reader can compile in a project containing just this example.
struct GalleryProject {
    name: String,
    source: String,
}

/// Keep the printed usage examples tied to the same calls bound by jsx_project.
fn gallery_examples() -> List<String> {
    let view = site_source(spec_source("entaxis-ui-gallery").text, "Gallery");
    let chunks = split(
        replace(split(view, "\n    </Column>")[0], "\n      </", "\n</"),
        "\n      <",
    );
    map(slice(chunks, 1, len(chunks)), |chunk| "<" + replace(chunk, "\n      ", "\n"))
}

/// The outer tag names the example and its anchor.
fn gallery_name(call: String) -> String {
    let tag = split(call, " ")[0];
    slice(tag, 1, len(tag))
}

/// Bind the same JSX as the displayed call, without access to the site or sibling examples.
fn gallery_projects() -> List<GalleryProject> {
    let header = "/// One example.\npackage app;\nuse entaxis-ui-kit;\n\n";
    let index = "/// Example page.\ncomponent Index() {\n    ";
    map(
        gallery_examples(),
        |call| {
            name: gallery_name(call),
            source: header + index + replace(call, "\n", "\n    ") + "\n}\n",
        },
    )
}

/// A Tab or Option can only be used inside its required parent.
fn gallery_members(call: String) -> List<String> {
    let name = gallery_name(call);
    [name] + default({Tabs: ["Tab"], Choice: ["Option"]}[name], [])
}

/// Both members of each pair are discoverable from the index.
fn gallery_title(call: String) -> String {
    join_with(gallery_members(call), " / ")
}

/// Require coverage of every public declaration when publishing the gallery.
fn gallery_complete() -> Bool {
    let examples = gallery_examples();
    let names = flatten(map(examples, |call| gallery_members(call)));
    sorted(names) == sorted(pluck(kit_components(), "name"))
        && all(
            examples,
            |call| all(gallery_members(call), |name| contains(call, "<" + name + " ")),
        )
}

/// Scope the two real kit stylesheets to the preview. Switch ink and background together so
/// intermediate colors never leave a theme label or a sample link unreadable.
fn gallery_css() -> String {
    let light = kit_css(kit_theme());
    let dark = kit_css(kit_dark_theme());
    if light.code != "" || dark.code != "" {
        ""
    } else {
        ".kit-tools label,.specimen :is(a,label) { transition:none }\n@scope (.specimen) {\n"
            + replace(replace(light.css, ":root", ":scope"), "body {", ":scope {")
            + document_groups()
            + "\ndialog[open] { position:static; margin:0; inline-size:100% }"
            + "\n}\n"
            + "@scope (.showroom:has(#night:checked) .specimen) {\n"
            + replace(replace(dark.css, ":root", ":scope"), "body {", ":scope {")
            + "\n}\n"
    }
}

/// Inside a labeled example the page-level heading sits below the example heading.
component Specimen(n: entaxis-ui::PageNode) {
    <div class="specimen">
      <If test={default(n.role, "") == "heading"}>
        <h3 id={n.id} class={n.style}>{n.text}</h3>
        <Else>
          <If test={default(n.control, "") == "Dialog"}>
            <DocumentDialog n={n} open={true} />
            <Else>
              <DocumentNode n={n} />
            </Else>
          </If>
        </Else>
      </If>
    </div>
}

/// The page tree contains each live component. Only the source and theme controls are web-specific.
component Specimens(n: entaxis-ui::PageNode) {
    let calls = gallery_examples();
    <div id={n.id} class={n.style}>
      <div class="kit-tools">
        <p>{str(len(kit_components())) + " components"}</p>
        <fieldset class="choices">
          <legend>Preview theme</legend>
          <input id="day" type="radio" name="theme" checked="true" />
          <label for="day">Light</label>
          <input id="night" type="radio" name="theme" />
          <label for="night">Dark</label>
        </fieldset>
      </div>
      <details class="kit-jump">
        <summary>Find a component</summary>
        <nav class="kit-index" aria-label="Find a component">
          <Each of={let.calls} as="call">
            <a href={"#demo-" + gallery_name(call)}>{gallery_title(call)}</a>
          </Each>
        </nav>
      </details>
      <Each of={range(len(n.children))} as="i">
        <section class="kit-entry" id={"demo-" + gallery_name(let.calls[i])}>
          <h2>{gallery_title(let.calls[i])}</h2>
          <If test={gallery_name(let.calls[i]) == "Tabs"}>
            <p>Pick a label or use the arrow keys to switch panels. The first tab opens by default.</p>
            <a class="inline" href="playground.html?example=tabs">Edit tabs in the Playground</a>
          </If>
          <If test={gallery_name(let.calls[i]) == "Form"}>
            <p>Fields and actions start disabled. The profile example connects them to a host that checks access.</p>
          </If>
          <If test={gallery_name(let.calls[i]) == "Choice"}>
            <p>The selected value is the option ID. You can rename the label without changing that value. A host enables the selector.</p>
          </If>
          <If test={gallery_name(let.calls[i]) == "Collection"}>
            <p>Each child becomes a list item. The cards share a row when space allows.</p>
          </If>
          <If test={gallery_name(let.calls[i]) == "Dialog"}>
            <p>This preview shows the dialog open. In a static page it starts closed until a host opens it.</p>
          </If>
          <If test={gallery_name(let.calls[i]) == "Access"}>
            <p>The denied message replaces the entire region. Change allowed in the Playground to compare both outcomes. The service still checks every request.</p>
          </If>
          <If test={gallery_name(let.calls[i]) == "Form" || gallery_name(let.calls[i]) == "Access"}>
            <a class="inline" href="playground.html?example=form">Edit the profile in the Playground</a>
          </If>
          <div class="kit-pair">
            <Specimen n={n.children[i]} />
            <CodeBlock id={"use-" + str(i)} filename="website/entaxis-ui-gallery.spec" language="JSX" source={let.calls[i]} />
          </div>
        </section>
      </Each>
    </div>
}
