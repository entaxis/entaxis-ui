spec 0.3

package ui::kit;

use ui;

// The quantities a level rolls up over its parts, as a table - each with its value here, the budget of the level above, and whether it stays within it, as a badge.
Component kitRollUpTable {
    symbol: "RollUpTable";
    parameters: [kitRollUpTable_p_id, kitRollUpTable_p_label, kitRollUpTable_p_quantities, kitRollUpTable_p_quantityHeading, kitRollUpTable_p_valueHeading, kitRollUpTable_p_budgetHeading, kitRollUpTable_p_withinHeading, kitRollUpTable_p_withinLabel, kitRollUpTable_p_overLabel, kitRollUpTable_p_emptyMessage];
    body: kitRollUpTable_n0;
}

Parameter kitRollUpTable_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRollUpTable_p_label {
    name: "label";
    valueType: "Option<Text>";
}

Parameter kitRollUpTable_p_quantities {
    name: "quantities";
    valueType: "List<ui::RolledUp>";
}

Parameter kitRollUpTable_p_quantityHeading {
    name: "quantityHeading";
    valueType: "Text";
    default: "Quantity";
}

Parameter kitRollUpTable_p_valueHeading {
    name: "valueHeading";
    valueType: "Text";
    default: "Here";
}

Parameter kitRollUpTable_p_budgetHeading {
    name: "budgetHeading";
    valueType: "Text";
    default: "Budget above";
}

Parameter kitRollUpTable_p_withinHeading {
    name: "withinHeading";
    valueType: "Text";
    default: "Held";
}

Parameter kitRollUpTable_p_withinLabel {
    name: "withinLabel";
    valueType: "Text";
    default: "within";
}

Parameter kitRollUpTable_p_overLabel {
    name: "overLabel";
    valueType: "Text";
    default: "over";
}

Parameter kitRollUpTable_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "Nothing is rolled up";
}

Body kitRollUpTable_n0 {
    form: ui::BodyForm.Element;
    element: kitRollUpTable_n0_el;
}

Element kitRollUpTable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Table;
    anchor: kitRollUpTable_n0_id;
    semantics: kitRollUpTable_n0_sem;
    children: [kitRollUpTable_n1, kitRollUpTable_n6];
}

Binding kitRollUpTable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Semantics kitRollUpTable_n0_sem {
    label: kitRollUpTable_n0_label;
    messages: [kitRollUpTable_n0_emptyMessage];
}

MessageText kitRollUpTable_n0_emptyMessage {
    code: "empty";
    text: kitRollUpTable_n0_emptyMessage_text;
}

TextRuns kitRollUpTable_n0_emptyMessage_text {
    runs: [kitRollUpTable_n0_emptyMessage_text_r0];
}

Run kitRollUpTable_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n0_emptyMessage_text_r0_v;
}

Binding kitRollUpTable_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

TextRuns kitRollUpTable_n0_label {
    runs: [kitRollUpTable_n0_label_r0];
}

Run kitRollUpTable_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n0_label_r0_v;
}

Binding kitRollUpTable_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitRollUpTable_n1 {
    form: ui::BodyForm.Element;
    element: kitRollUpTable_n1_el;
}

Element kitRollUpTable_n1_el {
    id: "head";
    kind: ui::ElementKind.TableRow;
    children: [kitRollUpTable_n2, kitRollUpTable_n3, kitRollUpTable_n4, kitRollUpTable_n5];
}

Body kitRollUpTable_n2 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n2_call;
}

Call kitRollUpTable_n2_call {
    component: kitTableHeader;
    arguments: [kitRollUpTable_n2_a_id];
    slots: [kitRollUpTable_n2_children];
}

Argument kitRollUpTable_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "quantity";
}

SlotFill kitRollUpTable_n2_children {
    slot: "children";
    content: [kitRollUpTable_n2_text];
}

Body kitRollUpTable_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n2_runs;
}

TextRuns kitRollUpTable_n2_runs {
    runs: [kitRollUpTable_n2_r0];
}

Run kitRollUpTable_n2_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n2_r0_v;
}

Binding kitRollUpTable_n2_r0_v {
    expression: "quantityHeading";
    dependencies: ["quantityHeading"];
}

