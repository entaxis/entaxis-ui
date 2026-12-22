spec 0.3

package ui::kit;

use ui;

// The lines a run in the page wrote, oldest first, each toned by its stream, in a scrolling log that keeps its end in view and announces new lines; above them, the count of the lines dropped past the run's keep, named by droppedLabel.
Component kitRunLog {
    symbol: "RunLog";
    parameters: [kitRunLog_p_id, kitRunLog_p_label, kitRunLog_p_lines, kitRunLog_p_dropped, kitRunLog_p_droppedLabel];
    body: kitRunLog_n0;
}

Parameter kitRunLog_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRunLog_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitRunLog_p_lines {
    name: "lines";
    valueType: "List<ui::OutputLine>";
}

Parameter kitRunLog_p_dropped {
    name: "dropped";
    valueType: "Natural";
}

Parameter kitRunLog_p_droppedLabel {
    name: "droppedLabel";
    valueType: "Text";
    default: "earlier lines dropped";
}

Body kitRunLog_n0 {
    form: ui::BodyForm.Element;
    element: kitRunLog_n0_el;
}

Element kitRunLog_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitRunLog_n0_id;
    appearance: kitRunLog_n0_app;
    semantics: kitRunLog_n0_sem;
    children: [kitRunLog_n1, kitRunLog_n3];
}

Binding kitRunLog_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitRunLog_n0_app {
    variant: kitRunLog_n0_variant;
}

TextRuns kitRunLog_n0_variant {
    runs: [kitRunLog_n0_variant_r0];
}

Run kitRunLog_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-run";
}

Semantics kitRunLog_n0_sem {
    role: ui::Role.Group;
}

Body kitRunLog_n1 {
    form: ui::BodyForm.Choose;
    choose: kitRunLog_n1_choose;
}

Choose kitRunLog_n1_choose {
    predicate: kitRunLog_n1_test;
    thenBody: kitRunLog_n2;
}

Binding kitRunLog_n1_test {
    expression: "dropped > 0";
    resultType: "Bool";
    dependencies: ["dropped"];
}

Body kitRunLog_n2 {
    form: ui::BodyForm.Call;
    call: kitRunLog_n2_call;
}

Call kitRunLog_n2_call {
    component: kitLabel;
    arguments: [kitRunLog_n2_a_id];
    slots: [kitRunLog_n2_children];
}

Argument kitRunLog_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "dropped";
}

SlotFill kitRunLog_n2_children {
    slot: "children";
    content: [kitRunLog_n2_text];
}

Body kitRunLog_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRunLog_n2_runs;
}

TextRuns kitRunLog_n2_runs {
    runs: [kitRunLog_n2_r0, kitRunLog_n2_r1, kitRunLog_n2_r2];
}

Run kitRunLog_n2_r0 {
    form: ui::RunForm.Binding;
    binding: kitRunLog_n2_r0_v;
}

Binding kitRunLog_n2_r0_v {
    expression: "dropped";
    dependencies: ["dropped"];
}

Run kitRunLog_n2_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitRunLog_n2_r2 {
    form: ui::RunForm.Binding;
    binding: kitRunLog_n2_r2_v;
}

Binding kitRunLog_n2_r2_v {
    expression: "droppedLabel";
    dependencies: ["droppedLabel"];
}

Body kitRunLog_n3 {
    form: ui::BodyForm.Element;
    element: kitRunLog_n3_el;
}

Element kitRunLog_n3_el {
    id: "log";
    kind: ui::ElementKind.Column;
    appearance: kitRunLog_n3_app;
    semantics: kitRunLog_n3_sem;
    children: [kitRunLog_n4];
}

Appearance kitRunLog_n3_app {
    variant: kitRunLog_n3_variant;
}

TextRuns kitRunLog_n3_variant {
    runs: [kitRunLog_n3_variant_r0];
}

Run kitRunLog_n3_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-run-log";
}

Semantics kitRunLog_n3_sem {
    role: ui::Role.Log;
    label: kitRunLog_n3_label;
}

TextRuns kitRunLog_n3_label {
    runs: [kitRunLog_n3_label_r0];
}

Run kitRunLog_n3_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitRunLog_n3_label_r0_v;
}

Binding kitRunLog_n3_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitRunLog_n4 {
    form: ui::BodyForm.Element;
    element: kitRunLog_n4_el;
}

Element kitRunLog_n4_el {
    id: "lines";
    kind: ui::ElementKind.Column;
    appearance: kitRunLog_n4_app;
    semantics: kitRunLog_n4_sem;
    children: [kitRunLog_n5];
}

Appearance kitRunLog_n4_app {
    variant: kitRunLog_n4_variant;
}

TextRuns kitRunLog_n4_variant {
    runs: [kitRunLog_n4_variant_r0];
}

Run kitRunLog_n4_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-run-lines";
}

Semantics kitRunLog_n4_sem {
    role: ui::Role.Group;
}

Body kitRunLog_n5 {
    form: ui::BodyForm.Repeat;
    repeat: kitRunLog_n5_repeat;
}

Repeat kitRunLog_n5_repeat {
    collection: kitRunLog_n5_of;
    item: "line";
    key: kitRunLog_key_g;
    body: kitRunLog_n6;
}

Binding kitRunLog_n5_of {
    expression: "lines";
    resultType: "List";
    dependencies: ["lines"];
}

Binding kitRunLog_key_g {
    expression: "line.seq";
    dependencies: ["line.seq"];
}

Body kitRunLog_n6 {
    form: ui::BodyForm.Call;
    call: kitRunLog_n6_call;
}

Call kitRunLog_n6_call {
    component: kitRunLine;
    arguments: [kitRunLog_n6_a_id, kitRunLog_n6_a_stream];
    slots: [kitRunLog_n6_children];
}

Argument kitRunLog_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "line";
}

Argument kitRunLog_n6_a_stream {
    parameter: "stream";
    form: ui::ArgumentForm.Binding;
    value: kitRunLog_n6_a_stream_v;
}

Binding kitRunLog_n6_a_stream_v {
    expression: "line.stream";
    dependencies: ["line.stream"];
}

SlotFill kitRunLog_n6_children {
    slot: "children";
    content: [kitRunLog_n6_text];
}

Body kitRunLog_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRunLog_n6_runs;
}

TextRuns kitRunLog_n6_runs {
    runs: [kitRunLog_n6_r0];
}

Run kitRunLog_n6_r0 {
    form: ui::RunForm.Binding;
    binding: kitRunLog_n6_r0_v;
}

Binding kitRunLog_n6_r0_v {
    expression: "line.text";
    dependencies: ["line.text"];
}
