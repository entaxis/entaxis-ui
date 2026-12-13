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

/// Check that field descriptions, choice labels and messages stay text after rendering.
fn form_escaping() -> Bool {
    let choice = {
        kind: "Text",
        id: "offers",
        role: "checkbox",
        style: "kit-checkbox",
        text: "A & B",
    };
    let field = {
        kind: "Text",
        id: "name",
        role: "field",
        style: "kit-field",
        label: "Display name",
        text: "Start <here>.",
    };
    let notice = {
        kind: "Text",
        id: "status",
        role: "status",
        style: "kit-notice",
        text: "<guest>",
    };
    valid_form_controls([choice, field, notice])
        && FormControl(choice)
            == "<label class=\"kit-checkbox\" for=\"offers\"><input id=\"offers\" \
                type=\"checkbox\" disabled>A &amp; B</label>"
        && FormControl(field)
            == "<div class=\"kit-field\"><label for=\"name\">Display name</label><input \
                id=\"name\" type=\"text\" aria-describedby=\"name-hint\" required disabled><p \
                id=\"name-hint\">Start &lt;here&gt;.</p></div>"
        && FormControl(notice)
            == "<p id=\"status\" role=\"status\" class=\"kit-notice\">&lt;guest&gt;</p>"
}

examples form_escaping {
    case() => true;
}

/// The page can tune fields and actions together. Their tap targets stay at least 44 px tall.
fn form_control_height(height: Int) -> String {
    "\n.kit-field input,.kit-submit,.kit-action{min-block-size:" + str(max(44, min(64, height)))
        + "px}\n"
}

/// Form controls use the page palette and stay inside their container on narrow screens.
fn form_styles() -> String {
    "\n.kit-form,.kit-field,.kit-submit,.kit-action,.kit-checkbox,.kit-field \
        input{box-sizing:border-box;min-inline-size:0;max-inline-size:100%;font:inherit;color:i\
        nherit;overflow-wrap:anywhere}\n.kit-form{display:flex;flex-direction:column;align-item\
        s:flex-start;inline-size:min(100%,32rem);gap:var(--kit-space);padding:var(--kit-space);\
        border-radius:var(--kit-radius);background:var(--kit-surface)}\n.kit-field{display:grid\
        ;gap:.45rem;inline-size:100%}\n.kit-field \
        label,.kit-submit,.kit-action{font-weight:600}\n.kit-field \
        p,.kit-notice{margin:0}\n.kit-field \
        input,.kit-submit,.kit-action{min-block-size:44px;padding:.65rem .95rem;border:1px solid \
        var(--kit-accent);border-radius:var(--kit-radius);background:var(--kit-surface)}\n.kit-\
        field \
        input{inline-size:100%;font-size:max(1rem,16px)}\n.kit-submit,.kit-action{min-inline-si\
        ze:44px;cursor:pointer}\n.kit-submit{background:var(--kit-accent);color:var(--kit-on-ac\
        cent)}\n.kit-action{color:var(--kit-accent)}\n.kit-checkbox{display:inline-flex;align-i\
        tems:center;gap:.65rem;min-block-size:44px}\n.kit-checkbox \
        input{flex:none;inline-size:1.35rem;block-size:1.35rem;margin:0;accent-color:var(--kit-\
        accent)}\n.kit-field \
        input:disabled,.kit-submit:disabled,.kit-action:disabled,.kit-checkbox \
        input:disabled{cursor:not-allowed;opacity:.72}\n.kit-field \
        input:focus-visible,.kit-submit:focus-visible,.kit-action:focus-visible,.kit-checkbox \
        input:focus-visible{outline:3px solid var(--kit-accent);outline-offset:3px}\n"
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
