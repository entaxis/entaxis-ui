spec 0.3

package computed;

use ui;

// The progress a unit in Spec 0.3 computes; its stored values, a figure, a value that may be absent, the ranked list of the open gaps and a row for each gap with a computed column; and the figure and the text of a system of entaxis:systems/2.
Component progress {
    symbol: "Progress";
    parameters: [progress_p_progress, progress_p_effort];
    body: progress_n0;
}

Parameter progress_p_progress {
    name: "progress";
    valueType: "gov::Progress";
}

Parameter progress_p_effort {
    name: "effort";
    valueType: "work::Effort";
}

Body progress_n0 {
    form: ui::BodyForm.Call;
    call: progress_n0_call;
}

Call progress_n0_call {
    component: ui::kit::kitStack;
    arguments: [progress_n0_a_id];
    slots: [progress_n0_children];
}

Argument progress_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "progress";
}

SlotFill progress_n0_children {
    slot: "children";
    content: [progress_n1, progress_n2, progress_n3, progress_n4, progress_n5, progress_n8, progress_n11];
}

Body progress_n1 {
    form: ui::BodyForm.Call;
    call: progress_n1_call;
}

Call progress_n1_call {
    component: ui::kit::kitHeading;
    arguments: [progress_n1_a_id];
    slots: [progress_n1_children];
}

Argument progress_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

SlotFill progress_n1_children {
    slot: "children";
    content: [progress_n1_text];
}

Body progress_n1_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n1_runs;
}

TextRuns progress_n1_runs {
    runs: [progress_n1_r0];
}

Run progress_n1_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n1_r0_v;
}

Binding progress_n1_r0_v {
    expression: "progress.title";
    dependencies: ["progress.title"];
}

Body progress_n2 {
    form: ui::BodyForm.Call;
    call: progress_n2_call;
}

Call progress_n2_call {
    component: ui::kit::kitParagraph;
    arguments: [progress_n2_a_id];
    slots: [progress_n2_children];
}

Argument progress_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "plan";
}

SlotFill progress_n2_children {
    slot: "children";
    content: [progress_n2_text];
}

Body progress_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n2_runs;
}

TextRuns progress_n2_runs {
    runs: [progress_n2_r0, progress_n2_r1, progress_n2_r2, progress_n2_r3, progress_n2_r4, progress_n2_r5, progress_n2_r6, progress_n2_r7];
}

Run progress_n2_r0 {
    form: ui::RunForm.Literal;
    literal: "Share ";
}

Run progress_n2_r1 {
    form: ui::RunForm.Binding;
    binding: progress_n2_r1_v;
}

Binding progress_n2_r1_v {
    expression: "progress.share";
    dependencies: ["progress.share"];
}

Run progress_n2_r2 {
    form: ui::RunForm.Literal;
    literal: ", every ";
}

Run progress_n2_r3 {
    form: ui::RunForm.Binding;
    binding: progress_n2_r3_v;
}

Binding progress_n2_r3_v {
    expression: "progress.window";
    dependencies: ["progress.window"];
}

Run progress_n2_r4 {
    form: ui::RunForm.Literal;
    literal: ", frozen: ";
}

Run progress_n2_r5 {
    form: ui::RunForm.Binding;
    binding: progress_n2_r5_v;
}

Binding progress_n2_r5_v {
    expression: "progress.frozen";
    dependencies: ["progress.frozen"];
}

Run progress_n2_r6 {
    form: ui::RunForm.Literal;
    literal: ", in ";
}

Run progress_n2_r7 {
    form: ui::RunForm.Binding;
    binding: progress_n2_r7_v;
}

Binding progress_n2_r7_v {
    expression: "progress.phase";
    dependencies: ["progress.phase"];
}

Body progress_n3 {
    form: ui::BodyForm.Call;
    call: progress_n3_call;
}

Call progress_n3_call {
    component: ui::kit::kitParagraph;
    arguments: [progress_n3_a_id];
    slots: [progress_n3_children];
}

Argument progress_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "figures";
}

SlotFill progress_n3_children {
    slot: "children";
    content: [progress_n3_text];
}

Body progress_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n3_runs;
}

