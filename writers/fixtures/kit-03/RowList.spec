spec 0.3

package ui::kit;

use ui;

// A labelled collection of rows ruled apart from one another, such as OpenRow components. While it has none it shows emptyMessage in their place.
Component kitRowList {
    symbol: "RowList";
    parameters: [kitRowList_p_id, kitRowList_p_label, kitRowList_p_emptyMessage];
    slots: [kitRowList_s_children];
    body: kitRowList_n0;
}

Parameter kitRowList_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRowList_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitRowList_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "No entries";
}

SlotDecl kitRowList_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitRowList_n0 {
    form: ui::BodyForm.Element;
    element: kitRowList_n0_el;
}

Element kitRowList_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitRowList_n0_id;
    appearance: kitRowList_n0_app;
    semantics: kitRowList_n0_sem;
    children: [kitRowList_n1];
}

Binding kitRowList_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitRowList_n0_app {
    variant: kitRowList_n0_variant;
}

TextRuns kitRowList_n0_variant {
    runs: [kitRowList_n0_variant_r0];
}

Run kitRowList_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-row-list";
}

Semantics kitRowList_n0_sem {
    role: ui::Role.Collection;
    control: ui::Control.Collection;
    label: kitRowList_n0_label;
    messages: [kitRowList_n0_emptyMessage];
}

MessageText kitRowList_n0_emptyMessage {
    code: "empty";
    text: kitRowList_n0_emptyMessage_text;
}

TextRuns kitRowList_n0_emptyMessage_text {
    runs: [kitRowList_n0_emptyMessage_text_r0];
}

Run kitRowList_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitRowList_n0_emptyMessage_text_r0_v;
}

Binding kitRowList_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

TextRuns kitRowList_n0_label {
    runs: [kitRowList_n0_label_r0];
}

Run kitRowList_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitRowList_n0_label_r0_v;
}

Binding kitRowList_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitRowList_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitRowList_n1_slot;
}

SlotRef kitRowList_n1_slot {
    name: "children";
}
