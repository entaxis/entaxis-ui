spec 0.3

package ui::kit;

use ui;

// Panels in as many columns of at least the card measure as the width holds, sharing it equally, one column on a narrow screen.
Component kitPanelGrid {
    symbol: "PanelGrid";
    parameters: [kitPanelGrid_p_id];
    slots: [kitPanelGrid_s_children];
    body: kitPanelGrid_n0;
}

Parameter kitPanelGrid_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPanelGrid_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPanelGrid_n0 {
    form: ui::BodyForm.Element;
    element: kitPanelGrid_n0_el;
}

Element kitPanelGrid_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitPanelGrid_n0_id;
    appearance: kitPanelGrid_n0_app;
    semantics: kitPanelGrid_n0_sem;
    children: [kitPanelGrid_n1];
}

Binding kitPanelGrid_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPanelGrid_n0_app {
    variant: kitPanelGrid_n0_variant;
}

TextRuns kitPanelGrid_n0_variant {
    runs: [kitPanelGrid_n0_variant_r0];
}

Run kitPanelGrid_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-grid";
}

Semantics kitPanelGrid_n0_sem {
    role: ui::Role.Group;
}

Body kitPanelGrid_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPanelGrid_n1_slot;
}

SlotRef kitPanelGrid_n1_slot {
    name: "children";
}
