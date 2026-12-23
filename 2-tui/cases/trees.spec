systems 2

/// The screens that hold the terminal's output (records/terminal-design.md §6). Each tree is
/// written by hand, as the resolver gives it later. This file holds the parts they are made of.
package entaxis-ui-terminal-cases;
use ui, entaxis-ui-terminal;

fn box(
    at: List<String>,
    id: String,
    kind: ui::InstanceKind,
    children: List<ui::Instance>,
) -> ui::Instance {
    ui::Instance {path: append(at, id), id: id, kind: kind, children: children}
}

fn leaf(at: List<String>, id: String, kind: ui::InstanceKind, text: String) -> ui::Instance {
    ui::Instance {
        path: append(at, id),
        id: id,
        kind: kind,
        content: [ui::ResolvedRun {node: id, text: text}],
    }
}

fn badge(at: List<String>, id: String, text: String, tone: String) -> ui::Instance {
    ui::Instance {
        path: append(at, id),
        id: id,
        kind: ui::InstanceKind.Text,
        content: [ui::ResolvedRun {node: id, text: text}],
        tone: tone,
    }
}

fn button(
    at: List<String>,
    id: String,
    control: ui::Control,
    text: String,
    actions: List<ui::ResolvedAction>,
) -> ui::Instance {
    ui::Instance {
        path: append(at, id),
        id: id,
        kind: ui::InstanceKind.Text,
        role: ui::Role.Button,
        control: control,
        content: [ui::ResolvedRun {node: id, text: text}],
        actions: actions,
    }
}

fn press(action: String, stroke: String?, arguments: Map<String, Any>) -> ui::ResolvedAction {
    ui::ResolvedAction {action: action, stroke: stroke, arguments: arguments}
}
