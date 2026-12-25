spec 0.3

package ui::kit;

use ui;

// Label and value pairs as the parts of one bar, each as long as its value's share of the sum of the values; below it the sum before the label, what the parts are parts of, and the parts beside one another, each its label and value, which is what an assistive technology reads. Its children are RingSlice components, as those of a RingChart, which shows the same parts as a ring.
Component kitPartsBar {
    symbol: "PartsBar";
    parameters: [kitPartsBar_p_id, kitPartsBar_p_label];
    slots: [kitPartsBar_s_children];
    body: kitPartsBar_n0;
}

Parameter kitPartsBar_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitPartsBar_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitPartsBar_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPartsBar_n0 {
    form: ui::BodyForm.Element;
    element: kitPartsBar_n0_el;
}

Element kitPartsBar_n0_el {
    id: "n0";
    kind: ui::ElementKind.Strip;
    anchor: kitPartsBar_n0_id;
    appearance: kitPartsBar_n0_app;
    semantics: kitPartsBar_n0_sem;
    children: [kitPartsBar_n1];
}

Binding kitPartsBar_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPartsBar_n0_app {
    variant: kitPartsBar_n0_variant;
}

TextRuns kitPartsBar_n0_variant {
    runs: [kitPartsBar_n0_variant_r0];
}

Run kitPartsBar_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-parts-bar";
}

Semantics kitPartsBar_n0_sem {
    label: kitPartsBar_n0_label;
}

TextRuns kitPartsBar_n0_label {
    runs: [kitPartsBar_n0_label_r0];
}

Run kitPartsBar_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitPartsBar_n0_label_r0_v;
}

Binding kitPartsBar_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitPartsBar_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPartsBar_n1_slot;
}

SlotRef kitPartsBar_n1_slot {
    name: "children";
}
