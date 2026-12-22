spec 0.3

package ui::kit;

use ui;

// A list of values the person adds and removes, empty at first; each item is the control in the body, named item, and the draft holds the list of their values in their order under the form key. Put the control of one item in the body; addLabel and removeLabel are the texts of the buttons that add an item and remove one, itemMessage names an item in a message by the list's label and its position, and missingMessage an item without its value.
Component kitListField {
    symbol: "ListField";
    parameters: [kitListField_p_id, kitListField_p_name, kitListField_p_label, kitListField_p_addLabel, kitListField_p_removeLabel, kitListField_p_itemMessage, kitListField_p_missingMessage];
    slots: [kitListField_s_children];
    body: kitListField_n0;
}

Parameter kitListField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitListField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitListField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitListField_p_addLabel {
    name: "addLabel";
    valueType: "Text";
    default: "Add";
}

Parameter kitListField_p_removeLabel {
    name: "removeLabel";
    valueType: "Text";
    default: "Remove";
}

Parameter kitListField_p_itemMessage {
    name: "itemMessage";
    valueType: "Text";
    default: "{label} item {position}";
}

Parameter kitListField_p_missingMessage {
    name: "missingMessage";
    valueType: "Text";
    default: "{label}: no value given";
}

SlotDecl kitListField_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitListField_n0 {
    form: ui::BodyForm.Element;
    element: kitListField_n0_el;
}

Element kitListField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitListField_n0_id;
    field: kitListField_n0_name;
    appearance: kitListField_n0_app;
    semantics: kitListField_n0_sem;
    children: [kitListField_n1];
}

Binding kitListField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitListField_n0_name {
    runs: [kitListField_n0_name_r0];
}

Run kitListField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitListField_n0_name_r0_v;
}

Binding kitListField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitListField_n0_app {
    variant: kitListField_n0_variant;
}

TextRuns kitListField_n0_variant {
    runs: [kitListField_n0_variant_r0];
}

Run kitListField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-list";
}

Semantics kitListField_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.ListField;
    label: kitListField_n0_label;
    addLabel: kitListField_n0_addLabel;
    removeLabel: kitListField_n0_removeLabel;
    messages: [kitListField_n0_itemMessage, kitListField_n0_missingMessage];
}

MessageText kitListField_n0_itemMessage {
    code: "item";
    text: kitListField_n0_itemMessage_text;
}

TextRuns kitListField_n0_itemMessage_text {
    runs: [kitListField_n0_itemMessage_text_r0];
}

Run kitListField_n0_itemMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitListField_n0_itemMessage_text_r0_v;
}

Binding kitListField_n0_itemMessage_text_r0_v {
    expression: "itemMessage";
    dependencies: ["itemMessage"];
}

MessageText kitListField_n0_missingMessage {
    code: "missing";
    text: kitListField_n0_missingMessage_text;
}

TextRuns kitListField_n0_missingMessage_text {
    runs: [kitListField_n0_missingMessage_text_r0];
}

Run kitListField_n0_missingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitListField_n0_missingMessage_text_r0_v;
}

Binding kitListField_n0_missingMessage_text_r0_v {
    expression: "missingMessage";
    dependencies: ["missingMessage"];
}

TextRuns kitListField_n0_label {
    runs: [kitListField_n0_label_r0];
}

Run kitListField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitListField_n0_label_r0_v;
}

Binding kitListField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

TextRuns kitListField_n0_addLabel {
    runs: [kitListField_n0_addLabel_r0];
}

Run kitListField_n0_addLabel_r0 {
    form: ui::RunForm.Binding;
    binding: kitListField_n0_addLabel_r0_v;
}

Binding kitListField_n0_addLabel_r0_v {
    expression: "addLabel";
    dependencies: ["addLabel"];
}

TextRuns kitListField_n0_removeLabel {
    runs: [kitListField_n0_removeLabel_r0];
}

Run kitListField_n0_removeLabel_r0 {
    form: ui::RunForm.Binding;
    binding: kitListField_n0_removeLabel_r0_v;
}

Binding kitListField_n0_removeLabel_r0_v {
    expression: "removeLabel";
    dependencies: ["removeLabel"];
}

Body kitListField_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitListField_n1_slot;
}

SlotRef kitListField_n1_slot {
    name: "children";
}
