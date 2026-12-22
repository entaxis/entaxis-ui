spec 0.3

package ui::kit;

use ui;

// The label selects a single panel. The first panel starts selected.
Component kitTab {
    symbol: "Tab";
    parameters: [kitTab_p_id, kitTab_p_label];
    slots: [kitTab_s_children];
    body: kitTab_n0;
}

Parameter kitTab_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitTab_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitTab_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitTab_n0 {
    form: ui::BodyForm.Element;
    element: kitTab_n0_el;
}

Element kitTab_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitTab_n0_id;
    appearance: kitTab_n0_app;
    semantics: kitTab_n0_sem;
    children: [kitTab_n1];
}

Binding kitTab_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitTab_n0_app {
    variant: kitTab_n0_variant;
}

TextRuns kitTab_n0_variant {
    runs: [kitTab_n0_variant_r0];
}

Run kitTab_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-tab";
}

Semantics kitTab_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Tab;
    label: kitTab_n0_label;
}

TextRuns kitTab_n0_label {
    runs: [kitTab_n0_label_r0];
}

Run kitTab_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitTab_n0_label_r0_v;
}

Binding kitTab_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitTab_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitTab_n1_slot;
}

SlotRef kitTab_n1_slot {
    name: "children";
}
