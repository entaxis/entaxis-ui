spec 0.3

package ui::kit;

use ui;

// A vertical stack of checked children in reading order.
Component kitStack {
    symbol: "Stack";
    parameters: [kitStack_p_id];
    slots: [kitStack_s_children];
    body: kitStack_n0;
}

Parameter kitStack_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitStack_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitStack_n0 {
    form: ui::BodyForm.Element;
    element: kitStack_n0_el;
}

Element kitStack_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitStack_n0_id;
    appearance: kitStack_n0_app;
    semantics: kitStack_n0_sem;
    children: [kitStack_n1];
}

Binding kitStack_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitStack_n0_app {
    variant: kitStack_n0_variant;
}

TextRuns kitStack_n0_variant {
    runs: [kitStack_n0_variant_r0];
}

Run kitStack_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-stack";
}

Semantics kitStack_n0_sem {
    role: ui::Role.Group;
}

Body kitStack_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitStack_n1_slot;
}

SlotRef kitStack_n1_slot {
    name: "children";
}
