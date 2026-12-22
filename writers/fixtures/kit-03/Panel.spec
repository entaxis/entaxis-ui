spec 0.3

package ui::kit;

use ui;

// A titled panel on the surface, its PanelHeader first and its content below.
Component kitPanel {
    symbol: "Panel";
    parameters: [kitPanel_p_id];
    slots: [kitPanel_s_children];
    body: kitPanel_n0;
}

Parameter kitPanel_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPanel_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPanel_n0 {
    form: ui::BodyForm.Element;
    element: kitPanel_n0_el;
}

Element kitPanel_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitPanel_n0_id;
    appearance: kitPanel_n0_app;
    semantics: kitPanel_n0_sem;
    children: [kitPanel_n1];
}

Binding kitPanel_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPanel_n0_app {
    variant: kitPanel_n0_variant;
}

TextRuns kitPanel_n0_variant {
    runs: [kitPanel_n0_variant_r0];
}

Run kitPanel_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-panel";
}

Semantics kitPanel_n0_sem {
    role: ui::Role.Group;
}

Body kitPanel_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPanel_n1_slot;
}

SlotRef kitPanel_n1_slot {
    name: "children";
}