TextRuns progress_n3_runs {
    runs: [progress_n3_r0, progress_n3_r1, progress_n3_r2, progress_n3_r3];
}

Run progress_n3_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n3_r0_v;
}

Binding progress_n3_r0_v {
    expression: "progress.open";
    dependencies: ["progress.open"];
}

Run progress_n3_r1 {
    form: ui::RunForm.Literal;
    literal: " open, ";
}

Run progress_n3_r2 {
    form: ui::RunForm.Binding;
    binding: progress_n3_r2_v;
}

Binding progress_n3_r2_v {
    expression: "count(progress.next)";
    dependencies: ["progress.next"];
}

Run progress_n3_r3 {
    form: ui::RunForm.Literal;
    literal: " ranked";
}

Body progress_n4 {
    form: ui::BodyForm.Call;
    call: progress_n4_call;
}

Call progress_n4_call {
    component: ui::kit::kitParagraph;
    arguments: [progress_n4_a_id];
    slots: [progress_n4_children];
}

Argument progress_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "effort";
}

SlotFill progress_n4_children {
    slot: "children";
    content: [progress_n4_text];
}

Body progress_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n4_runs;
}

TextRuns progress_n4_runs {
    runs: [progress_n4_r0, progress_n4_r1, progress_n4_r2];
}

Run progress_n4_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n4_r0_v;
}

Binding progress_n4_r0_v {
    expression: "effort.total";
    dependencies: ["effort.total"];
}

Run progress_n4_r1 {
    form: ui::RunForm.Literal;
    literal: " hours by ";
}

Run progress_n4_r2 {
    form: ui::RunForm.Binding;
    binding: progress_n4_r2_v;
}

Binding progress_n4_r2_v {
    expression: "effort.names";
    dependencies: ["effort.names"];
}

Body progress_n5 {
    form: ui::BodyForm.Choose;
    choose: progress_n5_choose;
}

Choose progress_n5_choose {
    predicate: progress_n5_test;
    thenBody: progress_n6;
    elseBody: progress_n7;
}

Binding progress_n5_test {
    expression: "present(progress.blocked)";
    resultType: "Bool";
    dependencies: ["progress.blocked"];
}

Body progress_n6 {
    form: ui::BodyForm.Call;
    call: progress_n6_call;
}

Call progress_n6_call {
    component: ui::kit::kitParagraph;
    arguments: [progress_n6_a_id];
    slots: [progress_n6_children];
}

Argument progress_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "blocked";
}

SlotFill progress_n6_children {
    slot: "children";
    content: [progress_n6_text];
}

Body progress_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n6_runs;
}

TextRuns progress_n6_runs {
    runs: [progress_n6_r0, progress_n6_r1];
}

Run progress_n6_r0 {
    form: ui::RunForm.Literal;
    literal: "Blocked: ";
}

Run progress_n6_r1 {
    form: ui::RunForm.Binding;
    binding: progress_n6_r1_v;
}

Binding progress_n6_r1_v {
    expression: "progress.blocked.title";
    dependencies: ["progress.blocked.title"];
}

Body progress_n7 {
    form: ui::BodyForm.Call;
    call: progress_n7_call;
}

Call progress_n7_call {
    component: ui::kit::kitParagraph;
    arguments: [progress_n7_a_id];
    slots: [progress_n7_children];
}

Argument progress_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "free";
}

SlotFill progress_n7_children {
    slot: "children";
    content: [progress_n7_text];
}

Body progress_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n7_runs;
}

TextRuns progress_n7_runs {
    runs: [progress_n7_r0];
}

Run progress_n7_r0 {
    form: ui::RunForm.Literal;
    literal: "Nothing is blocked";
}

Body progress_n8 {
    form: ui::BodyForm.Call;
    call: progress_n8_call;
}

Call progress_n8_call {
    component: ui::kit::kitNumberedList;
    arguments: [progress_n8_a_id];
    slots: [progress_n8_children];
}

Argument progress_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "next";
}

SlotFill progress_n8_children {
    slot: "children";
    content: [progress_n9];
}

Body progress_n9 {
    form: ui::BodyForm.Repeat;
    repeat: progress_n9_repeat;
}

