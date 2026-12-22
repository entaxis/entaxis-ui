spec 0.3

package ui::kit;

use ui;

// One required member of a closed set, none selected at first; the draft holds the value of the selected option under its form key, with the name of its closed set when closedSet names one, as a member of spec-model/2 needs; for spec-model/1 leave closedSet out.
Component kitChoice {
    symbol: "Choice";
    parameters: [kitChoice_p_id, kitChoice_p_name, kitChoice_p_label, kitChoice_p_closedSet];
    slots: [kitChoice_s_children];
    body: kitChoice_n0;
}

Parameter kitChoice_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitChoice_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitChoice_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitChoice_p_closedSet {
    name: "closedSet";
    valueType: "Option<Text>";
}

SlotDecl kitChoice_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitChoice_n0 {
    form: ui::BodyForm.Element;
    element: kitChoice_n0_el;
}

Element kitChoice_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitChoice_n0_id;
    field: kitChoice_n0_name;
    closedSet: kitChoice_n0_closedSet;
    appearance: kitChoice_n0_app;
    semantics: kitChoice_n0_sem;
    children: [kitChoice_n1];
}

Binding kitChoice_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitChoice_n0_name {
    runs: [kitChoice_n0_name_r0];
}

Run kitChoice_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitChoice_n0_name_r0_v;
}

Binding kitChoice_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

TextRuns kitChoice_n0_closedSet {
    runs: [kitChoice_n0_closedSet_r0];
}

Run kitChoice_n0_closedSet_r0 {
    form: ui::RunForm.Binding;
    binding: kitChoice_n0_closedSet_r0_v;
}

Binding kitChoice_n0_closedSet_r0_v {
    expression: "closedSet";
    dependencies: ["closedSet"];
}

Appearance kitChoice_n0_app {
    variant: kitChoice_n0_variant;
}

TextRuns kitChoice_n0_variant {
    runs: [kitChoice_n0_variant_r0];
}

Run kitChoice_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-choice";
}

Semantics kitChoice_n0_sem {
    role: ui::Role.Choice;
    control: ui::Control.Choice;
    label: kitChoice_n0_label;
}

TextRuns kitChoice_n0_label {
    runs: [kitChoice_n0_label_r0];
}

Run kitChoice_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitChoice_n0_label_r0_v;
}

Binding kitChoice_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitChoice_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitChoice_n1_slot;
}

SlotRef kitChoice_n1_slot {
    name: "children";
}
