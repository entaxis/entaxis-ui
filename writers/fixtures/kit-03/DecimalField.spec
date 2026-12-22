spec 0.3

package ui::kit;

use ui;

// A single-line field for a decimal number, which always needs one, written as digits with an optional point and at most nine digits after it; the draft holds its canonical numeral under its form key. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
Component kitDecimalField {
    symbol: "DecimalField";
    parameters: [kitDecimalField_p_id, kitDecimalField_p_name, kitDecimalField_p_label, kitDecimalField_p_emptyMessage, kitDecimalField_p_negativeMessage, kitDecimalField_p_malformedMessage, kitDecimalField_p_fractionMessage, kitDecimalField_p_aboveMessage];
    slots: [kitDecimalField_s_children];
    body: kitDecimalField_n0;
}

Parameter kitDecimalField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitDecimalField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitDecimalField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitDecimalField_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "{label}: no decimal given; write digits, optionally a point and digits, such as 12.5";
}

Parameter kitDecimalField_p_negativeMessage {
    name: "negativeMessage";
    valueType: "Text";
    default: "{label}: {entry} is negative; a decimal is 0 or more";
}

Parameter kitDecimalField_p_malformedMessage {
    name: "malformedMessage";
    valueType: "Text";
    default: "{label}: {entry} is no decimal; write digits, optionally a point and digits, such as 12.5";
}

Parameter kitDecimalField_p_fractionMessage {
    name: "fractionMessage";
    valueType: "Text";
    default: "{label}: {entry} has more than {digits} digits after the point";
}

Parameter kitDecimalField_p_aboveMessage {
    name: "aboveMessage";
    valueType: "Text";
    default: "{label}: {entry} is above {limit}";
}

SlotDecl kitDecimalField_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitDecimalField_n0 {
    form: ui::BodyForm.Element;
    element: kitDecimalField_n0_el;
}

Element kitDecimalField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitDecimalField_n0_id;
    text: kitDecimalField_n0_runs;
    field: kitDecimalField_n0_name;
    appearance: kitDecimalField_n0_app;
    semantics: kitDecimalField_n0_sem;
}

Binding kitDecimalField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitDecimalField_n0_runs {
    runs: [kitDecimalField_n0_r0];
}

Run kitDecimalField_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitDecimalField_n0_r0_slot;
}

SlotRef kitDecimalField_n0_r0_slot {
    name: "children";
}

TextRuns kitDecimalField_n0_name {
    runs: [kitDecimalField_n0_name_r0];
}

Run kitDecimalField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitDecimalField_n0_name_r0_v;
}

Binding kitDecimalField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitDecimalField_n0_app {
    variant: kitDecimalField_n0_variant;
}

TextRuns kitDecimalField_n0_variant {
    runs: [kitDecimalField_n0_variant_r0];
}

Run kitDecimalField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-field";
}

Semantics kitDecimalField_n0_sem {
    role: ui::Role.Field;
    control: ui::Control.DecimalField;
    label: kitDecimalField_n0_label;
    messages: [kitDecimalField_n0_emptyMessage, kitDecimalField_n0_negativeMessage, kitDecimalField_n0_malformedMessage, kitDecimalField_n0_fractionMessage, kitDecimalField_n0_aboveMessage];
}

MessageText kitDecimalField_n0_emptyMessage {
    code: "empty";
    text: kitDecimalField_n0_emptyMessage_text;
}

TextRuns kitDecimalField_n0_emptyMessage_text {
    runs: [kitDecimalField_n0_emptyMessage_text_r0];
}

Run kitDecimalField_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDecimalField_n0_emptyMessage_text_r0_v;
}

Binding kitDecimalField_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

MessageText kitDecimalField_n0_negativeMessage {
    code: "negative";
    text: kitDecimalField_n0_negativeMessage_text;
}

TextRuns kitDecimalField_n0_negativeMessage_text {
    runs: [kitDecimalField_n0_negativeMessage_text_r0];
}

Run kitDecimalField_n0_negativeMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDecimalField_n0_negativeMessage_text_r0_v;
}

Binding kitDecimalField_n0_negativeMessage_text_r0_v {
    expression: "negativeMessage";
    dependencies: ["negativeMessage"];
}

MessageText kitDecimalField_n0_malformedMessage {
    code: "malformed";
    text: kitDecimalField_n0_malformedMessage_text;
}

TextRuns kitDecimalField_n0_malformedMessage_text {
    runs: [kitDecimalField_n0_malformedMessage_text_r0];
}

Run kitDecimalField_n0_malformedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDecimalField_n0_malformedMessage_text_r0_v;
}

Binding kitDecimalField_n0_malformedMessage_text_r0_v {
    expression: "malformedMessage";
    dependencies: ["malformedMessage"];
}

MessageText kitDecimalField_n0_fractionMessage {
    code: "fraction";
    text: kitDecimalField_n0_fractionMessage_text;
}

TextRuns kitDecimalField_n0_fractionMessage_text {
    runs: [kitDecimalField_n0_fractionMessage_text_r0];
}

Run kitDecimalField_n0_fractionMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDecimalField_n0_fractionMessage_text_r0_v;
}

Binding kitDecimalField_n0_fractionMessage_text_r0_v {
    expression: "fractionMessage";
    dependencies: ["fractionMessage"];
}

MessageText kitDecimalField_n0_aboveMessage {
    code: "above";
    text: kitDecimalField_n0_aboveMessage_text;
}

TextRuns kitDecimalField_n0_aboveMessage_text {
    runs: [kitDecimalField_n0_aboveMessage_text_r0];
}

Run kitDecimalField_n0_aboveMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDecimalField_n0_aboveMessage_text_r0_v;
}

Binding kitDecimalField_n0_aboveMessage_text_r0_v {
    expression: "aboveMessage";
    dependencies: ["aboveMessage"];
}

TextRuns kitDecimalField_n0_label {
    runs: [kitDecimalField_n0_label_r0];
}

Run kitDecimalField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitDecimalField_n0_label_r0_v;
}

Binding kitDecimalField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
