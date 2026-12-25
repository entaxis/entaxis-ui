spec 0.3

package ui::kit;

use ui;

// A text field, required unless required is false; the draft holds its text under its form key. It has one line, or with rows that many, and then takes line breaks. Put the instructions in the body. Given initial, the draft starts from that text of the data and follows it until the person edits it; then a poll never overwrites it, and changedMessage notes that the data changed under it.
Component kitTextField {
    symbol: "TextField";
    parameters: [kitTextField_p_id, kitTextField_p_name, kitTextField_p_label, kitTextField_p_required, kitTextField_p_rows, kitTextField_p_initial, kitTextField_p_changedMessage];
    slots: [kitTextField_s_children];
    body: kitTextField_n0;
}

Parameter kitTextField_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitTextField_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitTextField_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitTextField_p_required {
    name: "required";
    valueType: "Bool";
}

Parameter kitTextField_p_rows {
    name: "rows";
    valueType: "Option<Natural>";
}

Parameter kitTextField_p_initial {
    name: "initial";
    valueType: "Option<Text>";
}

Parameter kitTextField_p_changedMessage {
    name: "changedMessage";
    valueType: "Text";
    default: "{label}: the text changed on the server since you began editing; your draft is kept";
}

SlotDecl kitTextField_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitTextField_n0 {
    form: ui::BodyForm.Element;
    element: kitTextField_n0_el;
}

Element kitTextField_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitTextField_n0_id;
    text: kitTextField_n0_runs;
    field: kitTextField_n0_name;
    required: kitTextField_n0_required;
    initial: kitTextField_n0_initial;
    rows: kitTextField_n0_rows;
    appearance: kitTextField_n0_app;
    semantics: kitTextField_n0_sem;
}

Binding kitTextField_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitTextField_n0_runs {
    runs: [kitTextField_n0_r0];
}

Run kitTextField_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitTextField_n0_r0_slot;
}

SlotRef kitTextField_n0_r0_slot {
    name: "children";
}

TextRuns kitTextField_n0_name {
    runs: [kitTextField_n0_name_r0];
}

Run kitTextField_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitTextField_n0_name_r0_v;
}

Binding kitTextField_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Binding kitTextField_n0_required {
    expression: "required";
    dependencies: ["required"];
}

Binding kitTextField_n0_initial {
    expression: "initial";
    dependencies: ["initial"];
}

Binding kitTextField_n0_rows {
    expression: "rows";
    dependencies: ["rows"];
}

Appearance kitTextField_n0_app {
    variant: kitTextField_n0_variant;
}

TextRuns kitTextField_n0_variant {
    runs: [kitTextField_n0_variant_r0];
}

Run kitTextField_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-field";
}

Semantics kitTextField_n0_sem {
    role: ui::Role.Field;
    control: ui::Control.TextField;
    label: kitTextField_n0_label;
    messages: [kitTextField_n0_changedMessage];
}

MessageText kitTextField_n0_changedMessage {
    code: "changed";
    text: kitTextField_n0_changedMessage_text;
}

TextRuns kitTextField_n0_changedMessage_text {
    runs: [kitTextField_n0_changedMessage_text_r0];
}

Run kitTextField_n0_changedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitTextField_n0_changedMessage_text_r0_v;
}

Binding kitTextField_n0_changedMessage_text_r0_v {
    expression: "changedMessage";
    dependencies: ["changedMessage"];
}

TextRuns kitTextField_n0_label {
    runs: [kitTextField_n0_label_r0];
}

Run kitTextField_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitTextField_n0_label_r0_v;
}

Binding kitTextField_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
