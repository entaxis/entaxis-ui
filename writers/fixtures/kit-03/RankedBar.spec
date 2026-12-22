spec 0.3

package ui::kit;

use ui;

// One bar of RankedBars; the body is its label and value its value, shown beside the bar.
Component kitRankedBar {
    symbol: "RankedBar";
    parameters: [kitRankedBar_p_id, kitRankedBar_p_value];
    slots: [kitRankedBar_s_children];
    body: kitRankedBar_n0;
}

Parameter kitRankedBar_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRankedBar_p_value {
    name: "value";
    valueType: "Natural";
}

SlotDecl kitRankedBar_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitRankedBar_n0 {
    form: ui::BodyForm.Element;
    element: kitRankedBar_n0_el;
}

Element kitRankedBar_n0_el {
    id: "n0";
    kind: ui::ElementKind.Bar;
    anchor: kitRankedBar_n0_id;
    text: kitRankedBar_n0_runs;
    value: kitRankedBar_n0_value;
}

Binding kitRankedBar_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitRankedBar_n0_runs {
    runs: [kitRankedBar_n0_r0];
}

Run kitRankedBar_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitRankedBar_n0_r0_slot;
}

SlotRef kitRankedBar_n0_r0_slot {
    name: "children";
}

TextRuns kitRankedBar_n0_value {
    runs: [kitRankedBar_n0_value_r0];
}

Run kitRankedBar_n0_value_r0 {
    form: ui::RunForm.Binding;
    binding: kitRankedBar_n0_value_r0_v;
}

Binding kitRankedBar_n0_value_r0_v {
    expression: "value";
    dependencies: ["value"];
}