Body kitRollUpTable_n3 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n3_call;
}

Call kitRollUpTable_n3_call {
    component: kitTableHeader;
    arguments: [kitRollUpTable_n3_a_id];
    slots: [kitRollUpTable_n3_children];
}

Argument kitRollUpTable_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill kitRollUpTable_n3_children {
    slot: "children";
    content: [kitRollUpTable_n3_text];
}

Body kitRollUpTable_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n3_runs;
}

TextRuns kitRollUpTable_n3_runs {
    runs: [kitRollUpTable_n3_r0];
}

Run kitRollUpTable_n3_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n3_r0_v;
}

Binding kitRollUpTable_n3_r0_v {
    expression: "valueHeading";
    dependencies: ["valueHeading"];
}

Body kitRollUpTable_n4 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n4_call;
}

Call kitRollUpTable_n4_call {
    component: kitTableHeader;
    arguments: [kitRollUpTable_n4_a_id];
    slots: [kitRollUpTable_n4_children];
}

Argument kitRollUpTable_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "budget";
}

SlotFill kitRollUpTable_n4_children {
    slot: "children";
    content: [kitRollUpTable_n4_text];
}

Body kitRollUpTable_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n4_runs;
}

TextRuns kitRollUpTable_n4_runs {
    runs: [kitRollUpTable_n4_r0];
}

Run kitRollUpTable_n4_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n4_r0_v;
}

Binding kitRollUpTable_n4_r0_v {
    expression: "budgetHeading";
    dependencies: ["budgetHeading"];
}

Body kitRollUpTable_n5 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n5_call;
}

Call kitRollUpTable_n5_call {
    component: kitTableHeader;
    arguments: [kitRollUpTable_n5_a_id];
    slots: [kitRollUpTable_n5_children];
}

Argument kitRollUpTable_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "within";
}

SlotFill kitRollUpTable_n5_children {
    slot: "children";
    content: [kitRollUpTable_n5_text];
}

Body kitRollUpTable_n5_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n5_runs;
}

TextRuns kitRollUpTable_n5_runs {
    runs: [kitRollUpTable_n5_r0];
}

Run kitRollUpTable_n5_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n5_r0_v;
}

Binding kitRollUpTable_n5_r0_v {
    expression: "withinHeading";
    dependencies: ["withinHeading"];
}

Body kitRollUpTable_n6 {
    form: ui::BodyForm.Repeat;
    repeat: kitRollUpTable_n6_repeat;
}

Repeat kitRollUpTable_n6_repeat {
    collection: kitRollUpTable_n6_of;
    item: "q";
    key: kitRollUpTable_key_h;
    body: kitRollUpTable_n7;
}

Binding kitRollUpTable_n6_of {
    expression: "quantities";
    resultType: "List";
    dependencies: ["quantities"];
}

Binding kitRollUpTable_key_h {
    expression: "q.quantity";
    dependencies: ["q.quantity"];
}

Body kitRollUpTable_n7 {
    form: ui::BodyForm.Element;
    element: kitRollUpTable_n7_el;
}

Element kitRollUpTable_n7_el {
    id: "quantity";
    kind: ui::ElementKind.TableRow;
    children: [kitRollUpTable_n8, kitRollUpTable_n9, kitRollUpTable_n10, kitRollUpTable_n11];
}

Body kitRollUpTable_n8 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n8_call;
}

Call kitRollUpTable_n8_call {
    component: kitTableHeader;
    arguments: [kitRollUpTable_n8_a_id];
    slots: [kitRollUpTable_n8_children];
}

Argument kitRollUpTable_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill kitRollUpTable_n8_children {
    slot: "children";
    content: [kitRollUpTable_n8_text];
}

Body kitRollUpTable_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n8_runs;
}

TextRuns kitRollUpTable_n8_runs {
    runs: [kitRollUpTable_n8_r0];
}

Run kitRollUpTable_n8_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n8_r0_v;
}

Binding kitRollUpTable_n8_r0_v {
    expression: "q.quantity";
    dependencies: ["q.quantity"];
}

Body kitRollUpTable_n9 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n9_call;
}

Call kitRollUpTable_n9_call {
    component: kitTableCell;
    arguments: [kitRollUpTable_n9_a_id];
    slots: [kitRollUpTable_n9_children];
}

