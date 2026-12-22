spec 0.3

package ui::kit;

use ui;

// The head of a Panel or a card, its title first and the rest, such as a status or actions, at the end of the row.
Component kitPanelHeader {
    symbol: "PanelHeader";
    parameters: [kitPanelHeader_p_id];
    slots: [kitPanelHeader_s_children];
    body: kitPanelHeader_n0;
}

Parameter kitPanelHeader_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPanelHeader_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPanelHeader_n0 {
    form: ui::BodyForm.Element;
    element: kitPanelHeader_n0_el;
}

Element kitPanelHeader_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitPanelHeader_n0_id;
    appearance: kitPanelHeader_n0_app;
    semantics: kitPanelHeader_n0_sem;
    children: [kitPanelHeader_n1];
}

Binding kitPanelHeader_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPanelHeader_n0_app {
    variant: kitPanelHeader_n0_variant;
}

TextRuns kitPanelHeader_n0_variant {
    runs: [kitPanelHeader_n0_variant_r0];
}

Run kitPanelHeader_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-panel-header";
}

Semantics kitPanelHeader_n0_sem {
    role: ui::Role.Group;
}

Body kitPanelHeader_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPanelHeader_n1_slot;
}

SlotRef kitPanelHeader_n1_slot {
    name: "children";
}
