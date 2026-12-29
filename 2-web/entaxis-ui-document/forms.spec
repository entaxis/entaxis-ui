systems 2

part entaxis-ui-document;

/// Controls with their own native HTML element. A style token never selects behavior.
fn form_control(n: entaxis-ui::PageNode) -> Bool {
    contains(
        ["Form", "TextField", "Checkbox", "SubmitButton", "ActionButton", "AccessNotice"],
        default(n.control, ""),
    )
}

/// A generated hint needs an unambiguous element ID. The shared tree owns form shape.
fn valid_form_controls(nodes: List<entaxis-ui::PageNode>) -> Bool {
    let ids = pluck(nodes, "id");
    valid_controls(nodes) && all(
        nodes,
        |n| default(n.control, "") != "TextField" || !contains(ids, n.id + "-hint"),
    )
}

examples valid_form_controls {
    case(
        [
            {
                kind: "Column",
                id: "editor",
                role: "group",
                control: "Form",
                label: "Edit",
                children: [
                    {kind: "Text", id: "sample", role: "code", style: "kit-form", text: "ok"},
                ],
            },
        ],
    ) => true;
    case(
        [
            {
                kind: "Column",
                id: "editor",
                role: "group",
                control: "Form",
                label: " ",
                children: [{kind: "Text", id: "sample", text: "Edit"}],
            },
        ],
    ) => false;
    case(
        [{kind: "Text", id: "save", role: "button", control: "SubmitButton", text: "Save"}],
    ) => true;
    case(
        [{kind: "Text", id: "save", role: "field", control: "SubmitButton", text: "Save"}],
    ) => false;
    case([{kind: "Text", id: "save", role: "button", control: "SubmitButton", text: " "}]) => false;
    case([{kind: "Text", id: "mail", role: "field", control: "TextField", text: "Work"}]) => false;
    case(
        [
            {
                kind: "Text",
                id: "mail",
                role: "field",
                control: "TextField",
                label: "Email",
                text: "Work",
            },
            {kind: "Text", id: "mail-hint", text: "Ambiguous"},
        ],
    ) => false;
    case(
        [
            {
                kind: "Column",
                id: "outer",
                role: "group",
                control: "Form",
                label: "Edit",
                children: [
                    {
                        kind: "Column",
                        id: "inner",
                        role: "group",
                        control: "Form",
                        label: "Nested",
                        children: [],
                    },
                ],
            },
        ],
    ) => false;
}

/// The text that the component `FormControl` draws.
fn FormControl(n: entaxis-ui::PageNode) -> String {
    (if n.control == "Form" {
            "<form"
                + component_attribute("id", n.id)
                + component_attribute("aria-label", n.label)
                + " class=\"Column kit-form\">"
                + join_with(map(default(n.children, []), |child| DocumentNode(child)), "")
                + "</form>"
        } else {
            ""
        })
        + (if n.control == "TextField" {
            "<div class=\"kit-field\"><label"
                + component_attribute("for", n.id)
                + ">"
                + component_escaped(n.label)
                + "</label><input"
                + component_attribute("id", n.id)
                + " type=\"text\""
                + component_attribute("aria-describedby", n.id + "-hint")
                + " required disabled><p"
                + component_attribute("id", n.id + "-hint")
                + ">"
                + component_escaped(n.text)
                + "</p></div>"
        } else {
            ""
        })
        + (if n.control == "Checkbox" {
            "<label class=\"kit-checkbox\""
                + component_attribute("for", n.id)
                + "><input"
                + component_attribute("id", n.id)
                + " type=\"checkbox\" disabled>"
                + component_escaped(n.text)
                + "</label>"
        } else {
            ""
        })
        + (if n.control == "SubmitButton" {
            "<button"
                + component_attribute("id", n.id)
                + " type=\"submit\" class=\"kit-submit\" disabled>"
                + component_escaped(n.text)
                + "</button>"
        } else {
            ""
        })
        + (if n.control == "ActionButton" {
            "<button"
                + component_attribute("id", n.id)
                + " type=\"button\" class=\"kit-action\" disabled>"
                + component_escaped(n.text)
                + "</button>"
        } else {
            ""
        })
        + (if n.control == "AccessNotice" {
            "<p"
                + component_attribute("id", n.id)
                + " role=\"status\" class=\"kit-notice\">"
                + component_escaped(n.text)
                + "</p>"
        } else {
            ""
        })
}
