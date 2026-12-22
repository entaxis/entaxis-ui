spec 0.3

package ui::console;

use ui;

// The answer to the last submission of an event form, a refusal by name, or the failure, with a run error by name.
Component traceLine {
    symbol: "TraceLine";
    parameters: [traceLine_p_form];
    body: traceLine_n0;
}

Parameter traceLine_p_form {
    name: "form";
    valueType: "ui::FormScope<ui::TraceLine>";
}

Body traceLine_n0 {
    form: ui::BodyForm.Call;
    call: traceLine_n0_call;
}

Call traceLine_n0_call {
    component: ui::kit::kitStack;
    arguments: [traceLine_n0_a_id];
    slots: [traceLine_n0_children];
}

Argument traceLine_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "answer";
}

SlotFill traceLine_n0_children {
    slot: "children";
    content: [traceLine_n1, traceLine_n3, traceLine_n9];
}

Body traceLine_n1 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n1_choose;
}

Choose traceLine_n1_choose {
    predicate: traceLine_n1_test;
    thenBody: traceLine_n2;
}

Binding traceLine_n1_test {
    expression: "form.phase == Pending";
    resultType: "Bool";
    dependencies: ["form.phase"];
}

Body traceLine_n2 {
    form: ui::BodyForm.Call;
    call: traceLine_n2_call;
}

Call traceLine_n2_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n2_a_id];
    slots: [traceLine_n2_children];
}

Argument traceLine_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "pending";
}

SlotFill traceLine_n2_children {
    slot: "children";
    content: [traceLine_n2_text];
}

Body traceLine_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n2_runs;
}

TextRuns traceLine_n2_runs {
    runs: [traceLine_n2_r0];
}

Run traceLine_n2_r0 {
    form: ui::RunForm.Literal;
    literal: "Sending";
}

Body traceLine_n3 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n3_choose;
}

Choose traceLine_n3_choose {
    predicate: traceLine_n3_test;
    thenBody: traceLine_n4;
}

Binding traceLine_n3_test {
    expression: "form.phase == Failed";
    resultType: "Bool";
    dependencies: ["form.phase"];
}

Body traceLine_n4 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n4_choose;
}

Choose traceLine_n4_choose {
    predicate: traceLine_n4_test;
    thenBody: traceLine_n5;
    elseBody: traceLine_n6;
}

Binding traceLine_n4_test {
    expression: "form.note != \"\"";
    resultType: "Bool";
    dependencies: ["form.note"];
}

Body traceLine_n5 {
    form: ui::BodyForm.Call;
    call: traceLine_n5_call;
}

Call traceLine_n5_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n5_a_id];
    slots: [traceLine_n5_children];
}

Argument traceLine_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "unknown";
}

SlotFill traceLine_n5_children {
    slot: "children";
    content: [traceLine_n5_text];
}

Body traceLine_n5_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n5_runs;
}

TextRuns traceLine_n5_runs {
    runs: [traceLine_n5_r0, traceLine_n5_r1, traceLine_n5_r2, traceLine_n5_r3];
}

Run traceLine_n5_r0 {
    form: ui::RunForm.Binding;
    binding: traceLine_n5_r0_v;
}

Binding traceLine_n5_r0_v {
    expression: "form.note";
    dependencies: ["form.note"];
}

Run traceLine_n5_r1 {
    form: ui::RunForm.Literal;
    literal: " (";
}

Run traceLine_n5_r2 {
    form: ui::RunForm.Binding;
    binding: traceLine_n5_r2_v;
}

Binding traceLine_n5_r2_v {
    expression: "form.error";
    dependencies: ["form.error"];
}

Run traceLine_n5_r3 {
    form: ui::RunForm.Literal;
    literal: ")";
}

Body traceLine_n6 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n6_choose;
}

Choose traceLine_n6_choose {
    predicate: traceLine_n6_test;
    thenBody: traceLine_n7;
    elseBody: traceLine_n8;
}

Binding traceLine_n6_test {
    expression: "form.runError != \"\"";
    resultType: "Bool";
    dependencies: ["form.runError"];
}

Body traceLine_n7 {
    form: ui::BodyForm.Call;
    call: traceLine_n7_call;
}

Call traceLine_n7_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n7_a_id];
    slots: [traceLine_n7_children];
}

Argument traceLine_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "run-error";
}

SlotFill traceLine_n7_children {
    slot: "children";
    content: [traceLine_n7_text];
}

Body traceLine_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n7_runs;
}

