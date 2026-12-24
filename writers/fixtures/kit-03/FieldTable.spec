spec 0.3

package ui::kit;

use ui;

// A labelled collection shown as ruled rows, such as the fields of a type; the first part of each entry stands in a column of the key measure. While it has no row it shows emptyMessage in their place, and nothing without one.
Component kitFieldTable {
    symbol: "FieldTable";
    parameters: [kitFieldTable_p_id, kitFieldTable_p_label, kitFieldTable_p_emptyMessage];
    slots: [kitFieldTable_s_children];
    body: kitFieldTable_n0;
}

Parameter kitFieldTable_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitFieldTable_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitFieldTable_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Option<Text>";
}

SlotDecl kitFieldTable_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitFieldTable_n0 {
    form: ui::BodyForm.Element;
    element: kitFieldTable_n0_el;
}

Element kitFieldTable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitFieldTable_n0_id;
    appearance: kitFieldTable_n0_app;
    semantics: kitFieldTable_n0_sem;
    children: [kitFieldTable_n1];
}

Binding kitFieldTable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitFieldTable_n0_app {
    variant: kitFieldTable_n0_variant;
}

TextRuns kitFieldTable_n0_variant {
    runs: [kitFieldTable_n0_variant_r0];
}

Run kitFieldTable_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-rows";
}

Semantics kitFieldTable_n0_sem {
    role: ui::Role.Collection;
    control: ui::Control.Collection;
    label: kitFieldTable_n0_label;
    messages: [kitFieldTable_n0_emptyMessage];
}

MessageText kitFieldTable_n0_emptyMessage {
    code: "empty";
    text: kitFieldTable_n0_emptyMessage_text;
}

TextRuns kitFieldTable_n0_emptyMessage_text {
    runs: [kitFieldTable_n0_emptyMessage_text_r0];
}

Run kitFieldTable_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitFieldTable_n0_emptyMessage_text_r0_v;
}

Binding kitFieldTable_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

TextRuns kitFieldTable_n0_label {
    runs: [kitFieldTable_n0_label_r0];
}

Run kitFieldTable_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitFieldTable_n0_label_r0_v;
}

Binding kitFieldTable_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitFieldTable_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitFieldTable_n1_slot;
}

SlotRef kitFieldTable_n1_slot {
    name: "children";
}
