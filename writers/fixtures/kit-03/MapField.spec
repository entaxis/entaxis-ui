spec 0.3

package ui::kit;

use ui;

// A map of distinct keys to values the person adds and removes, empty at first; each entry is the controls in the body, named key and value, and the draft holds the list of the entries, each its key and value, in their order under the form key. Put the controls of one entry in the body; addLabel and removeLabel are the texts of the buttons that add an entry and remove one, keyMessage and valueMessage name an entry's key and value in a message by the map's label and the entry's position, missingMessage an entry without one, and duplicateMessage a key two entries hold.
Component kitMapField {
    symbol: "MapField";
    parameters: [kitMapField_p_id, kitMapField_p_name, kitMapField_p_label, kitMapField_p_addLabel, kitMapField_p_removeLabel, kitMapField_p_keyMessage, kitMapField_p_valueMessage, kitMapField_p_missingMessage, kitMapField_p_duplicateMessage];
    slots: [kitMapField_s_children];
    body: kitMapField_n0;
}

Parameter kitMapField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitMapField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitMapField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitMapField_p_addLabel {
    name: "addLabel";
    valueType: "Text";
    default: "Add";
}

Parameter kitMapField_p_removeLabel {
    name: "removeLabel";
    valueType: "Text";
    default: "Remove";
}

Parameter kitMapField_p_keyMessage {
    name: "keyMessage";
    valueType: "Text";
    default: "{label} key {position}";
}

Parameter kitMapField_p_valueMessage {
    name: "valueMessage";
    valueType: "Text";
    default: "{label} value {position}";
}

Parameter kitMapField_p_missingMessage {
    name: "missingMessage";
    valueType: "Text";
    default: "{label}: no value given";
}

Parameter kitMapField_p_duplicateMessage {
    name: "duplicateMessage";
    valueType: "Text";
    default: "{label}: the key {key} is given twice, in entries {earlier} and {later}; a map's keys are distinct";
}

SlotDecl kitMapField_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitMapField_n0 {
    form: ui::BodyForm.Element;
    element: kitMapField_n0_el;
}

Element kitMapField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitMapField_n0_id;
    field: kitMapField_n0_name;
    appearance: kitMapField_n0_app;
    semantics: kitMapField_n0_sem;
    children: [kitMapField_n1];
}

Binding kitMapField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitMapField_n0_name {
    runs: [kitMapField_n0_name_r0];
}

Run kitMapField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_name_r0_v;
}

Binding kitMapField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitMapField_n0_app {
    variant: kitMapField_n0_variant;
}

TextRuns kitMapField_n0_variant {
    runs: [kitMapField_n0_variant_r0];
}

Run kitMapField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-map";
}

Semantics kitMapField_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.MapField;
    label: kitMapField_n0_label;
    addLabel: kitMapField_n0_addLabel;
    removeLabel: kitMapField_n0_removeLabel;
    messages: [kitMapField_n0_keyMessage, kitMapField_n0_valueMessage, kitMapField_n0_missingMessage, kitMapField_n0_duplicateMessage];
}

MessageText kitMapField_n0_keyMessage {
    code: "key";
    text: kitMapField_n0_keyMessage_text;
}

TextRuns kitMapField_n0_keyMessage_text {
    runs: [kitMapField_n0_keyMessage_text_r0];
}

Run kitMapField_n0_keyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_keyMessage_text_r0_v;
}

Binding kitMapField_n0_keyMessage_text_r0_v {
    expression: "keyMessage";
    dependencies: ["keyMessage"];
}

MessageText kitMapField_n0_valueMessage {
    code: "value";
    text: kitMapField_n0_valueMessage_text;
}

TextRuns kitMapField_n0_valueMessage_text {
    runs: [kitMapField_n0_valueMessage_text_r0];
}

Run kitMapField_n0_valueMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_valueMessage_text_r0_v;
}

Binding kitMapField_n0_valueMessage_text_r0_v {
    expression: "valueMessage";
    dependencies: ["valueMessage"];
}

MessageText kitMapField_n0_missingMessage {
    code: "missing";
    text: kitMapField_n0_missingMessage_text;
}

TextRuns kitMapField_n0_missingMessage_text {
    runs: [kitMapField_n0_missingMessage_text_r0];
}

Run kitMapField_n0_missingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_missingMessage_text_r0_v;
}

Binding kitMapField_n0_missingMessage_text_r0_v {
    expression: "missingMessage";
    dependencies: ["missingMessage"];
}

MessageText kitMapField_n0_duplicateMessage {
    code: "duplicate";
    text: kitMapField_n0_duplicateMessage_text;
}

TextRuns kitMapField_n0_duplicateMessage_text {
    runs: [kitMapField_n0_duplicateMessage_text_r0];
}

Run kitMapField_n0_duplicateMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_duplicateMessage_text_r0_v;
}

Binding kitMapField_n0_duplicateMessage_text_r0_v {
    expression: "duplicateMessage";
    dependencies: ["duplicateMessage"];
}

TextRuns kitMapField_n0_label {
    runs: [kitMapField_n0_label_r0];
}

Run kitMapField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_label_r0_v;
}

Binding kitMapField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

TextRuns kitMapField_n0_addLabel {
    runs: [kitMapField_n0_addLabel_r0];
}

Run kitMapField_n0_addLabel_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_addLabel_r0_v;
}

Binding kitMapField_n0_addLabel_r0_v {
    expression: "addLabel";
    dependencies: ["addLabel"];
}

TextRuns kitMapField_n0_removeLabel {
    runs: [kitMapField_n0_removeLabel_r0];
}

Run kitMapField_n0_removeLabel_r0 {
    form: ui::RunForm.Binding;
    binding: kitMapField_n0_removeLabel_r0_v;
}

Binding kitMapField_n0_removeLabel_r0_v {
    expression: "removeLabel";
    dependencies: ["removeLabel"];
}

Body kitMapField_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitMapField_n1_slot;
}

SlotRef kitMapField_n1_slot {
    name: "children";
}