Argument kitRollUpTable_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill kitRollUpTable_n9_children {
    slot: "children";
    content: [kitRollUpTable_n9_text];
}

Body kitRollUpTable_n9_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n9_runs;
}

TextRuns kitRollUpTable_n9_runs {
    runs: [kitRollUpTable_n9_r0];
}

Run kitRollUpTable_n9_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n9_r0_v;
}

Binding kitRollUpTable_n9_r0_v {
    expression: "q.value.text";
    dependencies: ["q.value.text"];
}

Body kitRollUpTable_n10 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n10_call;
}

Call kitRollUpTable_n10_call {
    component: kitTableCell;
    arguments: [kitRollUpTable_n10_a_id];
    slots: [kitRollUpTable_n10_children];
}

Argument kitRollUpTable_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "budget";
}

SlotFill kitRollUpTable_n10_children {
    slot: "children";
    content: [kitRollUpTable_n10_text];
}

Body kitRollUpTable_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n10_runs;
}

TextRuns kitRollUpTable_n10_runs {
    runs: [kitRollUpTable_n10_r0];
}

Run kitRollUpTable_n10_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n10_r0_v;
}

Binding kitRollUpTable_n10_r0_v {
    expression: "q.budget.text";
    dependencies: ["q.budget.text"];
}

Body kitRollUpTable_n11 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n11_call;
}

Call kitRollUpTable_n11_call {
    component: kitTableCell;
    arguments: [kitRollUpTable_n11_a_id];
    slots: [kitRollUpTable_n11_children];
}

Argument kitRollUpTable_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "within";
}

SlotFill kitRollUpTable_n11_children {
    slot: "children";
    content: [kitRollUpTable_n12];
}

Body kitRollUpTable_n12 {
    form: ui::BodyForm.Choose;
    choose: kitRollUpTable_n12_choose;
}

Choose kitRollUpTable_n12_choose {
    predicate: kitRollUpTable_n12_test;
    thenBody: kitRollUpTable_n13;
    elseBody: kitRollUpTable_n14;
}

Binding kitRollUpTable_n12_test {
    expression: "q.within";
    resultType: "Bool";
    dependencies: ["q.within"];
}

Body kitRollUpTable_n13 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n13_call;
}

Call kitRollUpTable_n13_call {
    component: kitBadge;
    arguments: [kitRollUpTable_n13_a_id, kitRollUpTable_n13_a_tone];
    slots: [kitRollUpTable_n13_children];
}

Argument kitRollUpTable_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "held";
}

Argument kitRollUpTable_n13_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Literal;
    literal: "ok";
}

SlotFill kitRollUpTable_n13_children {
    slot: "children";
    content: [kitRollUpTable_n13_text];
}

Body kitRollUpTable_n13_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n13_runs;
}

TextRuns kitRollUpTable_n13_runs {
    runs: [kitRollUpTable_n13_r0];
}

Run kitRollUpTable_n13_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n13_r0_v;
}

Binding kitRollUpTable_n13_r0_v {
    expression: "withinLabel";
    dependencies: ["withinLabel"];
}

Body kitRollUpTable_n14 {
    form: ui::BodyForm.Call;
    call: kitRollUpTable_n14_call;
}

Call kitRollUpTable_n14_call {
    component: kitBadge;
    arguments: [kitRollUpTable_n14_a_id, kitRollUpTable_n14_a_tone];
    slots: [kitRollUpTable_n14_children];
}

Argument kitRollUpTable_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "over";
}

Argument kitRollUpTable_n14_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Literal;
    literal: "error";
}

SlotFill kitRollUpTable_n14_children {
    slot: "children";
    content: [kitRollUpTable_n14_text];
}

Body kitRollUpTable_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: kitRollUpTable_n14_runs;
}

TextRuns kitRollUpTable_n14_runs {
    runs: [kitRollUpTable_n14_r0];
}

Run kitRollUpTable_n14_r0 {
    form: ui::RunForm.Binding;
    binding: kitRollUpTable_n14_r0_v;
}

Binding kitRollUpTable_n14_r0_v {
    expression: "overLabel";
    dependencies: ["overLabel"];
}
