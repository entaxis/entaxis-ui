spec 0.3

package ui::kit;

use ui;

// The values a system declares, as a table - each what the page calls it, its value with its unit, and the key of the source it cites, empty where it cites none. The page chooses the values and their order in the argument that gives the system.
Component kitDeclaredTable {
    symbol: "DeclaredTable";
    parameters: [kitDeclaredTable_p_id, kitDeclaredTable_p_label, kitDeclaredTable_p_parameters, kitDeclaredTable_p_nameHeading, kitDeclaredTable_p_valueHeading, kitDeclaredTable_p_sourceHeading, kitDeclaredTable_p_emptyMessage];
    body: kitDeclaredTable_n0;
}

Parameter kitDeclaredTable_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitDeclaredTable_p_label {
    name: "label";
    valueType: "Option<Text>";
}

Parameter kitDeclaredTable_p_parameters {
    name: "parameters";
    valueType: "List<ui::DeclaredParameter>";
}

Parameter kitDeclaredTable_p_nameHeading {
    name: "nameHeading";
    valueType: "Text";
    default: "Name";
}

Parameter kitDeclaredTable_p_valueHeading {
    name: "valueHeading";
    valueType: "Text";
    default: "Value";
}

Parameter kitDeclaredTable_p_sourceHeading {
    name: "sourceHeading";
    valueType: "Text";
    default: "Source";
}

Parameter kitDeclaredTable_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "No values";
}

Body kitDeclaredTable_n0 {
    form: ui::BodyForm.Element;
    element: kitDeclaredTable_n0_el;
}

Element kitDeclaredTable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Table;
    anchor: kitDeclaredTable_n0_id;
    semantics: kitDeclaredTable_n0_sem;
    children: [kitDeclaredTable_n1, kitDeclaredTable_n5];
}

Binding kitDeclaredTable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Semantics kitDeclaredTable_n0_sem {
    label: kitDeclaredTable_n0_label;
    messages: [kitDeclaredTable_n0_emptyMessage];
}

MessageText kitDeclaredTable_n0_emptyMessage {
    code: "empty";
    text: kitDeclaredTable_n0_emptyMessage_text;
}

TextRuns kitDeclaredTable_n0_emptyMessage_text {
    runs: [kitDeclaredTable_n0_emptyMessage_text_r0];
}

Run kitDeclaredTable_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n0_emptyMessage_text_r0_v;
}

Binding kitDeclaredTable_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

TextRuns kitDeclaredTable_n0_label {
    runs: [kitDeclaredTable_n0_label_r0];
}

Run kitDeclaredTable_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n0_label_r0_v;
}

Binding kitDeclaredTable_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitDeclaredTable_n1 {
    form: ui::BodyForm.Element;
    element: kitDeclaredTable_n1_el;
}

Element kitDeclaredTable_n1_el {
    id: "head";
    kind: ui::ElementKind.TableRow;
    children: [kitDeclaredTable_n2, kitDeclaredTable_n3, kitDeclaredTable_n4];
}

Body kitDeclaredTable_n2 {
    form: ui::BodyForm.Call;
    call: kitDeclaredTable_n2_call;
}

Call kitDeclaredTable_n2_call {
    component: kitTableHeader;
    arguments: [kitDeclaredTable_n2_a_id];
    slots: [kitDeclaredTable_n2_children];
}

Argument kitDeclaredTable_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill kitDeclaredTable_n2_children {
    slot: "children";
    content: [kitDeclaredTable_n2_text];
}

Body kitDeclaredTable_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDeclaredTable_n2_runs;
}

TextRuns kitDeclaredTable_n2_runs {
    runs: [kitDeclaredTable_n2_r0];
}

Run kitDeclaredTable_n2_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n2_r0_v;
}

Binding kitDeclaredTable_n2_r0_v {
    expression: "nameHeading";
    dependencies: ["nameHeading"];
}

Body kitDeclaredTable_n3 {
    form: ui::BodyForm.Call;
    call: kitDeclaredTable_n3_call;
}

Call kitDeclaredTable_n3_call {
    component: kitTableHeader;
    arguments: [kitDeclaredTable_n3_a_id];
    slots: [kitDeclaredTable_n3_children];
}

Argument kitDeclaredTable_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill kitDeclaredTable_n3_children {
    slot: "children";
    content: [kitDeclaredTable_n3_text];
}

Body kitDeclaredTable_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDeclaredTable_n3_runs;
}

TextRuns kitDeclaredTable_n3_runs {
    runs: [kitDeclaredTable_n3_r0];
}

Run kitDeclaredTable_n3_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n3_r0_v;
}

Binding kitDeclaredTable_n3_r0_v {
    expression: "valueHeading";
    dependencies: ["valueHeading"];
}

