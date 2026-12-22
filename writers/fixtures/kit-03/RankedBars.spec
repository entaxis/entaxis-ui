spec 0.3

package ui::kit;

use ui;

// Label and value pairs as horizontal bars in the order given, each with its value shown, named by its label; a bar is as long as its value's share of the largest value. Its children are RankedBar components.
Component kitRankedBars {
    symbol: "RankedBars";
    parameters: [kitRankedBars_p_id, kitRankedBars_p_label];
    slots: [kitRankedBars_s_children];
    body: kitRankedBars_n0;
}

Parameter kitRankedBars_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRankedBars_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitRankedBars_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitRankedBars_n0 {
    form: ui::BodyForm.Element;
    element: kitRankedBars_n0_el;
}

Element kitRankedBars_n0_el {
    id: "n0";
    kind: ui::ElementKind.BarList;
    anchor: kitRankedBars_n0_id;
    appearance: kitRankedBars_n0_app;
    semantics: kitRankedBars_n0_sem;
    children: [kitRankedBars_n1];
}

Binding kitRankedBars_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitRankedBars_n0_app {
    variant: kitRankedBars_n0_variant;
}

TextRuns kitRankedBars_n0_variant {
    runs: [kitRankedBars_n0_variant_r0];
}

Run kitRankedBars_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-bars";
}

Semantics kitRankedBars_n0_sem {
    label: kitRankedBars_n0_label;
}

TextRuns kitRankedBars_n0_label {
    runs: [kitRankedBars_n0_label_r0];
}

Run kitRankedBars_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitRankedBars_n0_label_r0_v;
}

Binding kitRankedBars_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitRankedBars_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitRankedBars_n1_slot;
}

SlotRef kitRankedBars_n1_slot {
    name: "children";
}
