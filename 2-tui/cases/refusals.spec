systems 2

/// What a terminal does not show, each refused by name (records/terminal-design.md §3).
package entaxis-ui-terminal-cases;
use ui, entaxis-ui-terminal;

fn holding(child: ui::Instance) -> ui::Instance {
    box([], "screen", ui::InstanceKind.Column, [child])
}

fn refusedKind(kind: ui::InstanceKind) -> List<String> {
    unshown(holding(box(["screen"], "x", kind, [])))
}

fn refusedControl(control: ui::Control) -> List<String> {
    unshown(holding(button(["screen"], "x", control, "X", [])))
}

fn refusedRun(run: ui::ResolvedRun) -> List<String> {
    unshown(
        holding(
            ui::Instance {path: ["screen", "x"], id: "x", kind: ui::InstanceKind.Text, content: [run]},
        ),
    )
}

/// A picture and a graph beside a text.
fn gallery() -> ui::Instance {
    box(
        [],
        "screen",
        ui::InstanceKind.Column,
        [
            leaf(["screen"], "title", ui::InstanceKind.Text, "The guests"),
            box(["screen"], "photo", ui::InstanceKind.Image, []),
            box(
                ["screen"],
                "more",
                ui::InstanceKind.Group,
                [box(["screen", "more"], "days", ui::InstanceKind.Graph, [])],
            ),
        ],
    )
}

system Refusals {
    scenario kinds-without-a-form-in-cells {
        step expect {
            refusedKind(ui::InstanceKind.Image) == ["ui-inexpressible: Image at screen/x"];
            refusedKind(ui::InstanceKind.Ring) == ["ui-inexpressible: Ring at screen/x"];
            refusedKind(ui::InstanceKind.RingPart) == ["ui-inexpressible: RingPart at screen/x"];
            refusedKind(ui::InstanceKind.Strip) == ["ui-inexpressible: Strip at screen/x"];
            refusedKind(ui::InstanceKind.Graph) == ["ui-inexpressible: Graph at screen/x"];
            refusedKind(ui::InstanceKind.Host) == ["ui-inexpressible: Host at screen/x"];
            refusedKind(ui::InstanceKind.Column) == [];
            refusedKind(ui::InstanceKind.Line) == [];
            refusedKind(ui::InstanceKind.Time) == [];
        };
    }

    scenario what-comes-later {
        step expect {
            refusedKind(ui::InstanceKind.Stack) == ["ui-unsupported: Stack at screen/x"];
            refusedControl(ui::Control.Dialog) == ["ui-unsupported: Dialog at screen/x"];
            refusedControl(ui::Control.Menu) == ["ui-unsupported: Menu at screen/x"];
            refusedControl(ui::Control.CodeEditor) == ["ui-unsupported: CodeEditor at screen/x"];
            refusedControl(ui::Control.OptionalField)
                == ["ui-unsupported: OptionalField at screen/x"];
            refusedControl(ui::Control.ListField) == ["ui-unsupported: ListField at screen/x"];
            refusedControl(ui::Control.MapField) == ["ui-unsupported: MapField at screen/x"];
            refusedControl(ui::Control.Filtered) == ["ui-unsupported: Filtered at screen/x"];
            refusedControl(ui::Control.Filter) == ["ui-unsupported: Filter at screen/x"];
            refusedControl(ui::Control.FilterCount) == ["ui-unsupported: FilterCount at screen/x"];
            refusedControl(ui::Control.CopyButton) == ["ui-unsupported: CopyButton at screen/x"];
            refusedControl(ui::Control.ActionButton) == [];
            unshown(
                holding(
                    button(
                        ["screen"],
                        "x",
                        ui::Control.TextField,
                        "X",
                        [ui::ResolvedAction {event: ui::UiEvent.Change, action: "seek"}],
                    ),
                ),
            ) == ["ui-unsupported: a Change event at screen/x"];
        };
    }

    scenario one-region-scrolls {
        step expect {
            unshown(
                box(
                    [],
                    "screen",
                    ui::InstanceKind.Column,
                    [
                        box(["screen"], "a", ui::InstanceKind.Scroll, []),
                        box(["screen"], "b", ui::InstanceKind.Scroll, []),
                    ],
                ),
            ) == ["ui-unsupported: a second Scroll at screen/b"];
        };
    }

    scenario links {
        step expect {
            refusedRun(ui::ResolvedRun {node: "x", text: "Orders", href: "/orders"})
                == ["ui-out-of-scope: a link to a page at screen/x"];
            refusedRun(ui::ResolvedRun {node: "x", text: "Help", external: "https://example.org"})
                == [];
        };
    }

    scenario a-screen-names-what-it-cannot-show {
        step expect {
            rowsOf(shownOf(gallery(), unshown(gallery())), 60)
                == ["ui-inexpressible: Image at screen/photo", "ui-inexpressible: Graph at screen/more/days"];
        };
    }
}