Repeat progress_n9_repeat {
    collection: progress_n9_of;
    item: "g";
    key: progress_key_k;
    body: progress_n10;
}

Binding progress_n9_of {
    expression: "progress.next";
    resultType: "List";
    dependencies: ["progress.next"];
}

Binding progress_key_k {
    expression: "g.id";
    dependencies: ["g.id"];
}

Body progress_n10 {
    form: ui::BodyForm.Call;
    call: progress_n10_call;
}

Call progress_n10_call {
    component: ui::kit::kitItem;
    arguments: [progress_n10_a_id];
    slots: [progress_n10_children];
}

Argument progress_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "gap";
}

SlotFill progress_n10_children {
    slot: "children";
    content: [progress_n10_text];
}

Body progress_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n10_runs;
}

TextRuns progress_n10_runs {
    runs: [progress_n10_r0];
}

Run progress_n10_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n10_r0_v;
}

Binding progress_n10_r0_v {
    expression: "g.title";
    dependencies: ["g.title"];
}

Body progress_n11 {
    form: ui::BodyForm.Call;
    call: progress_n11_call;
}

Call progress_n11_call {
    component: ui::kit::kitDataTable;
    arguments: [progress_n11_a_id];
    slots: [progress_n11_children];
}

Argument progress_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "rows";
}

SlotFill progress_n11_children {
    slot: "children";
    content: [progress_n12, progress_n13, progress_n21];
}

Body progress_n12 {
    form: ui::BodyForm.Call;
    call: progress_n12_call;
}

Call progress_n12_call {
    component: ui::kit::kitTableCaption;
    arguments: [progress_n12_a_id];
    slots: [progress_n12_children];
}

Argument progress_n12_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "caption";
}

SlotFill progress_n12_children {
    slot: "children";
    content: [progress_n12_text];
}

Body progress_n12_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n12_runs;
}

TextRuns progress_n12_runs {
    runs: [progress_n12_r0];
}

Run progress_n12_r0 {
    form: ui::RunForm.Literal;
    literal: "Gaps";
}

Body progress_n13 {
    form: ui::BodyForm.Element;
    element: progress_n13_el;
}

Element progress_n13_el {
    id: "head";
    kind: ui::ElementKind.TableRow;
    children: [progress_n14, progress_n15, progress_n16, progress_n17, progress_n18, progress_n19, progress_n20];
}

Body progress_n14 {
    form: ui::BodyForm.Call;
    call: progress_n14_call;
}

Call progress_n14_call {
    component: ui::kit::kitTableHeader;
    arguments: [progress_n14_a_id];
    slots: [progress_n14_children];
}

Argument progress_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

SlotFill progress_n14_children {
    slot: "children";
    content: [progress_n14_text];
}

Body progress_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n14_runs;
}

TextRuns progress_n14_runs {
    runs: [progress_n14_r0];
}

Run progress_n14_r0 {
    form: ui::RunForm.Literal;
    literal: "Gap";
}

Body progress_n15 {
    form: ui::BodyForm.Call;
    call: progress_n15_call;
}

Call progress_n15_call {
    component: ui::kit::kitTableHeader;
    arguments: [progress_n15_a_id];
    slots: [progress_n15_children];
}

Argument progress_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "owner";
}

SlotFill progress_n15_children {
    slot: "children";
    content: [progress_n15_text];
}

Body progress_n15_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n15_runs;
}

TextRuns progress_n15_runs {
    runs: [progress_n15_r0];
}

Run progress_n15_r0 {
    form: ui::RunForm.Literal;
    literal: "Owner";
}

Body progress_n16 {
    form: ui::BodyForm.Call;
    call: progress_n16_call;
}

Call progress_n16_call {
    component: ui::kit::kitTableHeader;
    arguments: [progress_n16_a_id];
    slots: [progress_n16_children];
}

Argument progress_n16_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "status";
}

SlotFill progress_n16_children {
    slot: "children";
    content: [progress_n16_text];
}

Body progress_n16_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n16_runs;
}

TextRuns progress_n16_runs {
    runs: [progress_n16_r0];
}

