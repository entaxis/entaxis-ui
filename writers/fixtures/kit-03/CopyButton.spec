spec 0.3

package ui::kit;

use ui;

// A button that copies a text, such as a command, and says beside it that it did. Where the browser does not let the page copy, refusedMessage says so with the text, so that the reader can take it by hand. label, when given, is its accessible name in place of its text; it may be left out.
Component kitCopyButton {
    symbol: "CopyButton";
    parameters: [kitCopyButton_p_id, kitCopyButton_p_value, kitCopyButton_p_label, kitCopyButton_p_copiedMessage, kitCopyButton_p_refusedMessage];
    slots: [kitCopyButton_s_children];
    body: kitCopyButton_n0;
}

Parameter kitCopyButton_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitCopyButton_p_value {
    name: "value";
    valueType: "Text";
}

Parameter kitCopyButton_p_label {
    name: "label";
    valueType: "Option<Text>";
}

Parameter kitCopyButton_p_copiedMessage {
    name: "copiedMessage";
    valueType: "Text";
    default: "Copied";
}

Parameter kitCopyButton_p_refusedMessage {
    name: "refusedMessage";
    valueType: "Text";
    default: "Not copied: {text}";
}

SlotDecl kitCopyButton_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitCopyButton_n0 {
    form: ui::BodyForm.Element;
    element: kitCopyButton_n0_el;
}

Element kitCopyButton_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitCopyButton_n0_id;
    text: kitCopyButton_n0_runs;
    value: kitCopyButton_n0_value;
    appearance: kitCopyButton_n0_app;
    semantics: kitCopyButton_n0_sem;
}

Binding kitCopyButton_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitCopyButton_n0_runs {
    runs: [kitCopyButton_n0_r0];
}

Run kitCopyButton_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitCopyButton_n0_r0_slot;
}

SlotRef kitCopyButton_n0_r0_slot {
    name: "children";
}

TextRuns kitCopyButton_n0_value {
    runs: [kitCopyButton_n0_value_r0];
}

Run kitCopyButton_n0_value_r0 {
    form: ui::RunForm.Binding;
    binding: kitCopyButton_n0_value_r0_v;
}

Binding kitCopyButton_n0_value_r0_v {
    expression: "value";
    dependencies: ["value"];
}

Appearance kitCopyButton_n0_app {
    variant: kitCopyButton_n0_variant;
}

TextRuns kitCopyButton_n0_variant {
    runs: [kitCopyButton_n0_variant_r0];
}

Run kitCopyButton_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-copy";
}

Semantics kitCopyButton_n0_sem {
    role: ui::Role.Button;
    control: ui::Control.CopyButton;
    label: kitCopyButton_n0_label;
    messages: [kitCopyButton_n0_copiedMessage, kitCopyButton_n0_refusedMessage];
}

MessageText kitCopyButton_n0_copiedMessage {
    code: "copied";
    text: kitCopyButton_n0_copiedMessage_text;
}

TextRuns kitCopyButton_n0_copiedMessage_text {
    runs: [kitCopyButton_n0_copiedMessage_text_r0];
}

Run kitCopyButton_n0_copiedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCopyButton_n0_copiedMessage_text_r0_v;
}

Binding kitCopyButton_n0_copiedMessage_text_r0_v {
    expression: "copiedMessage";
    dependencies: ["copiedMessage"];
}

MessageText kitCopyButton_n0_refusedMessage {
    code: "refused";
    text: kitCopyButton_n0_refusedMessage_text;
}

TextRuns kitCopyButton_n0_refusedMessage_text {
    runs: [kitCopyButton_n0_refusedMessage_text_r0];
}

Run kitCopyButton_n0_refusedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCopyButton_n0_refusedMessage_text_r0_v;
}

Binding kitCopyButton_n0_refusedMessage_text_r0_v {
    expression: "refusedMessage";
    dependencies: ["refusedMessage"];
}

TextRuns kitCopyButton_n0_label {
    runs: [kitCopyButton_n0_label_r0];
}

Run kitCopyButton_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitCopyButton_n0_label_r0_v;
}

Binding kitCopyButton_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
