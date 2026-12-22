spec 0.3

package ui::kit;

use ui;

// Label and value pairs as the parts of a ring, each an arc as long as its value's share of the sum of the values, which stands in the middle over the label, what the parts are parts of; below it the parts as rows of label and value, which is what an assistive technology reads. Its children are RingSlice components.
Component kitRingChart {
    symbol: "RingChart";
    parameters: [kitRingChart_p_id, kitRingChart_p_label];
    slots: [kitRingChart_s_children];
    body: kitRingChart_n0;
}

Parameter kitRingChart_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRingChart_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitRingChart_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitRingChart_n0 {
    form: ui::BodyForm.Element;
    element: kitRingChart_n0_el;
}

Element kitRingChart_n0_el {
    id: "n0";
    kind: ui::ElementKind.Ring;
    anchor: kitRingChart_n0_id;
    appearance: kitRingChart_n0_app;
    semantics: kitRingChart_n0_sem;
    children: [kitRingChart_n1];
}

Binding kitRingChart_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitRingChart_n0_app {
    variant: kitRingChart_n0_variant;
}

TextRuns kitRingChart_n0_variant {
    runs: [kitRingChart_n0_variant_r0];
}

Run kitRingChart_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-ring";
}

Semantics kitRingChart_n0_sem {
    label: kitRingChart_n0_label;
}

TextRuns kitRingChart_n0_label {
    runs: [kitRingChart_n0_label_r0];
}

Run kitRingChart_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitRingChart_n0_label_r0_v;
}

Binding kitRingChart_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitRingChart_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitRingChart_n1_slot;
}

SlotRef kitRingChart_n1_slot {
    name: "children";
}
