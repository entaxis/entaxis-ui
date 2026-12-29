systems 2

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
    jsx_components_from([
        {
            name: "Code",
            qualified: "entaxis-ui-kit/Code",
            args: {id: "String", filename: "String", language: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    label: "{filename}",
                    role: "code",
                    variant: "{language}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Markdown",
            qualified: "entaxis-ui-kit/Markdown",
            args: {id: "String", document: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "markdown",
                    value: "{document}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Heading",
            qualified: "entaxis-ui-kit/Heading",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "heading",
                    variant: "kit-heading",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Subheading",
            qualified: "entaxis-ui-kit/Subheading",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "subheading",
                    variant: "kit-subheading",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Paragraph",
            qualified: "entaxis-ui-kit/Paragraph",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "paragraph",
                    variant: "kit-paragraph",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Badge",
            qualified: "entaxis-ui-kit/Badge",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "paragraph",
                    variant: "kit-badge",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "TextLink",
            qualified: "entaxis-ui-kit/TextLink",
            args: {id: "String", href: "String", children: "html"},
            template: [{
                Link: {
                    id: "{id}",
                    href: "{href}",
                    variant: "kit-text-link",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "LinkButton",
            qualified: "entaxis-ui-kit/LinkButton",
            args: {id: "String", href: "String", children: "html"},
            template: [{
                Link: {
                    id: "{id}",
                    href: "{href}",
                    variant: "kit-link",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "InfoCard",
            qualified: "entaxis-ui-kit/InfoCard",
            args: {
                id: "String",
                title_id: "String",
                text_id: "String",
                title: "String",
                children: "html",
            },
            template: [{
                Column: {
                    id: "{id}",
                    role: "group",
                    variant: "kit-card",
                    children: [
                        {Subheading: {id: "{title_id}", children: ["{title}"]}},
                        {Paragraph: {id: "{text_id}", children: ["{children}"]}},
                    ],
                },
            }],
        },
        {
            name: "Form",
            qualified: "entaxis-ui-kit/Form",
            args: {id: "String", label: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "group",
                    control: "Form",
                    variant: "kit-form",
                    label: "{label}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "TextField",
            qualified: "entaxis-ui-kit/TextField",
            args: {id: "String", label: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "field",
                    control: "TextField",
                    variant: "kit-field",
                    label: "{label}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Checkbox",
            qualified: "entaxis-ui-kit/Checkbox",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "checkbox",
                    control: "Checkbox",
                    variant: "kit-checkbox",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "SubmitButton",
            qualified: "entaxis-ui-kit/SubmitButton",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "button",
                    control: "SubmitButton",
                    variant: "kit-submit",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "ActionButton",
            qualified: "entaxis-ui-kit/ActionButton",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "button",
                    control: "ActionButton",
                    variant: "kit-action",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "AccessNotice",
            qualified: "entaxis-ui-kit/AccessNotice",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "status",
                    control: "AccessNotice",
                    variant: "kit-notice",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Dialog",
            qualified: "entaxis-ui-kit/Dialog",
            args: {id: "String", label: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "dialog",
                    control: "Dialog",
                    variant: "kit-dialog",
                    label: "{label}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Choice",
            qualified: "entaxis-ui-kit/Choice",
            args: {id: "String", label: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "choice",
                    control: "Choice",
                    variant: "kit-choice",
                    label: "{label}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Option",
            qualified: "entaxis-ui-kit/Option",
            args: {id: "String", children: "html"},
            template: [{
                Text: {
                    id: "{id}",
                    role: "option",
                    control: "Option",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Stack",
            qualified: "entaxis-ui-kit/Stack",
            args: {id: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "group",
                    variant: "kit-stack",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Inline",
            qualified: "entaxis-ui-kit/Inline",
            args: {id: "String", children: "html"},
            template: [{
                Row: {
                    id: "{id}",
                    role: "group",
                    variant: "kit-inline",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Tiles",
            qualified: "entaxis-ui-kit/Tiles",
            args: {id: "String", children: "html"},
            template: [{
                Grid: {
                    id: "{id}",
                    role: "group",
                    variant: "kit-tiles",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Card",
            qualified: "entaxis-ui-kit/Card",
            args: {id: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "group",
                    variant: "kit-card",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Tabs",
            qualified: "entaxis-ui-kit/Tabs",
            args: {id: "String", label: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "group",
                    control: "Tabs",
                    variant: "kit-tabs",
                    label: "{label}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Tab",
            qualified: "entaxis-ui-kit/Tab",
            args: {id: "String", label: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "group",
                    control: "Tab",
                    variant: "kit-tab",
                    label: "{label}",
                    children: ["{children}"],
                },
            }],
        },
        {
            name: "Access",
            qualified: "entaxis-ui-kit/Access",
            args: {id: "String", allowed: "Bool", denied: "String", children: "html"},
            template: [{
                if: "allowed",
                then: [{
                    Column: {
                        id: "{id}",
                        role: "group",
                        variant: "kit-access",
                        children: ["{children}"],
                    },
                }],
                else: [{
                    AccessNotice: {id: "{id}", children: ["{denied}"]},
                }],
            }],
        },
        {
            name: "Collection",
            qualified: "entaxis-ui-kit/Collection",
            args: {id: "String", label: "String", children: "html"},
            template: [{
                Column: {
                    id: "{id}",
                    role: "collection",
                    control: "Collection",
                    variant: "kit-collection",
                    label: "{label}",
                    children: ["{children}"],
                },
            }],
        },
    ])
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
