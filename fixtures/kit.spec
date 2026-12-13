/// Starter components in a consumer package.
package entaxis-ui-kit-tests;
use entaxis-ui-jsx, entaxis-ui-author, entaxis-ui-kit, entaxis-ui-kit-web;

/// Check reading order, explicit identities and bound values.
fn kit_handbook() -> Bool {
    let v = jsx_project(
        kit_components() + [decl("component:entaxis-ui-kit-tests/Handbook")],
        "Handbook",
        {topic: "A & {B}"},
        {layouts: [], hosts: [], includes: {}},
    );
    let nodes = v.root.children;
    v.code == ""
        && pluck(nodes, "style") == [
            "kit-badge",
            "kit-heading",
            "kit-card",
            "kit-card",
            "kit-text-link",
            "kit-link",
        ]
        && nodes[1].role == "heading"
        && nodes[1].text == "A & {B}"
        && pluck(nodes[2].children, "id") == ["lesson-title", "lesson-text"]
        && nodes[2].children[1].text == nodes[1].text
        && nodes[3].children[0].id == "extra-title"
        && nodes[3].children[0].role == "subheading"
        && nodes[4].href == "#title"
        && nodes[5].href == "index.html"
}

examples kit_handbook {
    case() => true;
}

/// Instances obey page identity and link rules even when the data comes from a dynamic snapshot.
fn kit_invalid() -> Bool {
    let c = kit_components();
    let target = {layouts: [], hosts: [], includes: {}};
    let card = {id: "row", title_id: "same", text_id: "same", title: "Title", text: "Body"};
    let link = {id: "jump", href: "javascript:alert(1)", text: "Jump"};
    jsx_project(c, "InfoCard", card, target).code == "UI001"
        && jsx_project(c, "LinkButton", link, target).code == "UI001"
}

examples kit_invalid {
    case() => true;
}

/// Exercise both presets and one local change without altering the source theme.
fn kit_styles() -> Bool {
    let day = kit_css(kit_theme());
    let night = kit_css(kit_dark_theme());
    let custom = kit_css(put(put(kit_theme(), "accent", [13, 77, 145]), "radius", 0));
    day.code == "" && night.code == "" && custom.code == ""
        && contains(day.css, "--kit-accent:rgb(0,95,83);")
        && contains(night.css, "--kit-ink:rgb(230,237,243);")
        && contains(custom.css, "--kit-accent:rgb(13,77,145);")
        && contains(custom.css, "--kit-radius:0px")
        && contains(custom.css, "--kit-space:16px")
        && contains(custom.css, ".kit-link:focus-visible")
        && !contains(custom.css, "<")
        && !contains(custom.css, "$")
}

examples kit_styles {
    case() => true;
}

/// A dynamic override that escapes the typed authoring context must still fail closed.
fn kit_rejections() -> Bool {
    let t = kit_theme();
    let bad = [
        put(t, "radius", -1),
        put(t, "space", 65),
        put(t, "space", 0.5),
        put(t, "radius", "1px}</style>"),
        put(t, "accent", [0, 0, "0);color:red"]),
        put(t, "background", [1, 2]),
        put(t, "surface", [256, 1, 2]),
        put(t, "accent", [0, -1, 0]),
        put(t, "other", 2),
    ];
    all(bad, |theme| kit_css(theme) == {code: "UI203", css: ""})
        && all(
            [
                put(t, "accent", t.surface),
                put(t, "ink", t.background),
                put(t, "on_accent", t.accent),
            ],
            |theme| kit_css(theme) == {code: "UI206", css: ""},
        )
}

examples kit_rejections {
    case() => true;
}

/// An application composes the kit with local data.
component Handbook(topic: String) {
    <Column id="handbook" role="main">
      <Badge id="status" text="New" />
      <Heading id="title" text={topic} />
      <InfoCard id="lesson" title_id="lesson-title" text_id="lesson-text" title="Basics" text={topic} />
      <InfoCard id="extra" title_id="extra-title" text_id="extra-text" title="More" text="Further reading" />
      <TextLink id="back" href="#title" text="Back to top" />
      <LinkButton id="next" href="index.html" text="Start over" />
    </Column>
}
