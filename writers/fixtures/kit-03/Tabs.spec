spec 0.3

package ui::kit;

use ui;

// One labelled choice group. Its direct children are Tab components.
Component kitTabs {
    symbol: "Tabs";
    parameters: [kitTabs_p_id, kitTabs_p_label];
    slots: [kitTabs_s_children];
    body: kitTabs_n0;
}

Parameter kitTabs_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitTabs_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitTabs_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitTabs_n0 {
    form: ui::BodyForm.Element;
    element: kitTabs_n0_el;
}

Element kitTabs_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitTabs_n0_id;
    appearance: kitTabs_n0_app;
    semantics: kitTabs_n0_sem;
    children: [kitTabs_n1];
}

Binding kitTabs_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitTabs_n0_app {
    variant: kitTabs_n0_variant;
}

TextRuns kitTabs_n0_variant {
    runs: [kitTabs_n0_variant_r0];
}

Run kitTabs_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-tabs";
}

Semantics kitTabs_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Tabs;
    label: kitTabs_n0_label;
}

TextRuns kitTabs_n0_label {
    runs: [kitTabs_n0_label_r0];
}

Run kitTabs_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitTabs_n0_label_r0_v;
}

Binding kitTabs_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitTabs_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitTabs_n1_slot;
}

SlotRef kitTabs_n1_slot {
    name: "children";
}
