spec 0.3

package ui::kit;

use ui;

// A required, single-line field for a natural number, written as digits; the draft holds them under its form key. Put the instructions in the body; aboveMessage names a number above the largest natural, by its label and the entry.
Component kitNaturalField {
    symbol: "NaturalField";
    parameters: [kitNaturalField_p_id, kitNaturalField_p_name, kitNaturalField_p_label, kitNaturalField_p_aboveMessage];
    slots: [kitNaturalField_s_children];
    body: kitNaturalField_n0;
}

Parameter kitNaturalField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitNaturalField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitNaturalField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitNaturalField_p_aboveMessage {
    name: "aboveMessage";
    valueType: "Text";
    default: "{label}: {entry} is above {limit}";
}

SlotDecl kitNaturalField_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitNaturalField_n0 {
    form: ui::BodyForm.Element;
    element: kitNaturalField_n0_el;
}

Element kitNaturalField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitNaturalField_n0_id;
    text: kitNaturalField_n0_runs;
    field: kitNaturalField_n0_name;
    appearance: kitNaturalField_n0_app;
    semantics: kitNaturalField_n0_sem;
}

Binding kitNaturalField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitNaturalField_n0_runs {
    runs: [kitNaturalField_n0_r0];
}

Run kitNaturalField_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitNaturalField_n0_r0_slot;
}

SlotRef kitNaturalField_n0_r0_slot {
    name: "children";
}

TextRuns kitNaturalField_n0_name {
    runs: [kitNaturalField_n0_name_r0];
}

Run kitNaturalField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitNaturalField_n0_name_r0_v;
}

Binding kitNaturalField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitNaturalField_n0_app {
    variant: kitNaturalField_n0_variant;
}

TextRuns kitNaturalField_n0_variant {
    runs: [kitNaturalField_n0_variant_r0];
}

Run kitNaturalField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-field";
}

Semantics kitNaturalField_n0_sem {
    role: ui::Role.Field;
    control: ui::Control.NaturalField;
    label: kitNaturalField_n0_label;
    messages: [kitNaturalField_n0_aboveMessage];
}

MessageText kitNaturalField_n0_aboveMessage {
    code: "above";
    text: kitNaturalField_n0_aboveMessage_text;
}

TextRuns kitNaturalField_n0_aboveMessage_text {
    runs: [kitNaturalField_n0_aboveMessage_text_r0];
}

Run kitNaturalField_n0_aboveMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitNaturalField_n0_aboveMessage_text_r0_v;
}

Binding kitNaturalField_n0_aboveMessage_text_r0_v {
    expression: "aboveMessage";
    dependencies: ["aboveMessage"];
}

TextRuns kitNaturalField_n0_label {
    runs: [kitNaturalField_n0_label_r0];
}

Run kitNaturalField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitNaturalField_n0_label_r0_v;
}

Binding kitNaturalField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
