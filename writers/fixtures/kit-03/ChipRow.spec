spec 0.3

package ui::kit;

use ui;

// A labelled collection of chips, such as names or badges, that wrap in a row; each child is one entry in reading order.
Component kitChipRow {
    symbol: "ChipRow";
    parameters: [kitChipRow_p_id, kitChipRow_p_label];
    slots: [kitChipRow_s_children];
    body: kitChipRow_n0;
}

Parameter kitChipRow_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitChipRow_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitChipRow_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitChipRow_n0 {
    form: ui::BodyForm.Element;
    element: kitChipRow_n0_el;
}

Element kitChipRow_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitChipRow_n0_id;
    appearance: kitChipRow_n0_app;
    semantics: kitChipRow_n0_sem;
    children: [kitChipRow_n1];
}

Binding kitChipRow_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitChipRow_n0_app {
    variant: kitChipRow_n0_variant;
}

TextRuns kitChipRow_n0_variant {
    runs: [kitChipRow_n0_variant_r0];
}

Run kitChipRow_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-chips";
}

Semantics kitChipRow_n0_sem {
    role: ui::Role.Collection;
    control: ui::Control.Collection;
    label: kitChipRow_n0_label;
}

TextRuns kitChipRow_n0_label {
    runs: [kitChipRow_n0_label_r0];
}

Run kitChipRow_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitChipRow_n0_label_r0_v;
}

Binding kitChipRow_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitChipRow_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitChipRow_n1_slot;
}

SlotRef kitChipRow_n1_slot {
    name: "children";
}
