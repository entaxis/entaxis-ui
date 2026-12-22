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
    content: [traceLine_n1, traceLine_n3, traceLine_n7];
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
    expression: "form.runError != \"\"";
    resultType: "Bool";
    dependencies: ["form.runError"];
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
    literal: "run-error";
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
    form: ui::RunForm.Literal;
    literal: "Run error ";
}

Run traceLine_n5_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n5_r1_v;
}

Binding traceLine_n5_r1_v {
    expression: "form.runError";
    dependencies: ["form.runError"];
}

Run traceLine_n5_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine_n5_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n5_r3_v;
}

Binding traceLine_n5_r3_v {
    expression: "form.error";
    dependencies: ["form.error"];
}

Body traceLine_n6 {
    form: ui::BodyForm.Call;
    call: traceLine_n6_call;
}

Call traceLine_n6_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n6_a_id];
    slots: [traceLine_n6_children];
}

Argument traceLine_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "failed";
}

SlotFill traceLine_n6_children {
    slot: "children";
    content: [traceLine_n6_text];
}

Body traceLine_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n6_runs;
}

TextRuns traceLine_n6_runs {
    runs: [traceLine_n6_r0, traceLine_n6_r1];
}

Run traceLine_n6_r0 {
    form: ui::RunForm.Literal;
    literal: "Request failed: ";
}

Run traceLine_n6_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n6_r1_v;
}

Binding traceLine_n6_r1_v {
    expression: "form.error";
    dependencies: ["form.error"];
}

Body traceLine_n7 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n7_choose;
}

Choose traceLine_n7_choose {
    predicate: traceLine_n7_test;
    thenBody: traceLine_n8;
}

Binding traceLine_n7_test {
    expression: "form.phase == Answered";
    resultType: "Bool";
    dependencies: ["form.phase"];
}

Body traceLine_n8 {
    form: ui::BodyForm.Call;
    call: traceLine_n8_call;
}

Call traceLine_n8_call {
    component: ui::kit::kitStack;
    arguments: [traceLine_n8_a_id];
    slots: [traceLine_n8_children];
}

Argument traceLine_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "line";
}

SlotFill traceLine_n8_children {
    slot: "children";
    content: [traceLine_n9, traceLine_n14];
}

Body traceLine_n9 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n9_choose;
}

Choose traceLine_n9_choose {
    predicate: traceLine_n9_test;
    thenBody: traceLine_n10;
    elseBody: traceLine_n11;
}

Binding traceLine_n9_test {
    expression: "form.answer.refusal != \"\"";
    resultType: "Bool";
    dependencies: ["form.answer.refusal"];
}

Body traceLine_n10 {
    form: ui::BodyForm.Call;
    call: traceLine_n10_call;
}

Call traceLine_n10_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n10_a_id];
    slots: [traceLine_n10_children];
}

Argument traceLine_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusal";
}

SlotFill traceLine_n10_children {
    slot: "children";
    content: [traceLine_n10_text];
}

Body traceLine_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n10_runs;
}

TextRuns traceLine_n10_runs {
    runs: [traceLine_n10_r0, traceLine_n10_r1, traceLine_n10_r2, traceLine_n10_r3];
}

Run traceLine_n10_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine_n10_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n10_r1_v;
}

Binding traceLine_n10_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine_n10_r2 {
    form: ui::RunForm.Literal;
    literal: ": refusal ";
}

Run traceLine_n10_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n10_r3_v;
}

Binding traceLine_n10_r3_v {
    expression: "form.answer.refusal";
    dependencies: ["form.answer.refusal"];
}

Body traceLine_n11 {
    form: ui::BodyForm.Choose;
    choose: traceLine_n11_choose;
}

Choose traceLine_n11_choose {
    predicate: traceLine_n11_test;
    thenBody: traceLine_n12;
    elseBody: traceLine_n13;
}

Binding traceLine_n11_test {
    expression: "form.answer.outcome == Moved";
    resultType: "Bool";
    dependencies: ["form.answer.outcome"];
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
    literal: "moved";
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
    runs: [traceLine_n12_r0, traceLine_n12_r1, traceLine_n12_r2, traceLine_n12_r3, traceLine_n12_r4, traceLine_n12_r5];
}

Run traceLine_n12_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine_n12_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n12_r1_v;
}

Binding traceLine_n12_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine_n12_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine_n12_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n12_r3_v;
}

Binding traceLine_n12_r3_v {
    expression: "form.answer.from";
    dependencies: ["form.answer.from"];
}

Run traceLine_n12_r4 {
    form: ui::RunForm.Literal;
    literal: " to ";
}

Run traceLine_n12_r5 {
    form: ui::RunForm.Binding;
    binding: traceLine_n12_r5_v;
}

Binding traceLine_n12_r5_v {
    expression: "form.answer.to";
    dependencies: ["form.answer.to"];
}

Body traceLine_n13 {
    form: ui::BodyForm.Call;
    call: traceLine_n13_call;
}

Call traceLine_n13_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine_n13_a_id];
    slots: [traceLine_n13_children];
}

Argument traceLine_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "outcome";
}

SlotFill traceLine_n13_children {
    slot: "children";
    content: [traceLine_n13_text];
}

Body traceLine_n13_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n13_runs;
}

TextRuns traceLine_n13_runs {
    runs: [traceLine_n13_r0, traceLine_n13_r1, traceLine_n13_r2, traceLine_n13_r3, traceLine_n13_r4, traceLine_n13_r5];
}

Run traceLine_n13_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine_n13_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n13_r1_v;
}

Binding traceLine_n13_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine_n13_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine_n13_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine_n13_r3_v;
}

Binding traceLine_n13_r3_v {
    expression: "form.answer.outcome";
    dependencies: ["form.answer.outcome"];
}

Run traceLine_n13_r4 {
    form: ui::RunForm.Literal;
    literal: " in state ";
}

Run traceLine_n13_r5 {
    form: ui::RunForm.Binding;
    binding: traceLine_n13_r5_v;
}

Binding traceLine_n13_r5_v {
    expression: "form.answer.from";
    dependencies: ["form.answer.from"];
}

Body traceLine_n14 {
    form: ui::BodyForm.Repeat;
    repeat: traceLine_n14_repeat;
}

Repeat traceLine_n14_repeat {
    collection: traceLine_n14_of;
    item: "violation";
    key: traceLine_n15_key;
    body: traceLine_n15;
}

Binding traceLine_n14_of {
    expression: "form.answer.violations";
    resultType: "List";
    dependencies: ["form.answer.violations"];
}

Binding traceLine_n15_key {
    expression: "violation";
    dependencies: ["violation"];
}

Body traceLine_n15 {
    form: ui::BodyForm.Call;
    call: traceLine_n15_call;
}

Call traceLine_n15_call {
    component: ui::kit::kitParagraph;
    arguments: [traceLine_n15_a_id];
    slots: [traceLine_n15_children];
}

Argument traceLine_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "violation";
}

SlotFill traceLine_n15_children {
    slot: "children";
    content: [traceLine_n15_text];
}

Body traceLine_n15_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine_n15_runs;
}

TextRuns traceLine_n15_runs {
    runs: [traceLine_n15_r0, traceLine_n15_r1];
}

Run traceLine_n15_r0 {
    form: ui::RunForm.Literal;
    literal: "Violates ";
}

Run traceLine_n15_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine_n15_r1_v;
}

Binding traceLine_n15_r1_v {
    expression: "violation";
    dependencies: ["violation"];
}