Run progress_n16_r0 {
    form: ui::RunForm.Literal;
    literal: "Status";
}

Body progress_n17 {
    form: ui::BodyForm.Call;
    call: progress_n17_call;
}

Call progress_n17_call {
    component: ui::kit::kitTableHeader;
    arguments: [progress_n17_a_id];
    slots: [progress_n17_children];
}

Argument progress_n17_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "weight";
}

SlotFill progress_n17_children {
    slot: "children";
    content: [progress_n17_text];
}

Body progress_n17_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n17_runs;
}

TextRuns progress_n17_runs {
    runs: [progress_n17_r0];
}

Run progress_n17_r0 {
    form: ui::RunForm.Literal;
    literal: "Weight";
}

Body progress_n18 {
    form: ui::BodyForm.Call;
    call: progress_n18_call;
}

Call progress_n18_call {
    component: ui::kit::kitTableHeader;
    arguments: [progress_n18_a_id];
    slots: [progress_n18_children];
}

Argument progress_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "needs";
}

SlotFill progress_n18_children {
    slot: "children";
    content: [progress_n18_text];
}

Body progress_n18_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n18_runs;
}

TextRuns progress_n18_runs {
    runs: [progress_n18_r0];
}

Run progress_n18_r0 {
    form: ui::RunForm.Literal;
    literal: "Needs";
}

Body progress_n19 {
    form: ui::BodyForm.Call;
    call: progress_n19_call;
}

Call progress_n19_call {
    component: ui::kit::kitTableHeader;
    arguments: [progress_n19_a_id];
    slots: [progress_n19_children];
}

Argument progress_n19_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "note";
}

SlotFill progress_n19_children {
    slot: "children";
    content: [progress_n19_text];
}

Body progress_n19_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n19_runs;
}

TextRuns progress_n19_runs {
    runs: [progress_n19_r0];
}

Run progress_n19_r0 {
    form: ui::RunForm.Literal;
    literal: "Note";
}

Body progress_n20 {
    form: ui::BodyForm.Call;
    call: progress_n20_call;
}

Call progress_n20_call {
    component: ui::kit::kitTableHeader;
    arguments: [progress_n20_a_id];
    slots: [progress_n20_children];
}

Argument progress_n20_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "ready";
}

SlotFill progress_n20_children {
    slot: "children";
    content: [progress_n20_text];
}

Body progress_n20_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n20_runs;
}

TextRuns progress_n20_runs {
    runs: [progress_n20_r0];
}

Run progress_n20_r0 {
    form: ui::RunForm.Literal;
    literal: "Ready";
}

Body progress_n21 {
    form: ui::BodyForm.Repeat;
    repeat: progress_n21_repeat;
}

Repeat progress_n21_repeat {
    collection: progress_n21_of;
    item: "r";
    keyBy: ui::RepeatKey.Index;
    body: progress_n22;
}

Binding progress_n21_of {
    expression: "progress.rows";
    resultType: "List";
    dependencies: ["progress.rows"];
}

Body progress_n22 {
    form: ui::BodyForm.Element;
    element: progress_n22_el;
}

Element progress_n22_el {
    id: "gap";
    kind: ui::ElementKind.TableRow;
    children: [progress_n23, progress_n24, progress_n25, progress_n26, progress_n27, progress_n28, progress_n29];
}

Body progress_n23 {
    form: ui::BodyForm.Call;
    call: progress_n23_call;
}

Call progress_n23_call {
    component: ui::kit::kitTableCell;
    arguments: [progress_n23_a_id];
    slots: [progress_n23_children];
}

Argument progress_n23_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

SlotFill progress_n23_children {
    slot: "children";
    content: [progress_n23_text];
}

Body progress_n23_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n23_runs;
}

TextRuns progress_n23_runs {
    runs: [progress_n23_r0];
}

Run progress_n23_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n23_r0_v;
}

Binding progress_n23_r0_v {
    expression: "r.gap.title";
    dependencies: ["r.gap.title"];
}

Body progress_n24 {
    form: ui::BodyForm.Call;
    call: progress_n24_call;
}

