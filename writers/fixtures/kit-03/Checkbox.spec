spec 0.3

package ui::kit;

use ui;

// An optional choice, initially unchecked; the draft holds true or false under its form key. The body supplies its visible name.
Component kitCheckbox {
    symbol: "Checkbox";
    parameters: [kitCheckbox_p_id, kitCheckbox_p_name];
    slots: [kitCheckbox_s_children];
    body: kitCheckbox_n0;
}

Parameter kitCheckbox_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitCheckbox_p_name {
    name: "name";
    valueType: "Text";
}

SlotDecl kitCheckbox_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitCheckbox_n0 {
    form: ui::BodyForm.Element;
    element: kitCheckbox_n0_el;
}

Element kitCheckbox_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitCheckbox_n0_id;
    text: kitCheckbox_n0_runs;
    field: kitCheckbox_n0_name;
    appearance: kitCheckbox_n0_app;
    semantics: kitCheckbox_n0_sem;
}

Binding kitCheckbox_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitCheckbox_n0_runs {
    runs: [kitCheckbox_n0_r0];
}

Run kitCheckbox_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitCheckbox_n0_r0_slot;
}

SlotRef kitCheckbox_n0_r0_slot {
    name: "children";
}

TextRuns kitCheckbox_n0_name {
    runs: [kitCheckbox_n0_name_r0];
}

Run kitCheckbox_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitCheckbox_n0_name_r0_v;
}

Binding kitCheckbox_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Appearance kitCheckbox_n0_app {
    variant: kitCheckbox_n0_variant;
}

TextRuns kitCheckbox_n0_variant {
    runs: [kitCheckbox_n0_variant_r0];
}

Run kitCheckbox_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-checkbox";
}

Semantics kitCheckbox_n0_sem {
    role: ui::Role.Checkbox;
    control: ui::Control.Checkbox;
}
