spec 0.3

package ui::console;

use ui;

// The answer to the last submission of an operation's form on spec-service/4, a trace line of spec-model/2 with its refusal by name and the invariants it leaves unknown or open, or the failure, with a run error by name.
Component traceLine4 {
    symbol: "TraceLine4";
    parameters: [traceLine4_p_form];
    body: traceLine4_n0;
}

Parameter traceLine4_p_form {
    name: "form";
    valueType: "ui::FormScope<ui::TraceLine4>";
}

Body traceLine4_n0 {
    form: ui::BodyForm.Call;
    call: traceLine4_n0_call;
}

Call traceLine4_n0_call {
    component: ui::kit::kitStack;
    arguments: [traceLine4_n0_a_id];
    slots: [traceLine4_n0_children];
}

Argument traceLine4_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "answer";
}

SlotFill traceLine4_n0_children {
    slot: "children";
    content: [traceLine4_n1, traceLine4_n3, traceLine4_n7];
}

Body traceLine4_n1 {
    form: ui::BodyForm.Choose;
    choose: traceLine4_n1_choose;
}

Choose traceLine4_n1_choose {
    predicate: traceLine4_n1_test;
    thenBody: traceLine4_n2;
}

Binding traceLine4_n1_test {
    expression: "form.phase == Pending";
    resultType: "Bool";
    dependencies: ["form.phase"];
}

Body traceLine4_n2 {
    form: ui::BodyForm.Call;
    call: traceLine4_n2_call;
}

Call traceLine4_n2_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine4_n2_a_id];
    slots: [traceLine4_n2_children];
}

Argument traceLine4_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "pending";
}

SlotFill traceLine4_n2_children {
    slot: "children";
    content: [traceLine4_n2_text];
}

Body traceLine4_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n2_runs;
}

TextRuns traceLine4_n2_runs {
    runs: [traceLine4_n2_r0];
}

Run traceLine4_n2_r0 {
    form: ui::RunForm.Literal;
    literal: "Sending";
}

Body traceLine4_n3 {
    form: ui::BodyForm.Choose;
    choose: traceLine4_n3_choose;
}

Choose traceLine4_n3_choose {
    predicate: traceLine4_n3_test;
    thenBody: traceLine4_n4;
}

Binding traceLine4_n3_test {
    expression: "form.phase == Failed";
    resultType: "Bool";
    dependencies: ["form.phase"];
}

Body traceLine4_n4 {
    form: ui::BodyForm.Choose;
    choose: traceLine4_n4_choose;
}

Choose traceLine4_n4_choose {
    predicate: traceLine4_n4_test;
    thenBody: traceLine4_n5;
    elseBody: traceLine4_n6;
}

Binding traceLine4_n4_test {
    expression: "form.runError != \"\"";
    resultType: "Bool";
    dependencies: ["form.runError"];
}

Body traceLine4_n5 {
    form: ui::BodyForm.Call;
    call: traceLine4_n5_call;
}

Call traceLine4_n5_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine4_n5_a_id];
    slots: [traceLine4_n5_children];
}

Argument traceLine4_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "run-error";
}

SlotFill traceLine4_n5_children {
    slot: "children";
    content: [traceLine4_n5_text];
}

Body traceLine4_n5_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n5_runs;
}

TextRuns traceLine4_n5_runs {
    runs: [traceLine4_n5_r0, traceLine4_n5_r1, traceLine4_n5_r2, traceLine4_n5_r3];
}

Run traceLine4_n5_r0 {
    form: ui::RunForm.Literal;
    literal: "Run error ";
}

Run traceLine4_n5_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n5_r1_v;
}

Binding traceLine4_n5_r1_v {
    expression: "form.runError";
    dependencies: ["form.runError"];
}

Run traceLine4_n5_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine4_n5_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n5_r3_v;
}

Binding traceLine4_n5_r3_v {
    expression: "form.error";
    dependencies: ["form.error"];
}

Body traceLine4_n6 {
    form: ui::BodyForm.Call;
    call: traceLine4_n6_call;
}

Call traceLine4_n6_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine4_n6_a_id];
    slots: [traceLine4_n6_children];
}

Argument traceLine4_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "failed";
}

SlotFill traceLine4_n6_children {
    slot: "children";
    content: [traceLine4_n6_text];
}

Body traceLine4_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n6_runs;
}

TextRuns traceLine4_n6_runs {
    runs: [traceLine4_n6_r0, traceLine4_n6_r1];
}

Run traceLine4_n6_r0 {
    form: ui::RunForm.Literal;
    literal: "Request failed: ";
}

Run traceLine4_n6_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n6_r1_v;
}

Binding traceLine4_n6_r1_v {
    expression: "form.error";
    dependencies: ["form.error"];
}

Body traceLine4_n7 {
    form: ui::BodyForm.Choose;
    choose: traceLine4_n7_choose;
}

Choose traceLine4_n7_choose {
    predicate: traceLine4_n7_test;
    thenBody: traceLine4_n8;
}

