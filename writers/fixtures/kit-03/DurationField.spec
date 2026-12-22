spec 0.3

package ui::kit;

use ui;

// A single-line field for a duration, which always needs one, written as a natural number and its unit ms, s, m or h; the draft holds it in milliseconds under its form key. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
Component kitDurationField {
    symbol: "DurationField";
    parameters: [kitDurationField_p_id, kitDurationField_p_name, kitDurationField_p_label, kitDurationField_p_emptyMessage, kitDurationField_p_negativeMessage, kitDurationField_p_malformedMessage, kitDurationField_p_aboveMessage];
    slots: [kitDurationField_s_children];
    body: kitDurationField_n0;
}

Parameter kitDurationField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitDurationField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitDurationField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitDurationField_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "{label}: no duration given; write a natural number and its unit ms, s, m or h, such as 90m";
}

Parameter kitDurationField_p_negativeMessage {
    name: "negativeMessage";
    valueType: "Text";
    default: "{label}: {entry} is negative; a duration is 0 or more";
}

Parameter kitDurationField_p_malformedMessage {
    name: "malformedMessage";
    valueType: "Text";
    default: "{label}: {entry} is no duration; write a natural number and its unit ms, s, m or h, such as 90m";
}

Parameter kitDurationField_p_aboveMessage {
    name: "aboveMessage";
    valueType: "Text";
    default: "{label}: {entry} is above {limit}";
}

SlotDecl kitDurationField_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitDurationField_n0 {
    form: ui::BodyForm.Element;
    element: kitDurationField_n0_el;
}

Element kitDurationField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitDurationField_n0_id;
    text: kitDurationField_n0_runs;
    field: kitDurationField_n0_name;
    appearance: kitDurationField_n0_app;
    semantics: kitDurationField_n0_sem;
}

Binding kitDurationField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitDurationField_n0_runs {
    runs: [kitDurationField_n0_r0];
}

Run kitDurationField_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitDurationField_n0_r0_slot;
}

SlotRef kitDurationField_n0_r0_slot {
    name: "children";
}

TextRuns kitDurationField_n0_name {
    runs: [kitDurationField_n0_name_r0];
}

Run kitDurationField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitDurationField_n0_name_r0_v;
}

Binding kitDurationField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitDurationField_n0_app {
    variant: kitDurationField_n0_variant;
}

TextRuns kitDurationField_n0_variant {
    runs: [kitDurationField_n0_variant_r0];
}

Run kitDurationField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-field";
}

Semantics kitDurationField_n0_sem {
    role: ui::Role.Field;
    control: ui::Control.DurationField;
    label: kitDurationField_n0_label;
    messages: [kitDurationField_n0_emptyMessage, kitDurationField_n0_negativeMessage, kitDurationField_n0_malformedMessage, kitDurationField_n0_aboveMessage];
}

MessageText kitDurationField_n0_emptyMessage {
    code: "empty";
    text: kitDurationField_n0_emptyMessage_text;
}

TextRuns kitDurationField_n0_emptyMessage_text {
    runs: [kitDurationField_n0_emptyMessage_text_r0];
}

Run kitDurationField_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDurationField_n0_emptyMessage_text_r0_v;
}

Binding kitDurationField_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

MessageText kitDurationField_n0_negativeMessage {
    code: "negative";
    text: kitDurationField_n0_negativeMessage_text;
}

TextRuns kitDurationField_n0_negativeMessage_text {
    runs: [kitDurationField_n0_negativeMessage_text_r0];
}

Run kitDurationField_n0_negativeMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDurationField_n0_negativeMessage_text_r0_v;
}

Binding kitDurationField_n0_negativeMessage_text_r0_v {
    expression: "negativeMessage";
    dependencies: ["negativeMessage"];
}

MessageText kitDurationField_n0_malformedMessage {
    code: "malformed";
    text: kitDurationField_n0_malformedMessage_text;
}

TextRuns kitDurationField_n0_malformedMessage_text {
    runs: [kitDurationField_n0_malformedMessage_text_r0];
}

Run kitDurationField_n0_malformedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDurationField_n0_malformedMessage_text_r0_v;
}

Binding kitDurationField_n0_malformedMessage_text_r0_v {
    expression: "malformedMessage";
    dependencies: ["malformedMessage"];
}

MessageText kitDurationField_n0_aboveMessage {
    code: "above";
    text: kitDurationField_n0_aboveMessage_text;
}

TextRuns kitDurationField_n0_aboveMessage_text {
    runs: [kitDurationField_n0_aboveMessage_text_r0];
}

Run kitDurationField_n0_aboveMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDurationField_n0_aboveMessage_text_r0_v;
}

Binding kitDurationField_n0_aboveMessage_text_r0_v {
    expression: "aboveMessage";
    dependencies: ["aboveMessage"];
}

TextRuns kitDurationField_n0_label {
    runs: [kitDurationField_n0_label_r0];
}

Run kitDurationField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitDurationField_n0_label_r0_v;
}

Binding kitDurationField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
