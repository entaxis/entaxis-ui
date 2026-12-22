spec 0.3

package ui::kit;

use ui;

// Two parts side by side, the first twice as wide as the second, below one another on a narrow page.
Component kitSplit {
    symbol: "Split";
    parameters: [kitSplit_p_id];
    slots: [kitSplit_s_children];
    body: kitSplit_n0;
}

Parameter kitSplit_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitSplit_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitSplit_n0 {
    form: ui::BodyForm.Element;
    element: kitSplit_n0_el;
}

Element kitSplit_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitSplit_n0_id;
    appearance: kitSplit_n0_app;
    semantics: kitSplit_n0_sem;
    children: [kitSplit_n1];
}

Binding kitSplit_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitSplit_n0_app {
    variant: kitSplit_n0_variant;
}

TextRuns kitSplit_n0_variant {
    runs: [kitSplit_n0_variant_r0];
}

Run kitSplit_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-split";
}

Semantics kitSplit_n0_sem {
    role: ui::Role.Group;
}

Body kitSplit_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitSplit_n1_slot;
}

SlotRef kitSplit_n1_slot {
    name: "children";
}
