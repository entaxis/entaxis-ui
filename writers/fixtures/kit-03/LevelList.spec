spec 0.3

package ui::kit;

use ui;

// The levels of a model as a numbered list, one entry for each in the order the page names them - the level it gives itself, the name of its system, the system it refines and the part of it, and how much it holds, with what it adds to the level above.
Component kitLevelList {
    symbol: "LevelList";
    parameters: [kitLevelList_p_id, kitLevelList_p_levels, kitLevelList_p_levelLabel, kitLevelList_p_refinesLabel, kitLevelList_p_partLabel, kitLevelList_p_detailLabel, kitLevelList_p_addedLabel];
    body: kitLevelList_n0;
}

Parameter kitLevelList_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitLevelList_p_levels {
    name: "levels";
    valueType: "List<ui::Level>";
}

Parameter kitLevelList_p_levelLabel {
    name: "levelLabel";
    valueType: "Text";
    default: "Level";
}

Parameter kitLevelList_p_refinesLabel {
    name: "refinesLabel";
    valueType: "Text";
    default: "refines";
}

Parameter kitLevelList_p_partLabel {
    name: "partLabel";
    valueType: "Text";
    default: "part";
}

Parameter kitLevelList_p_detailLabel {
    name: "detailLabel";
    valueType: "Text";
    default: "Detail:";
}

Parameter kitLevelList_p_addedLabel {
    name: "addedLabel";
    valueType: "Text";
    default: "over the level above:";
}

Body kitLevelList_n0 {
    form: ui::BodyForm.Element;
    element: kitLevelList_n0_el;
}

Element kitLevelList_n0_el {
    id: "n0";
    kind: ui::ElementKind.OrderedList;
    anchor: kitLevelList_n0_id;
    children: [kitLevelList_n1];
}

Binding kitLevelList_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitLevelList_n1 {
    form: ui::BodyForm.Repeat;
    repeat: kitLevelList_n1_repeat;
}

Repeat kitLevelList_n1_repeat {
    collection: kitLevelList_n1_of;
    item: "l";
    key: kitLevelList_key_c;
    body: kitLevelList_n2;
}

Binding kitLevelList_n1_of {
    expression: "levels";
    resultType: "List";
    dependencies: ["levels"];
}

Binding kitLevelList_key_c {
    expression: "l.key";
    dependencies: ["l.key"];
}

Body kitLevelList_n2 {
    form: ui::BodyForm.Call;
    call: kitLevelList_n2_call;
}

Call kitLevelList_n2_call {
    component: kitItem;
    arguments: [kitLevelList_n2_a_id];
    slots: [kitLevelList_n2_children];
}

Argument kitLevelList_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "level";
}

SlotFill kitLevelList_n2_children {
    slot: "children";
    content: [kitLevelList_n3, kitLevelList_n4, kitLevelList_n5, kitLevelList_n7, kitLevelList_n9];
}

Body kitLevelList_n3 {
    form: ui::BodyForm.Call;
    call: kitLevelList_n3_call;
}

Call kitLevelList_n3_call {
    component: kitLabel;
    arguments: [kitLevelList_n3_a_id];
    slots: [kitLevelList_n3_children];
}

Argument kitLevelList_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "number";
}

SlotFill kitLevelList_n3_children {
    slot: "children";
    content: [kitLevelList_n3_text];
}

Body kitLevelList_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: kitLevelList_n3_runs;
}

TextRuns kitLevelList_n3_runs {
    runs: [kitLevelList_n3_r0, kitLevelList_n3_r1, kitLevelList_n3_r2];
}

Run kitLevelList_n3_r0 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n3_r0_v;
}

Binding kitLevelList_n3_r0_v {
    expression: "levelLabel";
    dependencies: ["levelLabel"];
}

Run kitLevelList_n3_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitLevelList_n3_r2 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n3_r2_v;
}

Binding kitLevelList_n3_r2_v {
    expression: "l.level";
    dependencies: ["l.level"];
}

Body kitLevelList_n4 {
    form: ui::BodyForm.Call;
    call: kitLevelList_n4_call;
}

Call kitLevelList_n4_call {
    component: kitParagraph;
    arguments: [kitLevelList_n4_a_id];
    slots: [kitLevelList_n4_children];
}

Argument kitLevelList_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill kitLevelList_n4_children {
    slot: "children";
    content: [kitLevelList_n4_text];
}

Body kitLevelList_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: kitLevelList_n4_runs;
}

TextRuns kitLevelList_n4_runs {
    runs: [kitLevelList_n4_r0];
}

Run kitLevelList_n4_r0 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n4_r0_v;
}

Binding kitLevelList_n4_r0_v {
    expression: "l.system.name";
    dependencies: ["l.system.name"];
}

Body kitLevelList_n5 {
    form: ui::BodyForm.Choose;
    choose: kitLevelList_n5_choose;
}

Choose kitLevelList_n5_choose {
    predicate: kitLevelList_n5_test;
    thenBody: kitLevelList_n6;
}

Binding kitLevelList_n5_test {
    expression: "present(l.refines)";
    resultType: "Bool";
    dependencies: ["l.refines"];
}

Body kitLevelList_n6 {
    form: ui::BodyForm.Call;
    call: kitLevelList_n6_call;
}

Call kitLevelList_n6_call {
    component: kitParagraph;
    arguments: [kitLevelList_n6_a_id];
    slots: [kitLevelList_n6_children];
}

Argument kitLevelList_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refines";
}

SlotFill kitLevelList_n6_children {
    slot: "children";
    content: [kitLevelList_n6_text];
}

Body kitLevelList_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: kitLevelList_n6_runs;
}