TextRuns traceLine_n7_runs {
    runs: [traceLine_n7_r0, traceLine_n7_r1, traceLine_n7_r2, traceLine_n7_r3];
}

Run traceLine_n7_r0 {
    form: ui::RunForm.Literal;
    literal: "Run error ";
}

Run traceLine_n7_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n7_r1_v;
}

Binding traceLine_n7_r1_v {
    expression: "form.runError";
    dependencies: ["form.runError"];
}

Run traceLine_n7_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine_n7_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n7_r3_v;
}

Binding traceLine_n7_r3_v {
    expression: "form.error";
    dependencies: ["form.error"];
}

Body traceLine_n8 {
    form: ui::BodyForm.Call;
    call: traceLine_n8_call;
}

Call traceLine_n8_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n8_a_id];
    slots: [traceLine_n8_children];
}

Argument traceLine_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "failed";
}

SlotFill traceLine_n8_children {
    slot: "children";
    content: [traceLine_n8_text];
}

Body traceLine_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n8_runs;
}

TextRuns traceLine_n8_runs {
    runs: [traceLine_n8_r0, traceLine_n8_r1];
}

Run traceLine_n8_r0 {
    form: ui::RunForm.Literal;
    literal: "Request failed: ";
}

Run traceLine_n8_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n8_r1_v;
}

Binding traceLine_n8_r1_v {
    expression: "form.error";
    dependencies: ["form.error"];
}

Body traceLine_n9 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n9_choose;
}

Choose traceLine_n9_choose {
    predicate: traceLine_n9_test;
    thenBody: traceLine_n10;
}

Binding traceLine_n9_test {
    expression: "form.phase == Answered";
    resultType: "Bool";
    dependencies: ["form.phase"];
}

Body traceLine_n10 {
    form: ui::BodyForm.Call;
    call: traceLine_n10_call;
}

Call traceLine_n10_call {
    component: ui::kit::kitStack;
    arguments: [traceLine_n10_a_id];
    slots: [traceLine_n10_children];
}

Argument traceLine_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "line";
}

SlotFill traceLine_n10_children {
    slot: "children";
    content: [traceLine_n11, traceLine_n13, traceLine_n18];
}

Body traceLine_n11 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n11_choose;
}

Choose traceLine_n11_choose {
    predicate: traceLine_n11_test;
    thenBody: traceLine_n12;
}

Binding traceLine_n11_test {
    expression: "form.note != \"\"";
    resultType: "Bool";
    dependencies: ["form.note"];
}

Body traceLine_n12 {
    form: ui::BodyForm.Call;
    call: traceLine_n12_call;
}

Call traceLine_n12_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n12_a_id];
    slots: [traceLine_n12_children];
}

Argument traceLine_n12_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "repeated";
}

SlotFill traceLine_n12_children {
    slot: "children";
    content: [traceLine_n12_text];
}

Body traceLine_n12_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n12_runs;
}

TextRuns traceLine_n12_runs {
    runs: [traceLine_n12_r0];
}

Run traceLine_n12_r0 {
    form: ui::RunForm.Binding;
    binding: traceLine_n12_r0_v;
}

Binding traceLine_n12_r0_v {
    expression: "form.note";
    dependencies: ["form.note"];
}

Body traceLine_n13 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n13_choose;
}

Choose traceLine_n13_choose {
    predicate: traceLine_n13_test;
    thenBody: traceLine_n14;
    elseBody: traceLine_n15;
}

Binding traceLine_n13_test {
    expression: "form.answer.refusal != \"\"";
    resultType: "Bool";
    dependencies: ["form.answer.refusal"];
}

Body traceLine_n14 {
    form: ui::BodyForm.Call;
    call: traceLine_n14_call;
}

Call traceLine_n14_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n14_a_id];
    slots: [traceLine_n14_children];
}

Argument traceLine_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusal";
}

SlotFill traceLine_n14_children {
    slot: "children";
    content: [traceLine_n14_text];
}

Body traceLine_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n14_runs;
}

TextRuns traceLine_n14_runs {
    runs: [traceLine_n14_r0, traceLine_n14_r1, traceLine_n14_r2, traceLine_n14_r3];
}

Run traceLine_n14_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine_n14_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n14_r1_v;
}

Binding traceLine_n14_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine_n14_r2 {
    form: ui::RunForm.Literal;
    literal: ": refusal ";
}

Run traceLine_n14_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n14_r3_v;
}

