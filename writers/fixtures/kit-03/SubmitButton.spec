spec 0.3

package ui::kit;

use ui;

// Request submission of the containing form; its variant sets its emphasis, primary on the accent, secondary on the control color as any other button, or quiet without a ground. label, when given, is its accessible name in place of its text, which it begins with, such as the row of a table that the button acts on; it may be left out.
Component kitSubmitButton {
    symbol: "SubmitButton";
    parameters: [kitSubmitButton_p_id, kitSubmitButton_p_variant, kitSubmitButton_p_label];
    slots: [kitSubmitButton_s_children];
    body: kitSubmitButton_n0;
}

Parameter kitSubmitButton_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitSubmitButton_p_variant {
    name: "variant";
    valueType: "Text";
    default: "primary";
}

Parameter kitSubmitButton_p_label {
    name: "label";
    valueType: "Option<Text>";
}

SlotDecl kitSubmitButton_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitSubmitButton_n0 {
    form: ui::BodyForm.Element;
    element: kitSubmitButton_n0_el;
}

Element kitSubmitButton_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitSubmitButton_n0_id;
    text: kitSubmitButton_n0_runs;
    appearance: kitSubmitButton_n0_app;
    semantics: kitSubmitButton_n0_sem;
}

Binding kitSubmitButton_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitSubmitButton_n0_runs {
    runs: [kitSubmitButton_n0_r0];
}

Run kitSubmitButton_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitSubmitButton_n0_r0_slot;
}

SlotRef kitSubmitButton_n0_r0_slot {
    name: "children";
}

Appearance kitSubmitButton_n0_app {
    variant: kitSubmitButton_n0_variant;
    emphasis: kitSubmitButton_n0_emphasis;
}

TextRuns kitSubmitButton_n0_variant {
    runs: [kitSubmitButton_n0_variant_r0];
}

Run kitSubmitButton_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-submit";
}

TextRuns kitSubmitButton_n0_emphasis {
    runs: [kitSubmitButton_n0_emphasis_r0];
}

Run kitSubmitButton_n0_emphasis_r0 {
    form: ui::RunForm.Binding;
    binding: kitSubmitButton_n0_emphasis_r0_v;
}

Binding kitSubmitButton_n0_emphasis_r0_v {
    expression: "variant";
    dependencies: ["variant"];
}

Semantics kitSubmitButton_n0_sem {
    role: ui::Role.Button;
    control: ui::Control.SubmitButton;
    label: kitSubmitButton_n0_label;
}

TextRuns kitSubmitButton_n0_label {
    runs: [kitSubmitButton_n0_label_r0];
}

Run kitSubmitButton_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitSubmitButton_n0_label_r0_v;
}

Binding kitSubmitButton_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
