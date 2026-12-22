spec 0.3

package ui::kit;

use ui;

// One labelled choice of panels shown as a segmented control; its direct children are Tab components.
Component kitSegmentedTabs {
    symbol: "SegmentedTabs";
    parameters: [kitSegmentedTabs_p_id, kitSegmentedTabs_p_label];
    slots: [kitSegmentedTabs_s_children];
    body: kitSegmentedTabs_n0;
}

Parameter kitSegmentedTabs_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitSegmentedTabs_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitSegmentedTabs_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitSegmentedTabs_n0 {
    form: ui::BodyForm.Element;
    element: kitSegmentedTabs_n0_el;
}

Element kitSegmentedTabs_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitSegmentedTabs_n0_id;
    appearance: kitSegmentedTabs_n0_app;
    semantics: kitSegmentedTabs_n0_sem;
    children: [kitSegmentedTabs_n1];
}

Binding kitSegmentedTabs_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitSegmentedTabs_n0_app {
    variant: kitSegmentedTabs_n0_variant;
}

TextRuns kitSegmentedTabs_n0_variant {
    runs: [kitSegmentedTabs_n0_variant_r0];
}

Run kitSegmentedTabs_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-segmented";
}

Semantics kitSegmentedTabs_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Tabs;
    label: kitSegmentedTabs_n0_label;
}

TextRuns kitSegmentedTabs_n0_label {
    runs: [kitSegmentedTabs_n0_label_r0];
}

Run kitSegmentedTabs_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitSegmentedTabs_n0_label_r0_v;
}

Binding kitSegmentedTabs_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitSegmentedTabs_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitSegmentedTabs_n1_slot;
}

SlotRef kitSegmentedTabs_n1_slot {
    name: "children";
}
