spec 0.3

package ui::kit;

use ui;

// One fact of a Toolbar or a Panel, its Label above its value.
Component kitStatTile {
    symbol: "StatTile";
    parameters: [kitStatTile_p_id];
    slots: [kitStatTile_s_children];
    body: kitStatTile_n0;
}

Parameter kitStatTile_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitStatTile_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitStatTile_n0 {
    form: ui::BodyForm.Element;
    element: kitStatTile_n0_el;
}

Element kitStatTile_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitStatTile_n0_id;
    appearance: kitStatTile_n0_app;
    semantics: kitStatTile_n0_sem;
    children: [kitStatTile_n1];
}

Binding kitStatTile_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitStatTile_n0_app {
    variant: kitStatTile_n0_variant;
}

TextRuns kitStatTile_n0_variant {
    runs: [kitStatTile_n0_variant_r0];
}

Run kitStatTile_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-stat";
}

Semantics kitStatTile_n0_sem {
    role: ui::Role.Group;
}

Body kitStatTile_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitStatTile_n1_slot;
}

SlotRef kitStatTile_n1_slot {
    name: "children";
}