Body kitDeclaredTable_n4 {
    form: ui::BodyForm.Call;
    call: kitDeclaredTable_n4_call;
}

Call kitDeclaredTable_n4_call {
    component: kitTableHeader;
    arguments: [kitDeclaredTable_n4_a_id];
    slots: [kitDeclaredTable_n4_children];
}

Argument kitDeclaredTable_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "source";
}

SlotFill kitDeclaredTable_n4_children {
    slot: "children";
    content: [kitDeclaredTable_n4_text];
}

Body kitDeclaredTable_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDeclaredTable_n4_runs;
}

TextRuns kitDeclaredTable_n4_runs {
    runs: [kitDeclaredTable_n4_r0];
}

Run kitDeclaredTable_n4_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n4_r0_v;
}

Binding kitDeclaredTable_n4_r0_v {
    expression: "sourceHeading";
    dependencies: ["sourceHeading"];
}

Body kitDeclaredTable_n5 {
    form: ui::BodyForm.Repeat;
    repeat: kitDeclaredTable_n5_repeat;
}

Repeat kitDeclaredTable_n5_repeat {
    collection: kitDeclaredTable_n5_of;
    item: "p";
    key: kitDeclaredTable_key_g;
    body: kitDeclaredTable_n6;
}

Binding kitDeclaredTable_n5_of {
    expression: "parameters";
    resultType: "List";
    dependencies: ["parameters"];
}

Binding kitDeclaredTable_key_g {
    expression: "p.name";
    dependencies: ["p.name"];
}

Body kitDeclaredTable_n6 {
    form: ui::BodyForm.Element;
    element: kitDeclaredTable_n6_el;
}

Element kitDeclaredTable_n6_el {
    id: "parameter";
    kind: ui::ElementKind.TableRow;
    children: [kitDeclaredTable_n7, kitDeclaredTable_n8, kitDeclaredTable_n9];
}

Body kitDeclaredTable_n7 {
    form: ui::BodyForm.Call;
    call: kitDeclaredTable_n7_call;
}

Call kitDeclaredTable_n7_call {
    component: kitTableHeader;
    arguments: [kitDeclaredTable_n7_a_id];
    slots: [kitDeclaredTable_n7_children];
}

Argument kitDeclaredTable_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill kitDeclaredTable_n7_children {
    slot: "children";
    content: [kitDeclaredTable_n7_text];
}

Body kitDeclaredTable_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDeclaredTable_n7_runs;
}

TextRuns kitDeclaredTable_n7_runs {
    runs: [kitDeclaredTable_n7_r0];
}

Run kitDeclaredTable_n7_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n7_r0_v;
}

Binding kitDeclaredTable_n7_r0_v {
    expression: "p.label";
    dependencies: ["p.label"];
}

Body kitDeclaredTable_n8 {
    form: ui::BodyForm.Call;
    call: kitDeclaredTable_n8_call;
}

Call kitDeclaredTable_n8_call {
    component: kitTableCell;
    arguments: [kitDeclaredTable_n8_a_id];
    slots: [kitDeclaredTable_n8_children];
}

Argument kitDeclaredTable_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill kitDeclaredTable_n8_children {
    slot: "children";
    content: [kitDeclaredTable_n8_text];
}

Body kitDeclaredTable_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDeclaredTable_n8_runs;
}

TextRuns kitDeclaredTable_n8_runs {
    runs: [kitDeclaredTable_n8_r0];
}

Run kitDeclaredTable_n8_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n8_r0_v;
}

Binding kitDeclaredTable_n8_r0_v {
    expression: "p.value.text";
    dependencies: ["p.value.text"];
}

Body kitDeclaredTable_n9 {
    form: ui::BodyForm.Call;
    call: kitDeclaredTable_n9_call;
}

Call kitDeclaredTable_n9_call {
    component: kitTableCell;
    arguments: [kitDeclaredTable_n9_a_id];
    slots: [kitDeclaredTable_n9_children];
}

Argument kitDeclaredTable_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "source";
}

SlotFill kitDeclaredTable_n9_children {
    slot: "children";
    content: [kitDeclaredTable_n9_text];
}

Body kitDeclaredTable_n9_text {
    form: ui::BodyForm.TextRuns;
    runs: kitDeclaredTable_n9_runs;
}

TextRuns kitDeclaredTable_n9_runs {
    runs: [kitDeclaredTable_n9_r0];
}

Run kitDeclaredTable_n9_r0 {
    form: ui::RunForm.Binding;
    binding: kitDeclaredTable_n9_r0_v;
}

Binding kitDeclaredTable_n9_r0_v {
    expression: "p.source";
    dependencies: ["p.source"];
}