Call progress_n24_call {
    component: ui::kit::kitTableCell;
    arguments: [progress_n24_a_id];
    slots: [progress_n24_children];
}

Argument progress_n24_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "owner";
}

SlotFill progress_n24_children {
    slot: "children";
    content: [progress_n24_text];
}

Body progress_n24_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n24_runs;
}

TextRuns progress_n24_runs {
    runs: [progress_n24_r0];
}

Run progress_n24_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n24_r0_v;
}

Binding progress_n24_r0_v {
    expression: "r.gap.owner.name";
    dependencies: ["r.gap.owner.name"];
}

Body progress_n25 {
    form: ui::BodyForm.Call;
    call: progress_n25_call;
}

Call progress_n25_call {
    component: ui::kit::kitTableCell;
    arguments: [progress_n25_a_id];
    slots: [progress_n25_children];
}

Argument progress_n25_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "status";
}

SlotFill progress_n25_children {
    slot: "children";
    content: [progress_n25_text];
}

Body progress_n25_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n25_runs;
}

TextRuns progress_n25_runs {
    runs: [progress_n25_r0];
}

Run progress_n25_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n25_r0_v;
}

Binding progress_n25_r0_v {
    expression: "r.gap.status";
    dependencies: ["r.gap.status"];
}

Body progress_n26 {
    form: ui::BodyForm.Call;
    call: progress_n26_call;
}

Call progress_n26_call {
    component: ui::kit::kitTableCell;
    arguments: [progress_n26_a_id];
    slots: [progress_n26_children];
}

Argument progress_n26_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "weight";
}

SlotFill progress_n26_children {
    slot: "children";
    content: [progress_n26_text];
}

Body progress_n26_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n26_runs;
}

TextRuns progress_n26_runs {
    runs: [progress_n26_r0];
}

Run progress_n26_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n26_r0_v;
}

Binding progress_n26_r0_v {
    expression: "r.gap.weight";
    dependencies: ["r.gap.weight"];
}

Body progress_n27 {
    form: ui::BodyForm.Call;
    call: progress_n27_call;
}

Call progress_n27_call {
    component: ui::kit::kitTableCell;
    arguments: [progress_n27_a_id];
    slots: [progress_n27_children];
}

Argument progress_n27_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "needs";
}

SlotFill progress_n27_children {
    slot: "children";
    content: [progress_n27_text];
}

Body progress_n27_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n27_runs;
}

TextRuns progress_n27_runs {
    runs: [progress_n27_r0];
}

Run progress_n27_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n27_r0_v;
}

Binding progress_n27_r0_v {
    expression: "count(r.gap.needs)";
    dependencies: ["r.gap.needs"];
}

Body progress_n28 {
    form: ui::BodyForm.Call;
    call: progress_n28_call;
}

Call progress_n28_call {
    component: ui::kit::kitTableCell;
    arguments: [progress_n28_a_id];
    slots: [progress_n28_children];
}

Argument progress_n28_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "note";
}

SlotFill progress_n28_children {
    slot: "children";
    content: [progress_n28_text];
}

Body progress_n28_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n28_runs;
}

TextRuns progress_n28_runs {
    runs: [progress_n28_r0];
}

Run progress_n28_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n28_r0_v;
}

Binding progress_n28_r0_v {
    expression: "r.gap.note";
    dependencies: ["r.gap.note"];
}

Body progress_n29 {
    form: ui::BodyForm.Call;
    call: progress_n29_call;
}

Call progress_n29_call {
    component: ui::kit::kitTableCell;
    arguments: [progress_n29_a_id];
    slots: [progress_n29_children];
}

Argument progress_n29_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "ready";
}

SlotFill progress_n29_children {
    slot: "children";
    content: [progress_n29_text];
}

Body progress_n29_text {
    form: ui::BodyForm.TextRuns;
    runs: progress_n29_runs;
}

TextRuns progress_n29_runs {
    runs: [progress_n29_r0];
}

Run progress_n29_r0 {
    form: ui::RunForm.Binding;
    binding: progress_n29_r0_v;
}

Binding progress_n29_r0_v {
    expression: "r.ready";
    dependencies: ["r.ready"];
}
