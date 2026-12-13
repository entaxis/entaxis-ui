part entaxis-ui-document;

/// Reserve the form styles for their corresponding roles. Code styles are language names.
fn form_control(n: entaxis-ui::PageNode) -> Bool {
    default(n.role, "") != "code" && contains(
        ["kit-form", "kit-field", "kit-checkbox", "kit-submit", "kit-action", "kit-notice"],
        default(n.style, ""),
    )
}

/// A label or description must resolve to one element. HTML does not support nested forms.
fn valid_form_controls(nodes: List<entaxis-ui::PageNode>) -> Bool {
    let ids = pluck(nodes, "id");
    all(
        filter(nodes, |n| form_control(n)),
        |n| {
            let style = n.style;
            let role = default(n.role, "");
            let kids = default(n.children, []);
            let label = trim(default(n.label, "")) != "";
            if !matches_regex(n.id, "^[a-zA-Z0-9_-]+$") {
                false
            } else if style == "kit-form" {
                n.kind == "Column" && role == "group" && label && len(kids) > 0
                    && count(
                        page_walk(n).nodes,
                        |c| c.kind == "Column" && default(c.style, "") == "kit-form",
                    )
                        == 1
            } else if n.kind != "Text" || len(kids) > 0 || trim(default(n.text, "")) == "" {
                false
            } else if style == "kit-field" {
                role == "field" && label && !contains(ids, n.id + "-hint")
            } else if style == "kit-checkbox" {
                role == "checkbox"
            } else if style == "kit-notice" {
                role == "status"
            } else {
                role == "button"
            }
        },
    )
}

examples valid_form_controls {
    case(
        [
            {
                kind: "Column",
                id: "editor",
                role: "group",
                style: "kit-form",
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
                style: "kit-form",
                label: " ",
                children: [{kind: "Text", id: "sample", text: "Edit"}],
            },
        ],
    ) => false;
    case([{kind: "Text", id: "save", role: "button", style: "kit-submit", text: "Save"}]) => true;
    case([{kind: "Text", id: "save", role: "field", style: "kit-submit", text: "Save"}]) => false;
    case([{kind: "Text", id: "save", role: "button", style: "kit-submit", text: " "}]) => false;
    case([{kind: "Text", id: "mail", role: "field", style: "kit-field", text: "Work"}]) => false;
    case(
        [
            {
                kind: "Text",
                id: "mail",
                role: "field",
                style: "kit-field",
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
                style: "kit-form",
                label: "Edit",
                children: [
                    {
                        kind: "Column",
                        id: "inner",
                        role: "group",
                        style: "kit-form",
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
    <If test={n.style == "kit-form"}>
      <form id={n.id} aria-label={n.label} class="Column kit-form">
        <Each of={default(n.children, [])} as="child">
          <DocumentNode n={child} />
        </Each>
      </form>
    </If>
    <If test={n.style == "kit-field"}>
      <div class="kit-field">
        <label for={n.id}>{n.label}</label>
        <input id={n.id} type="text" aria-describedby={n.id + "-hint"} required="true" disabled="true" />
        <p id={n.id + "-hint"}>{n.text}</p>
      </div>
    </If>
    <If test={n.style == "kit-checkbox"}>
      <label class="kit-checkbox" for={n.id}>
        <input id={n.id} type="checkbox" disabled="true" />
        {n.text}
      </label>
    </If>
    <If test={n.style == "kit-submit"}>
      <button id={n.id} type="submit" class="kit-submit" disabled="true">{n.text}</button>
    </If>
    <If test={n.style == "kit-action"}>
      <button id={n.id} type="button" class="kit-action" disabled="true">{n.text}</button>
    </If>
    <If test={n.style == "kit-notice"}>
      <p id={n.id} role="status" class="kit-notice">{n.text}</p>
    </If>
}
