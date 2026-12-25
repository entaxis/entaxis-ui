spec 0.3

package ui::kit;

use ui;

// The quantities of the level above that a level derives again from its own parts, as a table - each with the value it derives, the value declared above, and the difference between them as a badge, toned by whether it stays within the bound of the level. Where the declared value is 0 the difference has no share, and noShareLabel stands there.
Component kitDerivedTable {
    symbol: "DerivedTable";
    parameters: [kitDerivedTable_p_id, kitDerivedTable_p_label, kitDerivedTable_p_quantities, kitDerivedTable_p_quantityHeading, kitDerivedTable_p_derivedHeading, kitDerivedTable_p_declaredHeading, kitDerivedTable_p_errorHeading, kitDerivedTable_p_noShareLabel, kitDerivedTable_p_emptyMessage];
    body: kitDerivedTable_n0;
}

Parameter kitDerivedTable_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitDerivedTable_p_label {
    name: "label";
    valueType: "Option<Text>";
}

Parameter kitDerivedTable_p_quantities {
    name: "quantities";
    valueType: "List<ui::Abstracted>";
}

Parameter kitDerivedTable_p_quantityHeading {
    name: "quantityHeading";
    valueType: "Text";
    default: "Quantity above";
}

Parameter kitDerivedTable_p_derivedHeading {
    name: "derivedHeading";
    valueType: "Text";
    default: "Derived";
}

Parameter kitDerivedTable_p_declaredHeading {
    name: "declaredHeading";
    valueType: "Text";
    default: "Declared";
}

Parameter kitDerivedTable_p_errorHeading {
    name: "errorHeading";
    valueType: "Text";
    default: "Difference";
}

Parameter kitDerivedTable_p_noShareLabel {
    name: "noShareLabel";
    valueType: "Text";
    default: "no share";
}

Parameter kitDerivedTable_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "Nothing is derived again";
}

Body kitDerivedTable_n0 {
    form: ui::BodyForm.Element;
    element: kitDerivedTable_n0_el;
}

Element kitDerivedTable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Table;
    anchor: kitDerivedTable_n0_id;
    semantics: kitDerivedTable_n0_sem;
    children: [kitDerivedTable_n1, kitDerivedTable_n6];
}

Binding kitDerivedTable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Semantics kitDerivedTable_n0_sem {
    label: kitDerivedTable_n0_label;
    messages: [kitDerivedTable_n0_emptyMessage];
}

MessageText kitDerivedTable_n0_emptyMessage {
    code: "empty";
    text: kitDerivedTable_n0_emptyMessage_text;
}

TextRuns kitDerivedTable_n0_emptyMessage_text {
    runs: [kitDerivedTable_n0_emptyMessage_text_r0];
}

Run kitDerivedTable_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n0_emptyMessage_text_r0_v;
}

Binding kitDerivedTable_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

TextRuns kitDerivedTable_n0_label {
    runs: [kitDerivedTable_n0_label_r0];
}

Run kitDerivedTable_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n0_label_r0_v;
}

Binding kitDerivedTable_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitDerivedTable_n1 {
    form: ui::BodyForm.Element;
    element: kitDerivedTable_n1_el;
}

Element kitDerivedTable_n1_el {
    id: "head";
    kind: ui::ElementKind.TableRow;
    children: [kitDerivedTable_n2, kitDerivedTable_n3, kitDerivedTable_n4, kitDerivedTable_n5];
}

Body kitDerivedTable_n2 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n2_call;
}

Call kitDerivedTable_n2_call {
    component: kitTableHeader;
    arguments: [kitDerivedTable_n2_a_id];
    slots: [kitDerivedTable_n2_children];
}

Argument kitDerivedTable_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "quantity";
}

SlotFill kitDerivedTable_n2_children {
    slot: "children";
    content: [kitDerivedTable_n2_text];
}

Body kitDerivedTable_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n2_runs;
}

TextRuns kitDerivedTable_n2_runs {
    runs: [kitDerivedTable_n2_r0];
}

Run kitDerivedTable_n2_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n2_r0_v;
}

Binding kitDerivedTable_n2_r0_v {
    expression: "quantityHeading";
    dependencies: ["quantityHeading"];
}

Body kitDerivedTable_n3 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n3_call;
}

Call kitDerivedTable_n3_call {
    component: kitTableHeader;
    arguments: [kitDerivedTable_n3_a_id];
    slots: [kitDerivedTable_n3_children];
}

Argument kitDerivedTable_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "derived";
}

