spec 0.3

package ui::kit;

use ui;

// A single-line field for a whole number of spec-model/2, which always needs one, written as digits after an optional minus, from -9223372036854775808 to 9223372036854775807; the draft holds it exactly under its form key, for a form whose use is on spec-model/2. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
Component kitIntegerField {
    symbol: "IntegerField";
    parameters: [kitIntegerField_p_id, kitIntegerField_p_name, kitIntegerField_p_label, kitIntegerField_p_emptyMessage, kitIntegerField_p_malformedMessage, kitIntegerField_p_belowMessage, kitIntegerField_p_aboveMessage];
    slots: [kitIntegerField_s_children];
    body: kitIntegerField_n0;
}

Parameter kitIntegerField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitIntegerField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitIntegerField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitIntegerField_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "{label}: no whole number given; write digits, optionally after a minus, such as -12";
}

Parameter kitIntegerField_p_malformedMessage {
    name: "malformedMessage";
    valueType: "Text";
    default: "{label}: {entry} is no whole number; write digits, optionally after a minus, such as -12";
}

Parameter kitIntegerField_p_belowMessage {
    name: "belowMessage";
    valueType: "Text";
    default: "{label}: {entry} is below {limit}";
}

Parameter kitIntegerField_p_aboveMessage {
    name: "aboveMessage";
    valueType: "Text";
    default: "{label}: {entry} is above {limit}";
}

SlotDecl kitIntegerField_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitIntegerField_n0 {
    form: ui::BodyForm.Element;
    element: kitIntegerField_n0_el;
}

Element kitIntegerField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitIntegerField_n0_id;
    text: kitIntegerField_n0_runs;
    field: kitIntegerField_n0_name;
    appearance: kitIntegerField_n0_app;
    semantics: kitIntegerField_n0_sem;
}

Binding kitIntegerField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitIntegerField_n0_runs {
    runs: [kitIntegerField_n0_r0];
}

Run kitIntegerField_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitIntegerField_n0_r0_slot;
}

SlotRef kitIntegerField_n0_r0_slot {
    name: "children";
}

TextRuns kitIntegerField_n0_name {
    runs: [kitIntegerField_n0_name_r0];
}

Run kitIntegerField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitIntegerField_n0_name_r0_v;
}

Binding kitIntegerField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitIntegerField_n0_app {
    variant: kitIntegerField_n0_variant;
}

TextRuns kitIntegerField_n0_variant {
    runs: [kitIntegerField_n0_variant_r0];
}

Run kitIntegerField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-field";
}

Semantics kitIntegerField_n0_sem {
    role: ui::Role.Field;
    control: ui::Control.IntegerField;
    label: kitIntegerField_n0_label;
    messages: [kitIntegerField_n0_emptyMessage, kitIntegerField_n0_malformedMessage, kitIntegerField_n0_belowMessage, kitIntegerField_n0_aboveMessage];
}

MessageText kitIntegerField_n0_emptyMessage {
    code: "empty";
    text: kitIntegerField_n0_emptyMessage_text;
}

TextRuns kitIntegerField_n0_emptyMessage_text {
    runs: [kitIntegerField_n0_emptyMessage_text_r0];
}

Run kitIntegerField_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitIntegerField_n0_emptyMessage_text_r0_v;
}

Binding kitIntegerField_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

MessageText kitIntegerField_n0_malformedMessage {
    code: "malformed";
    text: kitIntegerField_n0_malformedMessage_text;
}

TextRuns kitIntegerField_n0_malformedMessage_text {
    runs: [kitIntegerField_n0_malformedMessage_text_r0];
}

Run kitIntegerField_n0_malformedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitIntegerField_n0_malformedMessage_text_r0_v;
}

Binding kitIntegerField_n0_malformedMessage_text_r0_v {
    expression: "malformedMessage";
    dependencies: ["malformedMessage"];
}

MessageText kitIntegerField_n0_belowMessage {
    code: "below";
    text: kitIntegerField_n0_belowMessage_text;
}

TextRuns kitIntegerField_n0_belowMessage_text {
    runs: [kitIntegerField_n0_belowMessage_text_r0];
}

Run kitIntegerField_n0_belowMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitIntegerField_n0_belowMessage_text_r0_v;
}

Binding kitIntegerField_n0_belowMessage_text_r0_v {
    expression: "belowMessage";
    dependencies: ["belowMessage"];
}

MessageText kitIntegerField_n0_aboveMessage {
    code: "above";
    text: kitIntegerField_n0_aboveMessage_text;
}

TextRuns kitIntegerField_n0_aboveMessage_text {
    runs: [kitIntegerField_n0_aboveMessage_text_r0];
}

Run kitIntegerField_n0_aboveMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitIntegerField_n0_aboveMessage_text_r0_v;
}

Binding kitIntegerField_n0_aboveMessage_text_r0_v {
    expression: "aboveMessage";
    dependencies: ["aboveMessage"];
}

TextRuns kitIntegerField_n0_label {
    runs: [kitIntegerField_n0_label_r0];
}

Run kitIntegerField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitIntegerField_n0_label_r0_v;
}

Binding kitIntegerField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
