spec 0.3

package ui::kit;

use ui;

// A themed surface for any combination of checked elements.
Component kitCard {
    symbol: "Card";
    parameters: [kitCard_p_id];
    slots: [kitCard_s_children];
    body: kitCard_n0;
}

Parameter kitCard_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitCard_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitCard_n0 {
    form: ui::BodyForm.Element;
    element: kitCard_n0_el;
}

Element kitCard_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitCard_n0_id;
    appearance: kitCard_n0_app;
    semantics: kitCard_n0_sem;
    children: [kitCard_n1];
}

Binding kitCard_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitCard_n0_app {
    variant: kitCard_n0_variant;
}

TextRuns kitCard_n0_variant {
    runs: [kitCard_n0_variant_r0];
}

Run kitCard_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-card";
}

Semantics kitCard_n0_sem {
    role: ui::Role.Group;
}

Body kitCard_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitCard_n1_slot;
}

SlotRef kitCard_n1_slot {
    name: "children";
}
