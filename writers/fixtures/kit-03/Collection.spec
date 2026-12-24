spec 0.3

package ui::kit;

use ui;

// Each child is one entry in reading order. An empty collection remains addressable and shows emptyMessage in the place of its entries, and nothing without one.
Component kitCollection {
    symbol: "Collection";
    parameters: [kitCollection_p_id, kitCollection_p_label, kitCollection_p_emptyMessage];
    slots: [kitCollection_s_children];
    body: kitCollection_n0;
}

Parameter kitCollection_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitCollection_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitCollection_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Option<Text>";
}

SlotDecl kitCollection_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitCollection_n0 {
    form: ui::BodyForm.Element;
    element: kitCollection_n0_el;
}

Element kitCollection_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitCollection_n0_id;
    appearance: kitCollection_n0_app;
    semantics: kitCollection_n0_sem;
    children: [kitCollection_n1];
}

Binding kitCollection_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitCollection_n0_app {
    variant: kitCollection_n0_variant;
}

TextRuns kitCollection_n0_variant {
    runs: [kitCollection_n0_variant_r0];
}

Run kitCollection_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-collection";
}

Semantics kitCollection_n0_sem {
    role: ui::Role.Collection;
    control: ui::Control.Collection;
    label: kitCollection_n0_label;
    messages: [kitCollection_n0_emptyMessage];
}

MessageText kitCollection_n0_emptyMessage {
    code: "empty";
    text: kitCollection_n0_emptyMessage_text;
}

TextRuns kitCollection_n0_emptyMessage_text {
    runs: [kitCollection_n0_emptyMessage_text_r0];
}

Run kitCollection_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCollection_n0_emptyMessage_text_r0_v;
}

Binding kitCollection_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

TextRuns kitCollection_n0_label {
    runs: [kitCollection_n0_label_r0];
}

Run kitCollection_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitCollection_n0_label_r0_v;
}

Binding kitCollection_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitCollection_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitCollection_n1_slot;
}

SlotRef kitCollection_n1_slot {
    name: "children";
}
