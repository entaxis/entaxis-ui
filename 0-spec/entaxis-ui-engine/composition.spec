systems 2

part entaxis-ui-engine;

/// A translator can reorder these segments, retaining literal whitespace and punctuation.
struct UiPhrase {
    literal: String?,
    name: String?,
    kind: String?,
}

/// A failed translation cannot contribute part of a name.
struct UiMessage {
    code: String,
    text: String,
}

/// Qualify a component expansion at the caller's site before composing the surrounding definition.
/// The caller supplies property aliases. Omitted aliases refer to the current snapshot or row.
/// Literal runs are never interpreted as fields. The final eui_compile checks all expansions.
fn eui_call(d: entaxis-ui::UiDefinition, site: String,
    aliases: Map<String, String>) -> entaxis-ui::UiDefinition {
    let prefix = site + ".";
    let fields = flatten(map(d.nodes, |node| eui_dependencies(node)));
    let invalid = len(eui_check(d, eui_profile("headless/1"))) > 0
        || any(keys(aliases), |k| !contains(fields, k))
        || !eui_field(site);
    {
        schema: d.schema,
        symbol: d.symbol,
        root: prefix + d.root,
        nodes: if invalid {
            []
        } else {
            map(
                d.nodes,
                |node| merge(
                    merge(
                        node,
                        {
                            id: prefix + node.id,
                            children: map(default(node.children, []), |id| prefix + id),
                        },
                    ),
                    from_entries(
                        map(
                            filter(
                                entries(node),
                                |entry| contains(
                                    ["label", "text", "argument", "enabled", "test", "key"],
                                    entry.key,
                                )
                                    || entry.key == "source" && node.kind == "Repeat",
                            ),
                            |entry| {
                                key: entry.key,
                                value: default(aliases[entry.value], entry.value),
                            },
                        ),
                    ),
                ),
            )
        },
    }
}

/// Resolve named arguments without substituting recursively into user data.
fn eui_message(parts: List<UiPhrase>, words: Map<String, String>,
    counts: Map<String, Int>) -> UiMessage {
    let valid = all(
        parts,
        |part| if part.literal != null {
            part.name == null && part.kind == null
        } else {
            eui_field(default(part.name, ""))
                && (part.kind == "text" && has(words, part.name) && !has(counts, part.name)
                    || part.kind == "integer" && has(counts, part.name) && !has(words, part.name))
        },
    );
    if !valid || len(parts) > 256 {
        {code: "UI004", text: ""}
    } else {
        let value = join_with(
            map(
                parts,
                |part| if part.literal != null {
                    replace(replace(part.literal, "\r\n", "\n"), "\r", "\n")
                } else if part.kind == "integer" {
                    str(counts[part.name])
                } else {
                    words[part.name]
                },
            ),
            "",
        );
        if len(value) > 16384 { {code: "UI005", text: ""} } else { {code: "", text: value} }
    }
}
