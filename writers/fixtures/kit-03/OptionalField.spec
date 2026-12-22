spec 0.3

package ui::kit;

use ui;

// An optional value, absent until the person gives it; then the control in the body, named value, holds it, and the draft holds that value under the form key, or nothing while it is absent. Put the control of the value in the body; valueMessage names the value in a message by the field's label, and missingMessage a value the control does not hold.
Component kitOptionalField {
    symbol: "OptionalField";
    parameters: [kitOptionalField_p_id, kitOptionalField_p_name, kitOptionalField_p_label, kitOptionalField_p_valueMessage, kitOptionalField_p_missingMessage];
    slots: [kitOptionalField_s_children];
    body: kitOptionalField_n0;
}

Parameter kitOptionalField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitOptionalField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitOptionalField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitOptionalField_p_valueMessage {
    name: "valueMessage";
    valueType: "Text";
    default: "{label} value";
}

Parameter kitOptionalField_p_missingMessage {
    name: "missingMessage";
    valueType: "Text";
    default: "{label}: no value given";
}

SlotDecl kitOptionalField_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitOptionalField_n0 {
    form: ui::BodyForm.Element;
    element: kitOptionalField_n0_el;
}

Element kitOptionalField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitOptionalField_n0_id;
    field: kitOptionalField_n0_name;
    appearance: kitOptionalField_n0_app;
    semantics: kitOptionalField_n0_sem;
    children: [kitOptionalField_n1];
}

Binding kitOptionalField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitOptionalField_n0_name {
    runs: [kitOptionalField_n0_name_r0];
}

Run kitOptionalField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitOptionalField_n0_name_r0_v;
}

Binding kitOptionalField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitOptionalField_n0_app {
    variant: kitOptionalField_n0_variant;
}

TextRuns kitOptionalField_n0_variant {
    runs: [kitOptionalField_n0_variant_r0];
}

Run kitOptionalField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-optional";
}

Semantics kitOptionalField_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.OptionalField;
    label: kitOptionalField_n0_label;
    messages: [kitOptionalField_n0_valueMessage, kitOptionalField_n0_missingMessage];
}

MessageText kitOptionalField_n0_valueMessage {
    code: "value";
    text: kitOptionalField_n0_valueMessage_text;
}

TextRuns kitOptionalField_n0_valueMessage_text {
    runs: [kitOptionalField_n0_valueMessage_text_r0];
}

Run kitOptionalField_n0_valueMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitOptionalField_n0_valueMessage_text_r0_v;
}

Binding kitOptionalField_n0_valueMessage_text_r0_v {
    expression: "valueMessage";
    dependencies: ["valueMessage"];
}

MessageText kitOptionalField_n0_missingMessage {
    code: "missing";
    text: kitOptionalField_n0_missingMessage_text;
}

TextRuns kitOptionalField_n0_missingMessage_text {
    runs: [kitOptionalField_n0_missingMessage_text_r0];
}

Run kitOptionalField_n0_missingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitOptionalField_n0_missingMessage_text_r0_v;
}

Binding kitOptionalField_n0_missingMessage_text_r0_v {
    expression: "missingMessage";
    dependencies: ["missingMessage"];
}

TextRuns kitOptionalField_n0_label {
    runs: [kitOptionalField_n0_label_r0];
}

Run kitOptionalField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitOptionalField_n0_label_r0_v;
}

Binding kitOptionalField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitOptionalField_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitOptionalField_n1_slot;
}

SlotRef kitOptionalField_n1_slot {
    name: "children";
}
