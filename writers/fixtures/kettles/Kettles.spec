spec 0.3

package kettles;

use ui;

// A kettle and its variants beside each other, each with the values its model declares, what a value is called, and the source it cites.
Component kettles {
    symbol: "Kettles";
    parameters: [kettles_p_kettles];
    body: kettles_n0;
}

Parameter kettles_p_kettles {
    name: "kettles";
    valueType: "List<ui::System>";
}

Body kettles_n0 {
    form: ui::BodyForm.Call;
    call: kettles_n0_call;
}

Call kettles_n0_call {
    component: ui::kit::kitStack;
    arguments: [kettles_n0_a_id];
    slots: [kettles_n0_children];
}

Argument kettles_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "kettles";
}

SlotFill kettles_n0_children {
    slot: "children";
    content: [kettles_n1, kettles_n2];
}

Body kettles_n1 {
    form: ui::BodyForm.Call;
    call: kettles_n1_call;
}

Call kettles_n1_call {
    component: ui::kit::kitHeading;
    arguments: [kettles_n1_a_id];
    slots: [kettles_n1_children];
}

Argument kettles_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

SlotFill kettles_n1_children {
    slot: "children";
    content: [kettles_n1_text];
}

Body kettles_n1_text {
    form: ui::BodyForm.TextRuns;
    runs: kettles_n1_runs;
}

TextRuns kettles_n1_runs {
    runs: [kettles_n1_r0];
}

Run kettles_n1_r0 {
    form: ui::RunForm.Literal;
    literal: "Three kettles";
}

Body kettles_n2 {
    form: ui::BodyForm.Repeat;
    repeat: kettles_n2_repeat;
}

Repeat kettles_n2_repeat {
    collection: kettles_n2_of;
    item: "k";
    key: kettles_key_d;
    body: kettles_n3;
}

Binding kettles_n2_of {
    expression: "kettles";
    resultType: "List";
    dependencies: ["kettles"];
}

Binding kettles_key_d {
    expression: "k.key";
    dependencies: ["k.key"];
}

Body kettles_n3 {
    form: ui::BodyForm.Call;
    call: kettles_n3_call;
}

Call kettles_n3_call {
    component: ui::kit::kitPanel;
    arguments: [kettles_n3_a_id];
    slots: [kettles_n3_children];
}

Argument kettles_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "panel";
}

SlotFill kettles_n3_children {
    slot: "children";
    content: [kettles_n4, kettles_n8, kettles_n9];
}

Body kettles_n4 {
    form: ui::BodyForm.Call;
    call: kettles_n4_call;
}

Call kettles_n4_call {
    component: ui::kit::kitPanelHeader;
    arguments: [kettles_n4_a_id];
    slots: [kettles_n4_children];
}

Argument kettles_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill kettles_n4_children {
    slot: "children";
    content: [kettles_n5, kettles_n6];
}

Body kettles_n5 {
    form: ui::BodyForm.Call;
    call: kettles_n5_call;
}

Call kettles_n5_call {
    component: ui::kit::kitSubheading;
    arguments: [kettles_n5_a_id];
    slots: [kettles_n5_children];
}

Argument kettles_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill kettles_n5_children {
    slot: "children";
    content: [kettles_n5_text];
}

Body kettles_n5_text {
    form: ui::BodyForm.TextRuns;
    runs: kettles_n5_runs;
}

TextRuns kettles_n5_runs {
    runs: [kettles_n5_r0];
}

Run kettles_n5_r0 {
    form: ui::RunForm.Binding;
    binding: kettles_n5_r0_v;
}

Binding kettles_n5_r0_v {
    expression: "k.name";
    dependencies: ["k.name"];
}

Body kettles_n6 {
    form: ui::BodyForm.Choose;
    choose: kettles_n6_choose;
}

Choose kettles_n6_choose {
    predicate: kettles_n6_test;
    thenBody: kettles_n7;
}

Binding kettles_n6_test {
    expression: "present(k.variant)";
    resultType: "Bool";
    dependencies: ["k.variant"];
}

Body kettles_n7 {
    form: ui::BodyForm.Call;
    call: kettles_n7_call;
}

Call kettles_n7_call {
    component: ui::kit::kitBadge;
    arguments: [kettles_n7_a_id];
    slots: [kettles_n7_children];
}

Argument kettles_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "variant";
}

SlotFill kettles_n7_children {
    slot: "children";
    content: [kettles_n7_text];
}

Body kettles_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: kettles_n7_runs;
}

TextRuns kettles_n7_runs {
    runs: [kettles_n7_r0];
}

Run kettles_n7_r0 {
    form: ui::RunForm.Binding;
    binding: kettles_n7_r0_v;
}

Binding kettles_n7_r0_v {
    expression: "k.variant";
    dependencies: ["k.variant"];
}

Body kettles_n8 {
    form: ui::BodyForm.Call;
    call: kettles_n8_call;
}

Call kettles_n8_call {
    component: ui::kit::kitParagraph;
    arguments: [kettles_n8_a_id];
    slots: [kettles_n8_children];
}

Argument kettles_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "summary";
}

SlotFill kettles_n8_children {
    slot: "children";
    content: [kettles_n8_text];
}

Body kettles_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: kettles_n8_runs;
}

TextRuns kettles_n8_runs {
    runs: [kettles_n8_r0];
}

Run kettles_n8_r0 {
    form: ui::RunForm.Binding;
    binding: kettles_n8_r0_v;
}

Binding kettles_n8_r0_v {
    expression: "k.summary";
    dependencies: ["k.summary"];
}

Body kettles_n9 {
    form: ui::BodyForm.Call;
    call: kettles_n9_call;
}

Call kettles_n9_call {
    component: ui::kit::kitDeclaredTable;
    arguments: [kettles_n9_a_id, kettles_n9_a_label, kettles_n9_a_parameters];
}

Argument kettles_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "values";
}

Argument kettles_n9_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Values";
}

Argument kettles_n9_a_parameters {
    parameter: "parameters";
    form: ui::ArgumentForm.Binding;
    value: kettles_n9_a_parameters_v;
}

Binding kettles_n9_a_parameters_v {
    expression: "k.parameters";
    dependencies: ["k.parameters"];
}