SlotFill kitDerivedTable_n3_children {
    slot: "children";
    content: [kitDerivedTable_n3_text];
}

Body kitDerivedTable_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n3_runs;
}

TextRuns kitDerivedTable_n3_runs {
    runs: [kitDerivedTable_n3_r0];
}

Run kitDerivedTable_n3_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n3_r0_v;
}

Binding kitDerivedTable_n3_r0_v {
    expression: "derivedHeading";
    dependencies: ["derivedHeading"];
}

Body kitDerivedTable_n4 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n4_call;
}

Call kitDerivedTable_n4_call {
    component: kitTableHeader;
    arguments: [kitDerivedTable_n4_a_id];
    slots: [kitDerivedTable_n4_children];
}

Argument kitDerivedTable_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "declared";
}

SlotFill kitDerivedTable_n4_children {
    slot: "children";
    content: [kitDerivedTable_n4_text];
}

Body kitDerivedTable_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n4_runs;
}

TextRuns kitDerivedTable_n4_runs {
    runs: [kitDerivedTable_n4_r0];
}

Run kitDerivedTable_n4_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n4_r0_v;
}

Binding kitDerivedTable_n4_r0_v {
    expression: "declaredHeading";
    dependencies: ["declaredHeading"];
}

Body kitDerivedTable_n5 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n5_call;
}

Call kitDerivedTable_n5_call {
    component: kitTableHeader;
    arguments: [kitDerivedTable_n5_a_id];
    slots: [kitDerivedTable_n5_children];
}

Argument kitDerivedTable_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "error";
}

SlotFill kitDerivedTable_n5_children {
    slot: "children";
    content: [kitDerivedTable_n5_text];
}

Body kitDerivedTable_n5_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n5_runs;
}

TextRuns kitDerivedTable_n5_runs {
    runs: [kitDerivedTable_n5_r0];
}

Run kitDerivedTable_n5_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n5_r0_v;
}

Binding kitDerivedTable_n5_r0_v {
    expression: "errorHeading";
    dependencies: ["errorHeading"];
}

Body kitDerivedTable_n6 {
    form: ui::BodyForm.Repeat;
    repeat: kitDerivedTable_n6_repeat;
}

Repeat kitDerivedTable_n6_repeat {
    collection: kitDerivedTable_n6_of;
    item: "q";
    key: kitDerivedTable_key_h;
    body: kitDerivedTable_n7;
}

Binding kitDerivedTable_n6_of {
    expression: "quantities";
    resultType: "List";
    dependencies: ["quantities"];
}

Binding kitDerivedTable_key_h {
    expression: "q.quantity";
    dependencies: ["q.quantity"];
}

Body kitDerivedTable_n7 {
    form: ui::BodyForm.Element;
    element: kitDerivedTable_n7_el;
}

Element kitDerivedTable_n7_el {
    id: "quantity";
    kind: ui::ElementKind.TableRow;
    children: [kitDerivedTable_n8, kitDerivedTable_n9, kitDerivedTable_n10, kitDerivedTable_n11];
}

Body kitDerivedTable_n8 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n8_call;
}

Call kitDerivedTable_n8_call {
    component: kitTableHeader;
    arguments: [kitDerivedTable_n8_a_id];
    slots: [kitDerivedTable_n8_children];
}

Argument kitDerivedTable_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill kitDerivedTable_n8_children {
    slot: "children";
    content: [kitDerivedTable_n8_text];
}

Body kitDerivedTable_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n8_runs;
}

TextRuns kitDerivedTable_n8_runs {
    runs: [kitDerivedTable_n8_r0];
}

Run kitDerivedTable_n8_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n8_r0_v;
}

Binding kitDerivedTable_n8_r0_v {
    expression: "q.quantity";
    dependencies: ["q.quantity"];
}

Body kitDerivedTable_n9 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n9_call;
}

Call kitDerivedTable_n9_call {
    component: kitTableCell;
    arguments: [kitDerivedTable_n9_a_id];
    slots: [kitDerivedTable_n9_children];
}

Argument kitDerivedTable_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "derived";
}

SlotFill kitDerivedTable_n9_children {
    slot: "children";
    content: [kitDerivedTable_n9_text];
}

Body kitDerivedTable_n9_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n9_runs;
}

TextRuns kitDerivedTable_n9_runs {
    runs: [kitDerivedTable_n9_r0];
}

Run kitDerivedTable_n9_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n9_r0_v;
}