Binding traceLine_n14_r3_v {
    expression: "form.answer.refusal";
    dependencies: ["form.answer.refusal"];
}

Body traceLine_n15 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n15_choose;
}

Choose traceLine_n15_choose {
    predicate: traceLine_n15_test;
    thenBody: traceLine_n16;
    elseBody: traceLine_n17;
}

Binding traceLine_n15_test {
    expression: "form.answer.outcome == Moved";
    resultType: "Bool";
    dependencies: ["form.answer.outcome"];
}

Body traceLine_n16 {
    form: ui::BodyForm.Call;
    call: traceLine_n16_call;
}

Call traceLine_n16_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n16_a_id];
    slots: [traceLine_n16_children];
}

Argument traceLine_n16_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "moved";
}

SlotFill traceLine_n16_children {
    slot: "children";
    content: [traceLine_n16_text];
}

Body traceLine_n16_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n16_runs;
}

TextRuns traceLine_n16_runs {
    runs: [traceLine_n16_r0, traceLine_n16_r1, traceLine_n16_r2, traceLine_n16_r3, traceLine_n16_r4, traceLine_n16_r5];
}

Run traceLine_n16_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine_n16_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n16_r1_v;
}

Binding traceLine_n16_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine_n16_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine_n16_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n16_r3_v;
}

Binding traceLine_n16_r3_v {
    expression: "form.answer.from";
    dependencies: ["form.answer.from"];
}

Run traceLine_n16_r4 {
    form: ui::RunForm.Literal;
    literal: " to ";
}

Run traceLine_n16_r5 {
    form: ui::RunForm.Binding;
    binding: traceLine_n16_r5_v;
}

Binding traceLine_n16_r5_v {
    expression: "form.answer.to";
    dependencies: ["form.answer.to"];
}

Body traceLine_n17 {
    form: ui::BodyForm.Call;
    call: traceLine_n17_call;
}

Call traceLine_n17_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n17_a_id];
    slots: [traceLine_n17_children];
}

Argument traceLine_n17_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "outcome";
}

SlotFill traceLine_n17_children {
    slot: "children";
    content: [traceLine_n17_text];
}

Body traceLine_n17_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n17_runs;
}

TextRuns traceLine_n17_runs {
    runs: [traceLine_n17_r0, traceLine_n17_r1, traceLine_n17_r2, traceLine_n17_r3, traceLine_n17_r4, traceLine_n17_r5];
}

Run traceLine_n17_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine_n17_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n17_r1_v;
}

Binding traceLine_n17_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine_n17_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine_n17_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n17_r3_v;
}

Binding traceLine_n17_r3_v {
    expression: "form.answer.outcome";
    dependencies: ["form.answer.outcome"];
}

Run traceLine_n17_r4 {
    form: ui::RunForm.Literal;
    literal: " in state ";
}

Run traceLine_n17_r5 {
    form: ui::RunForm.Binding;
    binding: traceLine_n17_r5_v;
}

Binding traceLine_n17_r5_v {
    expression: "form.answer.from";
    dependencies: ["form.answer.from"];
}

Body traceLine_n18 {
    form: ui::BodyForm.Repeat;
    repeat: traceLine_n18_repeat;
}

Repeat traceLine_n18_repeat {
    collection: traceLine_n18_of;
    item: "violation";
    key: traceLine_key_t;
    body: traceLine_n19;
}

Binding traceLine_n18_of {
    expression: "form.answer.violations";
    resultType: "List";
    dependencies: ["form.answer.violations"];
}

Binding traceLine_key_t {
    expression: "violation";
    dependencies: ["violation"];
}

Body traceLine_n19 {
    form: ui::BodyForm.Call;
    call: traceLine_n19_call;
}

Call traceLine_n19_call {
    component: ui::kit::kitParagraph;
    arguments: [traceLine_n19_a_id];
    slots: [traceLine_n19_children];
}

Argument traceLine_n19_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "violation";
}

SlotFill traceLine_n19_children {
    slot: "children";
    content: [traceLine_n19_text];
}

Body traceLine_n19_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n19_runs;
}

TextRuns traceLine_n19_runs {
    runs: [traceLine_n19_r0, traceLine_n19_r1];
}

Run traceLine_n19_r0 {
    form: ui::RunForm.Literal;
    literal: "Violates ";
}

Run traceLine_n19_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n19_r1_v;
}

Binding traceLine_n19_r1_v {
    expression: "violation";
    dependencies: ["violation"];
}
