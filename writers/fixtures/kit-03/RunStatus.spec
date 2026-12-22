spec 0.3

package ui::kit;

use ui;

// The phase of a run in the page as a badge, toned by the phase, running as ok and failed as an error; its exit status once it has ended, after exitLabel; and the requirement keys its host admitted open, after openLabel, when there are any.
Component kitRunStatus {
    symbol: "RunStatus";
    parameters: [kitRunStatus_p_id, kitRunStatus_p_run, kitRunStatus_p_exitLabel, kitRunStatus_p_openLabel];
    body: kitRunStatus_n0;
}

Parameter kitRunStatus_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRunStatus_p_run {
    name: "run";
    valueType: "ui::RunState";
}

Parameter kitRunStatus_p_exitLabel {
    name: "exitLabel";
    valueType: "Text";
    default: "exit";
}

Parameter kitRunStatus_p_openLabel {
    name: "openLabel";
    valueType: "Text";
    default: "admitted open:";
}

Body kitRunStatus_n0 {
    form: ui::BodyForm.Element;
    element: kitRunStatus_n0_el;
}

Element kitRunStatus_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitRunStatus_n0_id;
    appearance: kitRunStatus_n0_app;
    semantics: kitRunStatus_n0_sem;
    children: [kitRunStatus_n1, kitRunStatus_n2, kitRunStatus_n4];
}

Binding kitRunStatus_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitRunStatus_n0_app {
    variant: kitRunStatus_n0_variant;
}

TextRuns kitRunStatus_n0_variant {
    runs: [kitRunStatus_n0_variant_r0];
}

Run kitRunStatus_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-inline";
}

Semantics kitRunStatus_n0_sem {
    role: ui::Role.Group;
}

Body kitRunStatus_n1 {
    form: ui::BodyForm.Call;
    call: kitRunStatus_n1_call;
}

Call kitRunStatus_n1_call {
    component: kitBadge;
    arguments: [kitRunStatus_n1_a_id, kitRunStatus_n1_a_tone, kitRunStatus_n1_a_tones];
    slots: [kitRunStatus_n1_children];
}

Argument kitRunStatus_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "phase";
}

Argument kitRunStatus_n1_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Binding;
    value: kitRunStatus_n1_a_tone_v;
}

Binding kitRunStatus_n1_a_tone_v {
    expression: "run.phase";
    dependencies: ["run.phase"];
}

Argument kitRunStatus_n1_a_tones {
    parameter: "tones";
    form: ui::ArgumentForm.Literal;
    literal: "Running=ok, Failed=error, *=neutral";
}

SlotFill kitRunStatus_n1_children {
    slot: "children";
    content: [kitRunStatus_n1_text];
}

Body kitRunStatus_n1_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRunStatus_n1_runs;
}

TextRuns kitRunStatus_n1_runs {
    runs: [kitRunStatus_n1_r0];
}

Run kitRunStatus_n1_r0 {
    form: ui::RunForm.Binding;
    binding: kitRunStatus_n1_r0_v;
}

Binding kitRunStatus_n1_r0_v {
    expression: "run.phase";
    dependencies: ["run.phase"];
}

Body kitRunStatus_n2 {
    form: ui::BodyForm.Choose;
    choose: kitRunStatus_n2_choose;
}

Choose kitRunStatus_n2_choose {
    predicate: kitRunStatus_n2_test;
    thenBody: kitRunStatus_n3;
}

Binding kitRunStatus_n2_test {
    expression: "run.phase == Ended";
    resultType: "Bool";
    dependencies: ["run.phase"];
}

Body kitRunStatus_n3 {
    form: ui::BodyForm.Call;
    call: kitRunStatus_n3_call;
}

Call kitRunStatus_n3_call {
    component: kitLabel;
    arguments: [kitRunStatus_n3_a_id];
    slots: [kitRunStatus_n3_children];
}

Argument kitRunStatus_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "exit";
}

SlotFill kitRunStatus_n3_children {
    slot: "children";
    content: [kitRunStatus_n3_text];
}

Body kitRunStatus_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRunStatus_n3_runs;
}

TextRuns kitRunStatus_n3_runs {
    runs: [kitRunStatus_n3_r0, kitRunStatus_n3_r1, kitRunStatus_n3_r2];
}

Run kitRunStatus_n3_r0 {
    form: ui::RunForm.Binding;
    binding: kitRunStatus_n3_r0_v;
}

Binding kitRunStatus_n3_r0_v {
    expression: "exitLabel";
    dependencies: ["exitLabel"];
}

Run kitRunStatus_n3_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitRunStatus_n3_r2 {
    form: ui::RunForm.Binding;
    binding: kitRunStatus_n3_r2_v;
}

Binding kitRunStatus_n3_r2_v {
    expression: "run.status";
    dependencies: ["run.status"];
}

Body kitRunStatus_n4 {
    form: ui::BodyForm.Choose;
    choose: kitRunStatus_n4_choose;
}

Choose kitRunStatus_n4_choose {
    predicate: kitRunStatus_n4_test;
    thenBody: kitRunStatus_n5;
}

Binding kitRunStatus_n4_test {
    expression: "count(run.open) > 0";
    resultType: "Bool";
    dependencies: ["run.open"];
}

Body kitRunStatus_n5 {
    form: ui::BodyForm.Call;
    call: kitRunStatus_n5_call;
}

Call kitRunStatus_n5_call {
    component: kitLabel;
    arguments: [kitRunStatus_n5_a_id];
    slots: [kitRunStatus_n5_children];
}

Argument kitRunStatus_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "open";
}

SlotFill kitRunStatus_n5_children {
    slot: "children";
    content: [kitRunStatus_n5_text];
}

Body kitRunStatus_n5_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRunStatus_n5_runs;
}

TextRuns kitRunStatus_n5_runs {
    runs: [kitRunStatus_n5_r0, kitRunStatus_n5_r1, kitRunStatus_n5_r2];
}

Run kitRunStatus_n5_r0 {
    form: ui::RunForm.Binding;
    binding: kitRunStatus_n5_r0_v;
}

Binding kitRunStatus_n5_r0_v {
    expression: "openLabel";
    dependencies: ["openLabel"];
}

Run kitRunStatus_n5_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitRunStatus_n5_r2 {
    form: ui::RunForm.Binding;
    binding: kitRunStatus_n5_r2_v;
}

Binding kitRunStatus_n5_r2_v {
    expression: "run.open";
    dependencies: ["run.open"];
}
