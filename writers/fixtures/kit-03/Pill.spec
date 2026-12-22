spec 0.3

package ui::kit;

use ui;

// A short note in an outlined pill, an icon and a text.
Component kitPill {
    symbol: "Pill";
    parameters: [kitPill_p_id];
    slots: [kitPill_s_children];
    body: kitPill_n0;
}

Parameter kitPill_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPill_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPill_n0 {
    form: ui::BodyForm.Element;
    element: kitPill_n0_el;
}

Element kitPill_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitPill_n0_id;
    appearance: kitPill_n0_app;
    semantics: kitPill_n0_sem;
    children: [kitPill_n1];
}

Binding kitPill_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPill_n0_app {
    variant: kitPill_n0_variant;
}

TextRuns kitPill_n0_variant {
    runs: [kitPill_n0_variant_r0];
}

Run kitPill_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-pill";
}

Semantics kitPill_n0_sem {
    role: ui::Role.Group;
}

Body kitPill_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPill_n1_slot;
}

SlotRef kitPill_n1_slot {
    name: "children";
}