Binding kitDerivedTable_n9_r0_v {
    expression: "q.derived.text";
    dependencies: ["q.derived.text"];
}

Body kitDerivedTable_n10 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n10_call;
}

Call kitDerivedTable_n10_call {
    component: kitTableCell;
    arguments: [kitDerivedTable_n10_a_id];
    slots: [kitDerivedTable_n10_children];
}

Argument kitDerivedTable_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "declared";
}

SlotFill kitDerivedTable_n10_children {
    slot: "children";
    content: [kitDerivedTable_n10_text];
}

Body kitDerivedTable_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n10_runs;
}

TextRuns kitDerivedTable_n10_runs {
    runs: [kitDerivedTable_n10_r0];
}

Run kitDerivedTable_n10_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n10_r0_v;
}

Binding kitDerivedTable_n10_r0_v {
    expression: "q.declared.text";
    dependencies: ["q.declared.text"];
}

Body kitDerivedTable_n11 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n11_call;
}

Call kitDerivedTable_n11_call {
    component: kitTableCell;
    arguments: [kitDerivedTable_n11_a_id];
    slots: [kitDerivedTable_n11_children];
}

Argument kitDerivedTable_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "error";
}

SlotFill kitDerivedTable_n11_children {
    slot: "children";
    content: [kitDerivedTable_n12];
}

Body kitDerivedTable_n12 {
    form: ui::BodyForm.Choose;
    choose: kitDerivedTable_n12_choose;
}

Choose kitDerivedTable_n12_choose {
    predicate: kitDerivedTable_n12_test;
    thenBody: kitDerivedTable_n13;
    elseBody: kitDerivedTable_n14;
}

Binding kitDerivedTable_n12_test {
    expression: "present(q.error)";
    resultType: "Bool";
    dependencies: ["q.error"];
}

Body kitDerivedTable_n13 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n13_call;
}

Call kitDerivedTable_n13_call {
    component: kitBadge;
    arguments: [kitDerivedTable_n13_a_id, kitDerivedTable_n13_a_tone, kitDerivedTable_n13_a_tones];
    slots: [kitDerivedTable_n13_children];
}

Argument kitDerivedTable_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "share";
}

Argument kitDerivedTable_n13_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Binding;
    value: kitDerivedTable_n13_a_tone_v;
}

Binding kitDerivedTable_n13_a_tone_v {
    expression: "q.within";
    dependencies: ["q.within"];
}

Argument kitDerivedTable_n13_a_tones {
    parameter: "tones";
    form: ui::ArgumentForm.Literal;
    literal: "true=ok, *=error";
}

SlotFill kitDerivedTable_n13_children {
    slot: "children";
    content: [kitDerivedTable_n13_text];
}

Body kitDerivedTable_n13_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n13_runs;
}

TextRuns kitDerivedTable_n13_runs {
    runs: [kitDerivedTable_n13_r0];
}

Run kitDerivedTable_n13_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n13_r0_v;
}

Binding kitDerivedTable_n13_r0_v {
    expression: "q.error.text";
    dependencies: ["q.error.text"];
}

Body kitDerivedTable_n14 {
    form: ui::BodyForm.Call;
    call: kitDerivedTable_n14_call;
}

Call kitDerivedTable_n14_call {
    component: kitBadge;
    arguments: [kitDerivedTable_n14_a_id, kitDerivedTable_n14_a_tone, kitDerivedTable_n14_a_tones];
    slots: [kitDerivedTable_n14_children];
}

Argument kitDerivedTable_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "none";
}

Argument kitDerivedTable_n14_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Binding;
    value: kitDerivedTable_n14_a_tone_v;
}

Binding kitDerivedTable_n14_a_tone_v {
    expression: "q.within";
    dependencies: ["q.within"];
}

Argument kitDerivedTable_n14_a_tones {
    parameter: "tones";
    form: ui::ArgumentForm.Literal;
    literal: "true=ok, *=error";
}

SlotFill kitDerivedTable_n14_children {
    slot: "children";
    content: [kitDerivedTable_n14_text];
}

Body kitDerivedTable_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDerivedTable_n14_runs;
}

TextRuns kitDerivedTable_n14_runs {
    runs: [kitDerivedTable_n14_r0];
}

Run kitDerivedTable_n14_r0 {
    form: ui::RunForm.Binding;
    binding: kitDerivedTable_n14_r0_v;
}

Binding kitDerivedTable_n14_r0_v {
    expression: "noShareLabel";
    dependencies: ["noShareLabel"];
}
