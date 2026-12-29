systems 2

part entaxis-ui;

/// Behavior belongs to the portable tree. A theme can only change its presentation.
enum UiControl { Form, TextField, Checkbox, SubmitButton, ActionButton, AccessNotice, Tabs, Tab,
    Dialog, Collection, Choice, Option }

/// Each capability is declared on one kind of primitive, even in an unselected JSX branch.
fn control_kind(control: String, kind: String) -> Bool {
    if kind == "Column" {
        contains(["Form", "Tabs", "Tab", "Dialog", "Collection", "Choice"], control)
    } else {
        kind == "Text" && contains(
            ["TextField", "Checkbox", "SubmitButton", "ActionButton", "AccessNotice", "Option"],
            control,
        )
    }
}

/// Check names and content before any target can install a handler.
fn control_shape(n: PageNode) -> Bool {
    let c = n.control;
    let role = default(n.role, "");
    let label = trim(default(n.label, "")) != "";
    let kids = default(n.children, []);
    let roles = {
        Form: "group",
        Tabs: "group",
        Tab: "group",
        Collection: "collection",
        Dialog: "dialog",
        Choice: "choice",
        Option: "option",
        TextField: "field",
        Checkbox: "checkbox",
        SubmitButton: "button",
        ActionButton: "button",
        AccessNotice: "status",
    };
    control_kind(c, n.kind) && role == roles[c] && matches_regex(n.id, "^[a-zA-Z0-9_-]+$")
        && (if n.kind == "Text" {
            len(kids) == 0 && trim(default(n.text, "")) != "" && (c != "TextField" || label)
        } else {
            label && (len(kids) > 0 || c == "Collection")
                && (c != "Form" && c != "Dialog"
                    || count(page_walk(n).nodes, |v| default(v.control, "") == c) == 1)
        })
}

/// A tab or option cannot be detached, appear in another list, or share its accessible name.
fn control_group(nodes: List<PageNode>, group: String, item: String) -> Bool {
    let sets = filter(nodes, |n| n.control == group);
    let members = filter(nodes, |n| n.control == item);
    let children = flatten(pluck(sets, "children"));
    len(members) == len(children) && all(children, |n| default(n.control, "") == item)
        && all(
            sets,
            |n| {
                let names = map(
                    n.children,
                    |child| trim(if item == "Tab" { child.label } else { child.text }),
                );
                len(set(names)) == len(names)
            },
        )
}

/// All structural checks run on the expanded, keyed instances. Ordinary page content is unchanged.
fn valid_controls(nodes: List<PageNode>) -> Bool {
    let controls = filter(nodes, |n| has(n, "control"));
    len(controls) == 0
        || all(controls, |n| control_shape(n)) && control_group(controls, "Tabs", "Tab")
            && control_group(controls, "Choice", "Option")
}