Binding traceLine4_n7_test {
    expression: "form.phase == Answered";
    resultType: "Bool";
    dependencies: ["form.phase"];
}

Body traceLine4_n8 {
    form: ui::BodyForm.Call;
    call: traceLine4_n8_call;
}

Call traceLine4_n8_call {
    component: ui::kit::kitStack;
    arguments: [traceLine4_n8_a_id];
    slots: [traceLine4_n8_children];
}

Argument traceLine4_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "line";
}

SlotFill traceLine4_n8_children {
    slot: "children";
    content: [traceLine4_n9, traceLine4_n14, traceLine4_n16, traceLine4_n18];
}

Body traceLine4_n9 {
    form: ui::BodyForm.Choose;
    choose: traceLine4_n9_choose;
}

Choose traceLine4_n9_choose {
    predicate: traceLine4_n9_test;
    thenBody: traceLine4_n10;
    elseBody: traceLine4_n11;
}

Binding traceLine4_n9_test {
    expression: "form.answer.outcome == Refused";
    resultType: "Bool";
    dependencies: ["form.answer.outcome"];
}

Body traceLine4_n10 {
    form: ui::BodyForm.Call;
    call: traceLine4_n10_call;
}

Call traceLine4_n10_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine4_n10_a_id];
    slots: [traceLine4_n10_children];
}

Argument traceLine4_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusal";
}

SlotFill traceLine4_n10_children {
    slot: "children";
    content: [traceLine4_n10_text];
}

Body traceLine4_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n10_runs;
}

TextRuns traceLine4_n10_runs {
    runs: [traceLine4_n10_r0, traceLine4_n10_r1, traceLine4_n10_r2, traceLine4_n10_r3];
}

Run traceLine4_n10_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine4_n10_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n10_r1_v;
}

Binding traceLine4_n10_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine4_n10_r2 {
    form: ui::RunForm.Literal;
    literal: ": refusal ";
}

Run traceLine4_n10_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n10_r3_v;
}

Binding traceLine4_n10_r3_v {
    expression: "form.answer.refusal";
    dependencies: ["form.answer.refusal"];
}

Body traceLine4_n11 {
    form: ui::BodyForm.Choose;
    choose: traceLine4_n11_choose;
}

Choose traceLine4_n11_choose {
    predicate: traceLine4_n11_test;
    thenBody: traceLine4_n12;
    elseBody: traceLine4_n13;
}

Binding traceLine4_n11_test {
    expression: "form.answer.outcome == Moved";
    resultType: "Bool";
    dependencies: ["form.answer.outcome"];
}

Body traceLine4_n12 {
    form: ui::BodyForm.Call;
    call: traceLine4_n12_call;
}

Call traceLine4_n12_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine4_n12_a_id];
    slots: [traceLine4_n12_children];
}

Argument traceLine4_n12_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "moved";
}

SlotFill traceLine4_n12_children {
    slot: "children";
    content: [traceLine4_n12_text];
}

Body traceLine4_n12_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n12_runs;
}

TextRuns traceLine4_n12_runs {
    runs: [traceLine4_n12_r0, traceLine4_n12_r1, traceLine4_n12_r2, traceLine4_n12_r3, traceLine4_n12_r4, traceLine4_n12_r5];
}

Run traceLine4_n12_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine4_n12_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n12_r1_v;
}

Binding traceLine4_n12_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine4_n12_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine4_n12_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n12_r3_v;
}

Binding traceLine4_n12_r3_v {
    expression: "form.answer.from";
    dependencies: ["form.answer.from"];
}

Run traceLine4_n12_r4 {
    form: ui::RunForm.Literal;
    literal: " to ";
}

Run traceLine4_n12_r5 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n12_r5_v;
}

Binding traceLine4_n12_r5_v {
    expression: "form.answer.to";
    dependencies: ["form.answer.to"];
}

Body traceLine4_n13 {
    form: ui::BodyForm.Call;
    call: traceLine4_n13_call;
}

Call traceLine4_n13_call {
    component: ui::kit::kitAccessNotice;
    arguments: [traceLine4_n13_a_id];
    slots: [traceLine4_n13_children];
}

Argument traceLine4_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "outcome";
}

SlotFill traceLine4_n13_children {
    slot: "children";
    content: [traceLine4_n13_text];
}

Body traceLine4_n13_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n13_runs;
}

TextRuns traceLine4_n13_runs {
    runs: [traceLine4_n13_r0, traceLine4_n13_r1, traceLine4_n13_r2, traceLine4_n13_r3, traceLine4_n13_r4, traceLine4_n13_r5];
}

Run traceLine4_n13_r0 {
    form: ui::RunForm.Literal;
    literal: "Step ";
}

Run traceLine4_n13_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n13_r1_v;
}

Binding traceLine4_n13_r1_v {
    expression: "form.answer.step";
    dependencies: ["form.answer.step"];
}

Run traceLine4_n13_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run traceLine4_n13_r3 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n13_r3_v;
}

