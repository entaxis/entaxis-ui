spec 0.3

package ui::kit;

use ui;

// Related actions or labels wrap together on compact screens.
Component kitInline {
    symbol: "Inline";
    parameters: [kitInline_p_id];
    slots: [kitInline_s_children];
    body: kitInline_n0;
}

Parameter kitInline_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitInline_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitInline_n0 {
    form: ui::BodyForm.Element;
    element: kitInline_n0_el;
}

Element kitInline_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitInline_n0_id;
    appearance: kitInline_n0_app;
    semantics: kitInline_n0_sem;
    children: [kitInline_n1];
}

Binding kitInline_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitInline_n0_app {
    variant: kitInline_n0_variant;
}

TextRuns kitInline_n0_variant {
    runs: [kitInline_n0_variant_r0];
}

Run kitInline_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-inline";
}

Semantics kitInline_n0_sem {
    role: ui::Role.Group;
}

Body kitInline_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitInline_n1_slot;
}

SlotRef kitInline_n1_slot {
    name: "children";
}
