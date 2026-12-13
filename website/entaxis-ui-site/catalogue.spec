part entaxis-ui-site;

/// Keep the printed usage examples tied to the same calls bound by jsx_project.
fn gallery_examples() -> List<String> {
    let view = site_source(spec_source("entaxis-ui-gallery").text, "Gallery");
    filter(
        map(split(view, "\n"), |line| trim(line)),
        |line| startswith(line, "<") && !startswith(line, "</") && contains(line, "</"),
    )
}

/// Scope the two real kit stylesheets to the preview so they cannot affect the guide.
fn gallery_css() -> String {
    let light = kit_css(kit_theme());
    let dark = kit_css(kit_dark_theme());
    if light.code != "" || dark.code != "" {
        ""
    } else {
        "@scope (.specimen) {\n" + replace(
            replace(light.css, ":root", ":scope"),
            "body {",
            ":scope {",
        )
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
          <DocumentNode n={n} />
        </Else>
      </If>
    </div>
}

/// The page tree contains each live component. Only the source and theme controls are web-specific.
component Specimens(n: entaxis-ui::PageNode) {
    let calls = gallery_examples();
    <div id={n.id} class={n.style}>
      <div class="kit-tools">
        <p>8 components</p>
        <fieldset class="choices">
          <legend>Preview theme</legend>
          <input id="day" type="radio" name="theme" checked="true" />
          <label for="day">Light</label>
          <input id="night" type="radio" name="theme" />
          <label for="night">Dark</label>
        </fieldset>
      </div>
      <Each of={range(len(n.children))} as="i">
        <section class="kit-entry">
          <h2>{slice(split(let.calls[i], " ")[0], 1, len(split(let.calls[i], " ")[0]))}</h2>
          <div class="kit-pair">
            <Specimen n={n.children[i]} />
            <CodeBlock id={"use-" + str(i)} filename="website/entaxis-ui-gallery.spec" language="JSX" source={let.calls[i]} />
          </div>
        </section>
      </Each>
    </div>
}