Binding traceLine4_n13_r3_v {
    expression: "form.answer.outcome";
    dependencies: ["form.answer.outcome"];
}

Run traceLine4_n13_r4 {
    form: ui::RunForm.Literal;
    literal: " in state ";
}

Run traceLine4_n13_r5 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n13_r5_v;
}

Binding traceLine4_n13_r5_v {
    expression: "form.answer.from";
    dependencies: ["form.answer.from"];
}

Body traceLine4_n14 {
    form: ui::BodyForm.Repeat;
    repeat: traceLine4_n14_repeat;
}

Repeat traceLine4_n14_repeat {
    collection: traceLine4_n14_of;
    item: "violation";
    key: traceLine_four_key_p;
    body: traceLine4_n15;
}

Binding traceLine4_n14_of {
    expression: "form.answer.violations";
    resultType: "List";
    dependencies: ["form.answer.violations"];
}

Binding traceLine_four_key_p {
    expression: "violation";
    dependencies: ["violation"];
}

Body traceLine4_n15 {
    form: ui::BodyForm.Call;
    call: traceLine4_n15_call;
}

Call traceLine4_n15_call {
    component: ui::kit::kitParagraph;
    arguments: [traceLine4_n15_a_id];
    slots: [traceLine4_n15_children];
}

Argument traceLine4_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "violation";
}

SlotFill traceLine4_n15_children {
    slot: "children";
    content: [traceLine4_n15_text];
}

Body traceLine4_n15_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n15_runs;
}

TextRuns traceLine4_n15_runs {
    runs: [traceLine4_n15_r0, traceLine4_n15_r1];
}

Run traceLine4_n15_r0 {
    form: ui::RunForm.Literal;
    literal: "Violates ";
}

Run traceLine4_n15_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n15_r1_v;
}

Binding traceLine4_n15_r1_v {
    expression: "violation";
    dependencies: ["violation"];
}

Body traceLine4_n16 {
    form: ui::BodyForm.Repeat;
    repeat: traceLine4_n16_repeat;
}

Repeat traceLine4_n16_repeat {
    collection: traceLine4_n16_of;
    item: "unknownInvariant";
    key: traceLine_four_key_r;
    body: traceLine4_n17;
}

Binding traceLine4_n16_of {
    expression: "form.answer.unknown";
    resultType: "List";
    dependencies: ["form.answer.unknown"];
}

Binding traceLine_four_key_r {
    expression: "unknownInvariant";
    dependencies: ["unknownInvariant"];
}

Body traceLine4_n17 {
    form: ui::BodyForm.Call;
    call: traceLine4_n17_call;
}

Call traceLine4_n17_call {
    component: ui::kit::kitParagraph;
    arguments: [traceLine4_n17_a_id];
    slots: [traceLine4_n17_children];
}

Argument traceLine4_n17_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "unknown";
}

SlotFill traceLine4_n17_children {
    slot: "children";
    content: [traceLine4_n17_text];
}

Body traceLine4_n17_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n17_runs;
}

TextRuns traceLine4_n17_runs {
    runs: [traceLine4_n17_r0, traceLine4_n17_r1];
}

Run traceLine4_n17_r0 {
    form: ui::RunForm.Literal;
    literal: "Leaves unknown ";
}

Run traceLine4_n17_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n17_r1_v;
}

Binding traceLine4_n17_r1_v {
    expression: "unknownInvariant";
    dependencies: ["unknownInvariant"];
}

Body traceLine4_n18 {
    form: ui::BodyForm.Repeat;
    repeat: traceLine4_n18_repeat;
}

Repeat traceLine4_n18_repeat {
    collection: traceLine4_n18_of;
    item: "openInvariant";
    key: traceLine_four_key_t;
    body: traceLine4_n19;
}

Binding traceLine4_n18_of {
    expression: "form.answer.open";
    resultType: "List";
    dependencies: ["form.answer.open"];
}

Binding traceLine_four_key_t {
    expression: "openInvariant";
    dependencies: ["openInvariant"];
}

Body traceLine4_n19 {
    form: ui::BodyForm.Call;
    call: traceLine4_n19_call;
}

Call traceLine4_n19_call {
    component: ui::kit::kitParagraph;
    arguments: [traceLine4_n19_a_id];
    slots: [traceLine4_n19_children];
}

Argument traceLine4_n19_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "open";
}

SlotFill traceLine4_n19_children {
    slot: "children";
    content: [traceLine4_n19_text];
}

Body traceLine4_n19_text {
    form: ui::BodyForm.TextRuns;
    runs: traceLine4_n19_runs;
}

TextRuns traceLine4_n19_runs {
    runs: [traceLine4_n19_r0, traceLine4_n19_r1];
}

Run traceLine4_n19_r0 {
    form: ui::RunForm.Literal;
    literal: "Leaves open ";
}

Run traceLine4_n19_r1 {
    form: ui::RunForm.Binding;
    binding: traceLine4_n19_r1_v;
}

Binding traceLine4_n19_r1_v {
    expression: "openInvariant";
    dependencies: ["openInvariant"];
}
