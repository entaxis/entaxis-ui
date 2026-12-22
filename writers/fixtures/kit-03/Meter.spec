spec 0.3

package ui::kit;

use ui;

// A measured value within its known range, such as the share of a quota used, named by its label; the body is its text for a reader without the gauge. low and high bound the low and the high part of the range and optimum is the best value; each may be left out.
Component kitMeter {
    symbol: "Meter";
    parameters: [kitMeter_p_id, kitMeter_p_label, kitMeter_p_value, kitMeter_p_min, kitMeter_p_max, kitMeter_p_low, kitMeter_p_high, kitMeter_p_optimum];
    slots: [kitMeter_s_children];
    body: kitMeter_n0;
}

Parameter kitMeter_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitMeter_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitMeter_p_value {
    name: "value";
    valueType: "Natural";
}

Parameter kitMeter_p_min {
    name: "min";
    valueType: "Natural";
}

Parameter kitMeter_p_max {
    name: "max";
    valueType: "Natural";
}

Parameter kitMeter_p_low {
    name: "low";
    valueType: "Option<Natural>";
}

Parameter kitMeter_p_high {
    name: "high";
    valueType: "Option<Natural>";
}

Parameter kitMeter_p_optimum {
    name: "optimum";
    valueType: "Option<Natural>";
}

SlotDecl kitMeter_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitMeter_n0 {
    form: ui::BodyForm.Element;
    element: kitMeter_n0_el;
}

Element kitMeter_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitMeter_n0_id;
    text: kitMeter_n0_runs;
    value: kitMeter_n0_value;
    min: kitMeter_n0_min;
    max: kitMeter_n0_max;
    low: kitMeter_n0_low;
    high: kitMeter_n0_high;
    optimum: kitMeter_n0_optimum;
    semantics: kitMeter_n0_sem;
}

Binding kitMeter_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitMeter_n0_runs {
    runs: [kitMeter_n0_r0];
}

Run kitMeter_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitMeter_n0_r0_slot;
}

SlotRef kitMeter_n0_r0_slot {
    name: "children";
}

TextRuns kitMeter_n0_value {
    runs: [kitMeter_n0_value_r0];
}

Run kitMeter_n0_value_r0 {
    form: ui::RunForm.Binding;
    binding: kitMeter_n0_value_r0_v;
}

Binding kitMeter_n0_value_r0_v {
    expression: "value";
    dependencies: ["value"];
}

TextRuns kitMeter_n0_min {
    runs: [kitMeter_n0_min_r0];
}

Run kitMeter_n0_min_r0 {
    form: ui::RunForm.Binding;
    binding: kitMeter_n0_min_r0_v;
}

Binding kitMeter_n0_min_r0_v {
    expression: "min";
    dependencies: ["min"];
}

TextRuns kitMeter_n0_max {
    runs: [kitMeter_n0_max_r0];
}

Run kitMeter_n0_max_r0 {
    form: ui::RunForm.Binding;
    binding: kitMeter_n0_max_r0_v;
}

Binding kitMeter_n0_max_r0_v {
    expression: "max";
    dependencies: ["max"];
}

TextRuns kitMeter_n0_low {
    runs: [kitMeter_n0_low_r0];
}

Run kitMeter_n0_low_r0 {
    form: ui::RunForm.Binding;
    binding: kitMeter_n0_low_r0_v;
}

Binding kitMeter_n0_low_r0_v {
    expression: "low";
    dependencies: ["low"];
}

TextRuns kitMeter_n0_high {
    runs: [kitMeter_n0_high_r0];
}

Run kitMeter_n0_high_r0 {
    form: ui::RunForm.Binding;
    binding: kitMeter_n0_high_r0_v;
}

Binding kitMeter_n0_high_r0_v {
    expression: "high";
    dependencies: ["high"];
}

TextRuns kitMeter_n0_optimum {
    runs: [kitMeter_n0_optimum_r0];
}

Run kitMeter_n0_optimum_r0 {
    form: ui::RunForm.Binding;
    binding: kitMeter_n0_optimum_r0_v;
}

Binding kitMeter_n0_optimum_r0_v {
    expression: "optimum";
    dependencies: ["optimum"];
}

Semantics kitMeter_n0_sem {
    role: ui::Role.Meter;
    label: kitMeter_n0_label;
}

TextRuns kitMeter_n0_label {
    runs: [kitMeter_n0_label_r0];
}

Run kitMeter_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitMeter_n0_label_r0_v;
}

Binding kitMeter_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
