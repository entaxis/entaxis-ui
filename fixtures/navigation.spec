/// Check the finite drawer policy independently from the rendering target.
package navigation-fixtures;
layer world;
use entaxis-ui-surface;

/// Events correspond to layout changes and user actions.
domain navigation;

/// Check a menu label with a preceding expression. A literal cannot depend on that expression.
fn menu_label(op: String, keys: List<String>, args: List<Int>) -> Bool {
    let title = {
        name: "Menu",
        bindings: [],
        terms: [
            {op: "missing", symbol: "", args: [], keys: [], value: null},
            {op: op, symbol: "", args: args, keys: keys, value: "Menu"},
            {op: "control", symbol: "Title", args: [1], keys: ["label"], value: null},
        ],
        root: 2,
    };
    surface_view(title, {controls: ["Title"], bindings: {}})
}

examples menu_label {
    case("literal", [], []) => true;
    case("literal", [], [0]) => false;
    case("literal", ["constructor"], []) => false;
    case("reference", [], []) => false;
    case("unknown", [], []) => false;
}

/// Core supplies every event from PanelEvent. The compiled table is the same one used by the
/// target.
#[domain(navigation)]
system Drawer {
    state {
        mode: entaxis-ui-surface::PanelMode = "closed";
        focus: entaxis-ui-surface::PanelFocus = "keep";
    }

    invariant state.focus != "panel" || state.mode == "opened";
    invariant state.focus != "trigger" || state.mode == "closed";

    operation dispatch(event: entaxis-ui-surface::PanelEvent) {
        let next = panel_transitions()[state.mode][event];
        update {
            mode: next.mode,
            focus: next.focus,
        }
    }

    scenario navigate {
        step dispatch(event: "activate") expect {
            state.mode == "opened" && state.focus == "panel";
        };
        step dispatch(event: "escape") expect {
            state.mode == "closed" && state.focus == "trigger";
        };
        step dispatch(event: "dock") expect { state.mode == "docked" && state.focus == "keep"; };
        step dispatch(event: "compact") expect { state.mode == "closed" && state.focus == "keep"; };
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 6;
        seed: 104729;
    }
}
