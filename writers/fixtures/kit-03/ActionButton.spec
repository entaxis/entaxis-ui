spec 0.3

package ui::kit;

use ui;

// A button that requests its action when pressed, such as the start or the stop of a run in the page; its variant sets its emphasis as a SubmitButton's does, primary on the accent, secondary on the control color or quiet without a ground. label, when given, is its accessible name in place of its text; it may be left out.
Component kitActionButton {
    symbol: "ActionButton";
    parameters: [kitActionButton_p_id, kitActionButton_p_variant, kitActionButton_p_label];
    slots: [kitActionButton_s_children];
    body: kitActionButton_n0;
}

Parameter kitActionButton_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitActionButton_p_variant {
    name: "variant";
    valueType: "Text";
    default: "primary";
}

Parameter kitActionButton_p_label {
    name: "label";
    valueType: "Option<Text>";
}

SlotDecl kitActionButton_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitActionButton_n0 {
    form: ui::BodyForm.Element;
    element: kitActionButton_n0_el;
}

Element kitActionButton_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitActionButton_n0_id;
    text: kitActionButton_n0_runs;
    appearance: kitActionButton_n0_app;
    semantics: kitActionButton_n0_sem;
}

Binding kitActionButton_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitActionButton_n0_runs {
    runs: [kitActionButton_n0_r0];
}

Run kitActionButton_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitActionButton_n0_r0_slot;
}

SlotRef kitActionButton_n0_r0_slot {
    name: "children";
}

Appearance kitActionButton_n0_app {
    variant: kitActionButton_n0_variant;
    emphasis: kitActionButton_n0_emphasis;
}

TextRuns kitActionButton_n0_variant {
    runs: [kitActionButton_n0_variant_r0];
}

Run kitActionButton_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-action";
}

TextRuns kitActionButton_n0_emphasis {
    runs: [kitActionButton_n0_emphasis_r0];
}

Run kitActionButton_n0_emphasis_r0 {
    form: ui::RunForm.Binding;
    binding: kitActionButton_n0_emphasis_r0_v;
}

Binding kitActionButton_n0_emphasis_r0_v {
    expression: "variant";
    dependencies: ["variant"];
}

Semantics kitActionButton_n0_sem {
    role: ui::Role.Button;
    control: ui::Control.ActionButton;
    label: kitActionButton_n0_label;
}

TextRuns kitActionButton_n0_label {
    runs: [kitActionButton_n0_label_r0];
}

Run kitActionButton_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitActionButton_n0_label_r0_v;
}

Binding kitActionButton_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