TextRuns kitLevelList_n6_runs {
    runs: [kitLevelList_n6_r0, kitLevelList_n6_r1, kitLevelList_n6_r2];
}

Run kitLevelList_n6_r0 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n6_r0_v;
}

Binding kitLevelList_n6_r0_v {
    expression: "refinesLabel";
    dependencies: ["refinesLabel"];
}

Run kitLevelList_n6_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitLevelList_n6_r2 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n6_r2_v;
}

Binding kitLevelList_n6_r2_v {
    expression: "l.refines";
    dependencies: ["l.refines"];
}

Body kitLevelList_n7 {
    form: ui::BodyForm.Choose;
    choose: kitLevelList_n7_choose;
}

Choose kitLevelList_n7_choose {
    predicate: kitLevelList_n7_test;
    thenBody: kitLevelList_n8;
}

Binding kitLevelList_n7_test {
    expression: "present(l.part)";
    resultType: "Bool";
    dependencies: ["l.part"];
}

Body kitLevelList_n8 {
    form: ui::BodyForm.Call;
    call: kitLevelList_n8_call;
}

Call kitLevelList_n8_call {
    component: kitParagraph;
    arguments: [kitLevelList_n8_a_id];
    slots: [kitLevelList_n8_children];
}

Argument kitLevelList_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "part";
}

SlotFill kitLevelList_n8_children {
    slot: "children";
    content: [kitLevelList_n8_text];
}

Body kitLevelList_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: kitLevelList_n8_runs;
}

TextRuns kitLevelList_n8_runs {
    runs: [kitLevelList_n8_r0, kitLevelList_n8_r1, kitLevelList_n8_r2];
}

Run kitLevelList_n8_r0 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n8_r0_v;
}

Binding kitLevelList_n8_r0_v {
    expression: "partLabel";
    dependencies: ["partLabel"];
}

Run kitLevelList_n8_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitLevelList_n8_r2 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n8_r2_v;
}

Binding kitLevelList_n8_r2_v {
    expression: "l.part";
    dependencies: ["l.part"];
}

Body kitLevelList_n9 {
    form: ui::BodyForm.Choose;
    choose: kitLevelList_n9_choose;
}

Choose kitLevelList_n9_choose {
    predicate: kitLevelList_n9_test;
    thenBody: kitLevelList_n10;
    elseBody: kitLevelList_n11;
}

Binding kitLevelList_n9_test {
    expression: "present(l.increase)";
    resultType: "Bool";
    dependencies: ["l.increase"];
}

Body kitLevelList_n10 {
    form: ui::BodyForm.Call;
    call: kitLevelList_n10_call;
}

Call kitLevelList_n10_call {
    component: kitParagraph;
    arguments: [kitLevelList_n10_a_id];
    slots: [kitLevelList_n10_children];
}

Argument kitLevelList_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "detail";
}

SlotFill kitLevelList_n10_children {
    slot: "children";
    content: [kitLevelList_n10_text];
}

Body kitLevelList_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: kitLevelList_n10_runs;
}

TextRuns kitLevelList_n10_runs {
    runs: [kitLevelList_n10_r0, kitLevelList_n10_r1, kitLevelList_n10_r2, kitLevelList_n10_r3, kitLevelList_n10_r4, kitLevelList_n10_r5, kitLevelList_n10_r6];
}

Run kitLevelList_n10_r0 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n10_r0_v;
}

Binding kitLevelList_n10_r0_v {
    expression: "detailLabel";
    dependencies: ["detailLabel"];
}

Run kitLevelList_n10_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitLevelList_n10_r2 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n10_r2_v;
}

Binding kitLevelList_n10_r2_v {
    expression: "l.fidelity.detail";
    dependencies: ["l.fidelity.detail"];
}

Run kitLevelList_n10_r3 {
    form: ui::RunForm.Literal;
    literal: ", ";
}

Run kitLevelList_n10_r4 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n10_r4_v;
}

Binding kitLevelList_n10_r4_v {
    expression: "addedLabel";
    dependencies: ["addedLabel"];
}

Run kitLevelList_n10_r5 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitLevelList_n10_r6 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n10_r6_v;
}

Binding kitLevelList_n10_r6_v {
    expression: "l.increase.detail";
    dependencies: ["l.increase.detail"];
}

Body kitLevelList_n11 {
    form: ui::BodyForm.Call;
    call: kitLevelList_n11_call;
}

Call kitLevelList_n11_call {
    component: kitParagraph;
    arguments: [kitLevelList_n11_a_id];
    slots: [kitLevelList_n11_children];
}

Argument kitLevelList_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "own";
}

SlotFill kitLevelList_n11_children {
    slot: "children";
    content: [kitLevelList_n11_text];
}

Body kitLevelList_n11_text {
    form: ui::BodyForm.TextRuns;
    runs: kitLevelList_n11_runs;
}

TextRuns kitLevelList_n11_runs {
    runs: [kitLevelList_n11_r0, kitLevelList_n11_r1, kitLevelList_n11_r2];
}

Run kitLevelList_n11_r0 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n11_r0_v;
}

Binding kitLevelList_n11_r0_v {
    expression: "detailLabel";
    dependencies: ["detailLabel"];
}

Run kitLevelList_n11_r1 {
    form: ui::RunForm.Literal;
    literal: " ";
}

Run kitLevelList_n11_r2 {
    form: ui::RunForm.Binding;
    binding: kitLevelList_n11_r2_v;
}

Binding kitLevelList_n11_r2_v {
    expression: "l.fidelity.detail";
    dependencies: ["l.fidelity.detail"];
}
