spec 0.3

package ui::kit;

use ui;

// The foot of a Panel, ruled off, its first part at the start of the row and the last at its end.
Component kitPanelFooter {
    symbol: "PanelFooter";
    parameters: [kitPanelFooter_p_id];
    slots: [kitPanelFooter_s_children];
    body: kitPanelFooter_n0;
}

Parameter kitPanelFooter_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPanelFooter_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPanelFooter_n0 {
    form: ui::BodyForm.Element;
    element: kitPanelFooter_n0_el;
}

Element kitPanelFooter_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitPanelFooter_n0_id;
    appearance: kitPanelFooter_n0_app;
    semantics: kitPanelFooter_n0_sem;
    children: [kitPanelFooter_n1];
}

Binding kitPanelFooter_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPanelFooter_n0_app {
    variant: kitPanelFooter_n0_variant;
}

TextRuns kitPanelFooter_n0_variant {
    runs: [kitPanelFooter_n0_variant_r0];
}

Run kitPanelFooter_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-panel-footer";
}

Semantics kitPanelFooter_n0_sem {
    role: ui::Role.Group;
}

Body kitPanelFooter_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPanelFooter_n1_slot;
}

SlotRef kitPanelFooter_n1_slot {
    name: "children";
}
