spec 0.3

package ui::console;

use ui;

// The console of a service model in an application frame, its banner with its brand and a note, then its main content, one segment per service type.
Component console {
    symbol: "Console";
    parameters: [console_p_service];
    body: console_n0;
}

Parameter console_p_service {
    name: "service";
    valueType: "ui::Service";
}

Body console_n0 {
    form: ui::BodyForm.Call;
    call: console_n0_call;
}

Call console_n0_call {
    component: ui::kit::kitAppShell;
    arguments: [console_n0_a_id];
    slots: [console_n0_children];
}

Argument console_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "console";
}

SlotFill console_n0_children {
    slot: "children";
    content: [console_n1, console_n4];
}

Body console_n1 {
    form: ui::BodyForm.Call;
    call: console_n1_call;
}

Call console_n1_call {
    component: ui::kit::kitPageHeader;
    arguments: [console_n1_a_id];
    slots: [console_n1_children];
}

Argument console_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "header";
}

SlotFill console_n1_children {
    slot: "children";
    content: [console_n2, console_n3];
}

Body console_n2 {
    form: ui::BodyForm.Call;
    call: console_n2_call;
}

Call console_n2_call {
    component: ui::kit::kitBrand;
    arguments: [console_n2_a_id];
    slots: [console_n2_children];
}

Argument console_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

SlotFill console_n2_children {
    slot: "children";
    content: [console_n2_text];
}

Body console_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: console_n2_runs;
}

TextRuns console_n2_runs {
    runs: [console_n2_r0];
}

Run console_n2_r0 {
    form: ui::RunForm.Literal;
    literal: "Service console";
}

Body console_n3 {
    form: ui::BodyForm.Call;
    call: console_n3_call;
}

Call console_n3_call {
    component: ui::kit::kitLabel;
    arguments: [console_n3_a_id];
    slots: [console_n3_children];
}

Argument console_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "source";
}

SlotFill console_n3_children {
    slot: "children";
    content: [console_n3_text];
}

Body console_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: console_n3_runs;
}

TextRuns console_n3_runs {
    runs: [console_n3_r0];
}

Run console_n3_r0 {
    form: ui::RunForm.Literal;
    literal: "Generated from the service model";
}

Body console_n4 {
    form: ui::BodyForm.Call;
    call: console_n4_call;
}

Call console_n4_call {
    component: ui::kit::kitPageMain;
    arguments: [console_n4_a_id];
    slots: [console_n4_children];
}

Argument console_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "main";
}

SlotFill console_n4_children {
    slot: "children";
    content: [console_n5];
}

Body console_n5 {
    form: ui::BodyForm.Call;
    call: console_n5_call;
}

Call console_n5_call {
    component: ui::kit::kitSegmentedTabs;
    arguments: [console_n5_a_id, console_n5_a_label];
    slots: [console_n5_children];
}

Argument console_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "types";
}

Argument console_n5_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Service types";
}

SlotFill console_n5_children {
    slot: "children";
    content: [console_n6];
}

Body console_n6 {
    form: ui::BodyForm.Repeat;
    repeat: console_n6_repeat;
}

Repeat console_n6_repeat {
    collection: console_n6_of;
    item: "type";
    key: console_n7_key;
    body: console_n7;
}

Binding console_n6_of {
    expression: "service.types";
    resultType: "List";
    dependencies: ["service.types"];
}

Binding console_n7_key {
    expression: "type.name";
    dependencies: ["type.name"];
}

Body console_n7 {
    form: ui::BodyForm.Call;
    call: console_n7_call;
}

Call console_n7_call {
    component: ui::kit::kitTab;
    arguments: [console_n7_a_id, console_n7_a_label];
    slots: [console_n7_children];
}

Argument console_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "type";
}

Argument console_n7_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: console_n7_a_label_v;
}

Binding console_n7_a_label_v {
    expression: "type.name";
    dependencies: ["type.name"];
}

SlotFill console_n7_children {
    slot: "children";
    content: [console_n8];
}

Body console_n8 {
    form: ui::BodyForm.Call;
    call: console_n8_call;
}

Call console_n8_call {
    component: typeScreen;
    arguments: [console_n8_a_type];
}

Argument console_n8_a_type {
    parameter: "type";
    form: ui::ArgumentForm.Binding;
    value: console_n8_a_type_v;
}

Binding console_n8_a_type_v {
    expression: "type";
    dependencies: ["type"];
}
