spec 0.3

package counter;

use ui;

// Three kettles on a counter, drawn to scale by a script of the project, each with its declared values below the drawing.
Component counter {
    symbol: "Counter";
    parameters: [counter_p_kettles];
    body: counter_n0;
}

Parameter counter_p_kettles {
    name: "kettles";
    valueType: "List<ui::System>";
}

Body counter_n0 {
    form: ui::BodyForm.Call;
    call: counter_n0_call;
}

Call counter_n0_call {
    component: ui::kit::kitStack;
    arguments: [counter_n0_a_id];
    slots: [counter_n0_children];
}

Argument counter_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "counter";
}

SlotFill counter_n0_children {
    slot: "children";
    content: [counter_n1, counter_n2, counter_n3];
}

Body counter_n1 {
    form: ui::BodyForm.Call;
    call: counter_n1_call;
}

Call counter_n1_call {
    component: ui::kit::kitHeading;
    arguments: [counter_n1_a_id];
    slots: [counter_n1_children];
}

Argument counter_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

SlotFill counter_n1_children {
    slot: "children";
    content: [counter_n1_text];
}

Body counter_n1_text {
    form: ui::BodyForm.TextRuns;
    runs: counter_n1_runs;
}

TextRuns counter_n1_runs {
    runs: [counter_n1_r0];
}

Run counter_n1_r0 {
    form: ui::RunForm.Literal;
    literal: "Three kettles on a counter";
}

Body counter_n2 {
    form: ui::BodyForm.Element;
    element: counter_n2_el;
}

Element counter_n2_el {
    id: "drawing";
    kind: ui::ElementKind.Stage;
    drawing: counter_n2_drawing;
    semantics: counter_n2_sem;
}

Drawing counter_n2_drawing {
    script: counter::drawing;
    value: counter_n2_value;
    entries: counter_n2_entries;
    about: counter_n2_about;
    stop: counter_n2_stop;
    within: counter_n2_within;
}

Binding counter_n2_value {
    expression: "kettles";
    dependencies: ["kettles"];
}

Binding counter_n2_entries {
    expression: "kettles";
    dependencies: ["kettles"];
}

TextRuns counter_n2_about {
    runs: [counter_n2_about_r0];
}

Run counter_n2_about_r0 {
    form: ui::RunForm.Literal;
    literal: "The kettles stand beside each other, each as large as what it holds. Choose one in the drawing, or read their values below.";
}

TextRuns counter_n2_stop {
    runs: [counter_n2_stop_r0];
}

Run counter_n2_stop_r0 {
    form: ui::RunForm.Literal;
    literal: "Stop the drawing";
}

TextRuns counter_n2_within {
    runs: [counter_n2_within_r0];
}

Run counter_n2_within_r0 {
    form: ui::RunForm.Literal;
    literal: "counter.list";
}

Semantics counter_n2_sem {
    label: counter_n2_label;
}

TextRuns counter_n2_label {
    runs: [counter_n2_label_r0];
}

Run counter_n2_label_r0 {
    form: ui::RunForm.Literal;
    literal: "The kettles beside each other";
}

Body counter_n3 {
    form: ui::BodyForm.Call;
    call: counter_n3_call;
}

Call counter_n3_call {
    component: ui::kit::kitStack;
    arguments: [counter_n3_a_id];
    slots: [counter_n3_children];
}

Argument counter_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "list";
}

SlotFill counter_n3_children {
    slot: "children";
    content: [counter_n4];
}

Body counter_n4 {
    form: ui::BodyForm.Repeat;
    repeat: counter_n4_repeat;
}

Repeat counter_n4_repeat {
    collection: counter_n4_of;
    item: "k";
    key: counter_key_f;
    body: counter_n5;
}

Binding counter_n4_of {
    expression: "kettles";
    resultType: "List";
    dependencies: ["kettles"];
}

Binding counter_key_f {
    expression: "k.key";
    dependencies: ["k.key"];
}

Body counter_n5 {
    form: ui::BodyForm.Call;
    call: counter_n5_call;
}

Call counter_n5_call {
    component: ui::kit::kitPanel;
    arguments: [counter_n5_a_id];
    slots: [counter_n5_children];
}

Argument counter_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "panel";
}

SlotFill counter_n5_children {
    slot: "children";
    content: [counter_n6, counter_n8];
}

Body counter_n6 {
    form: ui::BodyForm.Call;
    call: counter_n6_call;
}

Call counter_n6_call {
    component: ui::kit::kitPanelHeader;
    arguments: [counter_n6_a_id];
    slots: [counter_n6_children];
}

Argument counter_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill counter_n6_children {
    slot: "children";
    content: [counter_n7];
}

Body counter_n7 {
    form: ui::BodyForm.Call;
    call: counter_n7_call;
}

Call counter_n7_call {
    component: ui::kit::kitSubheading;
    arguments: [counter_n7_a_id];
    slots: [counter_n7_children];
}

Argument counter_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill counter_n7_children {
    slot: "children";
    content: [counter_n7_text];
}

Body counter_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: counter_n7_runs;
}

TextRuns counter_n7_runs {
    runs: [counter_n7_r0];
}

Run counter_n7_r0 {
    form: ui::RunForm.Binding;
    binding: counter_n7_r0_v;
}

Binding counter_n7_r0_v {
    expression: "k.key";
    dependencies: ["k.key"];
}

Body counter_n8 {
    form: ui::BodyForm.Call;
    call: counter_n8_call;
}

Call counter_n8_call {
    component: ui::kit::kitDeclaredTable;
    arguments: [counter_n8_a_id, counter_n8_a_label, counter_n8_a_parameters];
}

Argument counter_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "values";
}

Argument counter_n8_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Values";
}

Argument counter_n8_a_parameters {
    parameter: "parameters";
    form: ui::ArgumentForm.Binding;
    value: counter_n8_a_parameters_v;
}

Binding counter_n8_a_parameters_v {
    expression: "k.parameters";
    dependencies: ["k.parameters"];
}
