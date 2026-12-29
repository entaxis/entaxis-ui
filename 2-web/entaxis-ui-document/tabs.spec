systems 2

part entaxis-ui-document;

/// Exercise a pair and its refusal cases through the document target.
fn tab_shapes() -> Bool {
    let text = {kind: "Text", id: "copy", text: "Hello"};
    let panel = {
        kind: "Column",
        role: "group",
        id: "first",
        control: "Tab",
        label: "One",
        children: [text],
    };
    let other = merge(panel, {id: "second", label: "Two", children: [put(text, "id", "other")]});
    let pair = {
        kind: "Column",
        role: "group",
        id: "pair",
        control: "Tabs",
        label: "Example",
        children: [panel, other],
    };
    document_supported(pair) && count(split(DocumentNode(pair), " checked"), |s| s != "") == 2
        && !document_supported(panel)
        && !document_supported(put(pair, "children", [text]))
        && !document_supported(put(pair, "children", []))
        && !document_supported(put(pair, "label", " "))
        && !document_supported(put(pair, "children", [panel, put(other, "label", " One ")]))
}

examples tab_shapes {
    case() => true;
}

/// The text that the component `TabStrip` draws.
fn TabStrip(n: entaxis-ui::PageNode, panels: Bool) -> String {
    "<fieldset"
        + component_attribute("id", n.id)
        + " class=\"kit-tabs\"><legend>"
        + component_escaped(n.label)
        + "</legend>"
        + join_with(
            map(
                range(len(n.children)),
                |i| "<input type=\"radio\""
                    + component_attribute("name", n.id)
                    + component_attribute("id", n.children[i].id)
                    + component_flag("checked", i == 0)
                    + "><label"
                    + component_attribute("for", n.children[i].id)
                    + ">"
                    + component_escaped(n.children[i].label)
                    + "</label>"
                    + (if panels {
                        "<div class=\"kit-panel\">"
                            + join_with(
                                map(default(if(type_of(n.children) == "list" && i >= len(n.children), null, n.children[i]).children, []), |child| DocumentNode(child)),
                                "",
                            )
                            + "</div>"
                    } else {
                        ""
                    }),
            ),
            "",
        )
        + "</fieldset>"
}
