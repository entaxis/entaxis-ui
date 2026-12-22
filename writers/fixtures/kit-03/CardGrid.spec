spec 0.3

package ui::kit;

use ui;

// A labelled collection of cards in columns, as many as the width holds and one on a narrow screen; each child is one entry in reading order.
Component kitCardGrid {
    symbol: "CardGrid";
    parameters: [kitCardGrid_p_id, kitCardGrid_p_label];
    slots: [kitCardGrid_s_children];
    body: kitCardGrid_n0;
}

Parameter kitCardGrid_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitCardGrid_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitCardGrid_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitCardGrid_n0 {
    form: ui::BodyForm.Element;
    element: kitCardGrid_n0_el;
}

Element kitCardGrid_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitCardGrid_n0_id;
    appearance: kitCardGrid_n0_app;
    semantics: kitCardGrid_n0_sem;
    children: [kitCardGrid_n1];
}

Binding kitCardGrid_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitCardGrid_n0_app {
    variant: kitCardGrid_n0_variant;
}

TextRuns kitCardGrid_n0_variant {
    runs: [kitCardGrid_n0_variant_r0];
}

Run kitCardGrid_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-card-grid";
}

Semantics kitCardGrid_n0_sem {
    role: ui::Role.Collection;
    control: ui::Control.Collection;
    label: kitCardGrid_n0_label;
}

TextRuns kitCardGrid_n0_label {
    runs: [kitCardGrid_n0_label_r0];
}

Run kitCardGrid_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitCardGrid_n0_label_r0_v;
}

Binding kitCardGrid_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitCardGrid_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitCardGrid_n1_slot;
}

SlotRef kitCardGrid_n1_slot {
    name: "children";
}
