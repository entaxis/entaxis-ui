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

/// The initial DOM contains no field values, network destinations or enabled actions.
component FormControl(n: entaxis-ui::PageNode) {
    <If test={n.control == "Form"}>
      <form id={n.id} aria-label={n.label} class="Column kit-form">
        <Each of={default(n.children, [])} as="child">
          <DocumentNode n={child} />
        </Each>
      </form>
    </If>
    <If test={n.control == "TextField"}>
      <div class="kit-field">
        <label for={n.id}>{n.label}</label>
        <input id={n.id} type="text" aria-describedby={n.id + "-hint"} required="true" disabled="true" />
        <p id={n.id + "-hint"}>{n.text}</p>
      </div>
    </If>
    <If test={n.control == "Checkbox"}>
      <label class="kit-checkbox" for={n.id}>
        <input id={n.id} type="checkbox" disabled="true" />
        {n.text}
      </label>
    </If>
    <If test={n.control == "SubmitButton"}>
      <button id={n.id} type="submit" class="kit-submit" disabled="true">{n.text}</button>
    </If>
    <If test={n.control == "ActionButton"}>
      <button id={n.id} type="button" class="kit-action" disabled="true">{n.text}</button>
    </If>
    <If test={n.control == "AccessNotice"}>
      <p id={n.id} role="status" class="kit-notice">{n.text}</p>
    </If>
}
