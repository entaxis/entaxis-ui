/// Starter components for checked pages. The application supplies stable, page-local IDs.
package entaxis-ui-kit;
use entaxis-ui-jsx, entaxis-ui-author, entaxis-ui-engine;

/// Opaque sRGB colors and lengths in logical pixels. Start with kit_theme() or kit_dark_theme().
struct KitTheme {
    background: List<Int>,
    surface: List<Int>,
    ink: List<Int>,
    accent: List<Int>,
    on_accent: List<Int>,
    space: Int,
    radius: Int,
}

/// Supply these declarations alongside the application's own components to jsx_project.
fn kit_components() -> List<entaxis-ui-author::JsxDeclaration> {
    map(
        [
            "Heading",
            "Subheading",
            "Paragraph",
            "Badge",
            "TextLink",
            "LinkButton",
            "InfoCard",
            "Code",
        ],
        |name| decl("component:entaxis-ui-kit/" + name),
    )
}

/// Light canvas and white cards.
fn kit_theme() -> KitTheme {
    {
        background: [245, 250, 249],
        surface: [255, 255, 255],
        ink: [11, 31, 42],
        accent: [0, 95, 83],
        on_accent: [255, 255, 255],
        space: 16,
        radius: 14,
    }
}

/// Dark canvas with a lighter accent for links.
fn kit_dark_theme() -> KitTheme {
    {
        background: [11, 26, 35],
        surface: [21, 40, 52],
        ink: [230, 237, 243],
        accent: [104, 229, 206],
        on_accent: [11, 26, 35],
        space: 16,
        radius: 14,
    }
}

/// Reject dynamic values that cannot be represented as unsigned decimal integers.
fn kit_unsigned(v: Int, maximum: Int) -> Bool {
    type_of(v) == "number" && matches_regex(str(v), "^[0-9]{1,3}$") && v <= maximum
}

/// Resolve the existing engine tokens and check all five foreground/background pairs in the kit.
fn kit_palette(t: KitTheme) -> entaxis-ui-engine::UiPalette {
    let colors = ["background", "surface", "ink", "accent", "on_accent"];
    let valid = type_of(t) == "map" && sorted(keys(t)) == sorted(colors + ["space", "radius"])
        && kit_unsigned(t.space, 64)
        && kit_unsigned(t.radius, 64)
        && all(
            colors,
            |name| type_of(t[name]) == "list" && len(t[name]) == 3
                && all(t[name], |c| kit_unsigned(c, 255)),
        );
    if !valid {
        {code: "UI203", tokens: {}}
    } else {
        let p = eui_palette(
            {
                platform: {
                    space: {kind: "spacing", value: t.space},
                    radius: {kind: "radius", value: t.radius},
                },
                modes: {
                    kit: from_entries(
                        map(colors, |name| {key: name, value: {kind: "color", rgb: t[name]}}),
                    ),
                },
            },
            "kit",
            false,
        );
        let pairs = [
            ["ink", "background"],
            ["ink", "surface"],
            ["accent", "background"],
            ["accent", "surface"],
            ["on_accent", "accent"],
        ];
        if p.code != "" {
            p
        } else if all(pairs, |pair| eui_contrast(p, pair[0], pair[1], true).code == "") {
            p
        } else {
            {code: "UI206", tokens: {}}
        }
    }
}

/// A named code listing. Syntax colors belong to the renderer.
component Code(id: String, filename: String, language: String, source: String) {
    <Text id={id} label={filename} role="code" variant={language}>{source}</Text>
}

/// The page title.
component Heading(id: String, text: String) {
    <Text id={id} role="heading" variant="kit-heading">{text}</Text>
}

/// A section heading.
component Subheading(id: String, text: String) {
    <Text id={id} role="subheading" variant="kit-subheading">{text}</Text>
}

/// Body text.
component Paragraph(id: String, text: String) {
    <Text id={id} role="paragraph" variant="kit-paragraph">{text}</Text>
}

/// A short, visible label.
component Badge(id: String, text: String) {
    <Text id={id} role="paragraph" variant="kit-badge">{text}</Text>
}

/// A local page or fragment link.
component TextLink(id: String, href: String, text: String) {
    <Link id={id} href={href} variant="kit-text-link">{text}</Link>
}

/// Prominent navigation retains its link semantics.
component LinkButton(id: String, href: String, text: String) {
    <Link id={id} href={href} variant="kit-link">{text}</Link>
}

/// Give each title and paragraph its own ID so it can also be a link target.
component InfoCard(id: String, title_id: String, text_id: String, title: String, text: String) {
    <Column id={id} role="group" variant="kit-card">
      <Subheading id={title_id} text={title} />
      <Paragraph id={text_id} text={text} />
    </Column>
}
