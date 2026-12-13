/// Check the finite drawer policy independently from the rendering target.
package navigation-fixtures;
layer world;
use entaxis-ui-surface;

/// Events correspond to layout changes and user actions.
domain navigation;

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
